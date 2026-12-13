"""Rebuild the exact published-source GPSS input for the paired horizon replay."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha1, sha256
from io import BytesIO
import json
from pathlib import Path
from time import sleep
from urllib.error import URLError
from urllib.parse import quote
from xml.etree import ElementTree

import numpy as np

from verify_gpss_source import INDEX, RAW, TARGET, nominal_fractions, retrieve, tag


HERE = Path(__file__).resolve().parent
N = 352
CHANNELS = 8282
FILENAME = "gpss_352_canonical.npz"


def pin(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Preserve existing exact bytes in {path.name}.")
    else:
        with path.open("xb") as stream:
            stream.write(data)


def write_json(path, value):
    pin(path, (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8"))


def write_npz(path, **arrays):
    with BytesIO() as stream:
        np.savez_compressed(stream, **arrays)
        data = stream.getvalue()
    pin(path, data)
    with np.load(path, allow_pickle=False) as archive:
        if set(archive.files) != set(arrays) or any(not np.array_equal(archive[k], value) for k, value in arrays.items()):
            raise ValueError(f"Stored payload differs from its checked arrays at {path.name}.")
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


def read_xrd(record):
    url = RAW + quote(record["folder"], safe="/") + "/pattern.xrdml"
    for retry_delay in (1, 3, None):
        try:
            raw = retrieve(url, 200000)
            break
        except (TimeoutError, ConnectionError, URLError):
            if retry_delay is None:
                raise
            sleep(retry_delay)
    actual = sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()
    if actual != record["spectrum_blob_sha1"]:
        raise ValueError(f"Raw XRD differs from the qualified specimen at ID {record['sample_id']}.")
    payload = ElementTree.fromstring(raw)
    scan = [element for element in payload.iter() if tag(element) == "counts" and element.get("unit") == "counts"]
    if len(scan) != 1:
        raise ValueError("The provider must encode one literal counts trace per recipe.")
    counts = np.array(scan[0].text.split(), dtype=np.float64)
    if (counts.shape != (CHANNELS,) or not np.isfinite(counts).all() or np.any(counts < 0)
            or not counts.any()):
        raise ValueError("Every native counts trace must match the registered nonempty spectral axis.")
    if np.any(counts != np.floor(counts)) or np.any(counts > np.iinfo(np.uint32).max):
        raise ValueError("The exact native count trace is not representable as uint32.")
    return counts.astype(np.uint32)


def main():
    private = HERE / "private"
    private.mkdir(exist_ok=True)
    pin(private / ".gitignore", b"*\n!.gitignore\n")
    qualified = HERE / "GPSS_SOURCE_VERIFICATION.json"
    receipt = json.loads(qualified.read_text(encoding="utf-8"))
    records = receipt["records"]
    docs = retrieve(RAW + INDEX, 2_000_000)
    if sha256(docs).hexdigest() != receipt["metadata_sha256"]:
        raise ValueError("The published corrected conductivity index changed.")
    rows = sorted(json.loads(docs), key=lambda x: x["sample_index"])
    ids = np.arange(N, dtype=np.int64)
    if ([r["sample_index"] for r in rows] != ids.tolist() or [r["sample_id"] for r in records] != ids.tolist()
            or any(r["folder"] != f"data/{sample['sample_index']:03}_{sample['composition']}"
                   for r, sample in zip(records, rows, strict=True))):
        raise ValueError("The XRD and conductivity recipe keys differ from the pinned joins.")
    grid = {tuple(record["native_grid"]) for record in records}
    if grid != {(10.00943322, 99.99442286, CHANNELS, "counts")}:
        raise ValueError("The selected raw data no longer share one angular grid.")
    fractions = [nominal_fractions(row["composition"]) for row in rows]
    elements = sorted({element for ratio in fractions for element, _ in ratio})
    groups = {ratio: index for index, ratio in enumerate(sorted(set(fractions)))}
    group = np.array([groups[ratio] for ratio in fractions], dtype=np.int64)
    temperature = np.array([row["synthesis_temperature"] for row in rows], dtype=np.float64)
    if (len(elements) != 21 or len(groups) != 284 or temperature.min() != 200 or temperature.max() != 500
            or len(set(zip(group.tolist(), temperature.tolist(), strict=True))) != N):
        raise ValueError("The published nominal recipe geometry differs from the qualified unique bank.")
    x = np.empty((N, len(elements) + 1), dtype=np.float64)
    for index, recipe in enumerate(fractions):
        ratio = dict(recipe)
        x[index, :-1] = [float(ratio.get(e, 0)) for e in elements]
    x[:, -1] = (temperature - 200) / 300
    conductivity = np.array([row[TARGET] for row in rows], dtype=np.float64)
    if not np.isfinite(conductivity).all() or np.any(conductivity <= 0):
        raise ValueError("Every retained GPSS recipe must have a positive finite independent assay.")
    angles = np.linspace(10.00943322, 99.99442286, CHANNELS, dtype=np.float64)
    with ThreadPoolExecutor(max_workers=8) as pool:
        counts = np.stack(list(pool.map(read_xrd, records)))
    common = {"x": x, "site_ids": ids, "formula_group": group}
    public = write_npz(HERE / "gpss_public_recipes.npz", **common)
    private_row = write_npz(private / FILENAME, **common, angles_deg=angles, xrd_counts=counts,
                            ionic_conductivity_s_cm=conductivity)
    binding = {"experiment_number": 108, "worker_path": f"data/{FILENAME}", **private_row,
               "source": "Pinned public GPSS measured XRD and conductivity on 352 unique nominal recipes"}
    write_json(HERE / "input_binding.json", binding)
    write_json(HERE / "GPSS_INPUT_RECEIPT.json", {
        **binding, "git_commit": receipt["commit_sha1"], "index_sha256": receipt["metadata_sha256"],
        "source_verification_sha256": sha256(qualified.read_bytes()).hexdigest(),
        "modalities": {"xrd_counts": {"dtype": str(counts.dtype), "shape": list(counts.shape), "angle_unit": "degrees 2theta"},
                       "ionic_conductivity_s_cm": {"dtype": str(conductivity.dtype), "rows": len(conductivity)}},
        "recipe_columns": [*elements, "target_synthesis_temperature_normalized_200_to_500_C"],
        "recipe_geometry": {"path": "gpss_public_recipes.npz", **public},
        "groups": len(groups), "source_file_licence": "CC BY 4.0, Fei et al., https://doi.org/10.5281/zenodo.19396297",
        "limits": "Published corrected conductivity taken from index. EIS trace inventory is verified by the source receipt. No optimization or outcome filtering during intake.",
    })
    print(json.dumps({"recipe_rows": N, "xrd_dtype": str(counts.dtype), "xrd_channels": CHANNELS,
                      "public_recipes": public, "measured_bundle": binding}))


if __name__ == "__main__":
    main()
