"""Experiment 216. Paired finite-archive optimization with acquired XRD."""

import os

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"

from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import argparse
import json
import platform

import numpy as np
import scipy
from scipy.io import loadmat
from scipy.spatial.distance import pdist

from local_contrast_gp import LocalContrastEI, Settings, _composition


HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parents[2] / "Agentic-Research-Workspace/P5/artifacts/p5-experiment-0215-p5-cameo-experimental-boundaries.zip"
ARCHIVE_HASH = "ad2aa7bae82df54942e084d0052ae27f87c0a7a9be379788162de25999664222"
SOURCE = "studies/p5-cameo-experimental-boundaries/"
POLICIES = ("composition", "geometry", "structure", "reassigned")
SEALED = ("DESIGN.md", "independent-review.md", "local_contrast_gp.py", "campaign.py")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write_json(file, payload):
    temporary = file.with_suffix(".pending")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(file)


def stage(source):
    assert digest(source) == ARCHIVE_HASH
    assert not (HERE / "registration.json").exists()
    assert not list((HERE / "results").glob("panel-*.json"))
    panels, hashes = [], {}
    with ZipFile(source) as archive:
        for directory in ("", "bicuv-campaign/"):
            reg = json.loads(archive.read(SOURCE + directory + "registration.json"))
            for record in reg["panels"]:
                panel = {k: record[k] for k in ("family", "condition", "cluster", "world", "start", "budget")}
                panel["id"] = len(panels)
                assert len(set(panel["start"])) == 6 and panel["budget"] == 40
                panels.append(panel)
            family = reg["panels"][0]["family"]
            for part in ("public", "evaluator"):
                name = f"{family}-{part}.mat"
                data = archive.read(SOURCE + directory + name)
                hashes[name] = sha256(data).hexdigest()
    assert len(panels) == 72 and [p["start"] for p in panels[:24]] == [p["start"] for p in panels[24:48]]
    assert "approved" in (HERE / "independent-review.md").read_text(encoding="utf-8").lower()
    review = {"review": {"verdict": "ready", "source": "independent-review.md"},
              "design_sha256": digest(HERE / "DESIGN.md")}
    write_json(HERE / "review.json", review)
    receipt = {"experiment": 216, "e215_sha256": ARCHIVE_HASH, "source_hashes": hashes,
               "file_sha256": {name: digest(HERE / name) for name in (*SEALED, "review.json")},
               "settings": vars(Settings()), "policies": POLICIES, "panels": panels,
               "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__}
    write_json(HERE / "registration.json", receipt)
    print("Registration frozen for 72 matched panels.", flush=True)


def load_inputs(source):
    data = {}
    with ZipFile(source) as archive:
        for prefix, family in (("", "feconi-measured"), ("bicuv-campaign/", "bicuv-measured")):
            def read_mat(part):
                raw = archive.read(SOURCE + prefix + family + "-" + part + ".mat")
                return loadmat(BytesIO(raw))

            x = read_mat("public")["composition"]
            hidden = read_mat("evaluator")
            assert x.shape == ((921, 3) if prefix == "" else (288, 3))
            assert np.all(np.isfinite(x)) and np.allclose(x.sum(axis=1), 1)
            assert np.unique(x, axis=0).shape == x.shape
            assert hidden["spectra"].shape == ((921, 89, 2) if prefix == "" else (288, 864, 1))
            assert hidden["target"].shape == (len(x), hidden["spectra"].shape[2])
            assert np.isfinite(hidden["spectra"]).all() and np.isfinite(hidden["target"]).all()
            assert (np.linalg.norm(hidden["spectra"], axis=1) > 0).all()
            data[family] = (x, hidden["target"], hidden["spectra"])
    return data


def reassign(x, ids):
    """Greedy swaps of acquired spectra, independent of target and scan content."""
    first, second = np.triu_indices(len(ids), 1)
    distances = pdist(_composition(x))
    order = np.lexsort((np.maximum(ids[first], ids[second]), np.minimum(ids[first], ids[second]), distances))
    donors = np.arange(len(ids))
    for pos in order:
        i, j = first[pos], second[pos]
        if donors[i] == i and donors[j] == j:
            donors[i], donors[j] = j, i
    return donors


def choose(public, ids, paid_values, paid_xrd, mode):
    """Receive only paid observations. Columns of the unmeasured pool are nominal fractions."""
    x = public[ids]
    eligible = np.setdiff1d(np.arange(len(public)), ids, assume_unique=True)
    kwargs = {}
    if mode in {"structure", "reassigned"}:
        kwargs["descriptors"] = paid_xrd / np.maximum(np.linalg.norm(paid_xrd, axis=1, keepdims=True), 1e-12)
    if mode == "reassigned":
        kwargs["permutation"] = reassign(x, ids)
    policy = LocalContrastEI().fit(x, paid_values, mode=mode, **kwargs)
    scores = policy.score(public[eligible])
    assert scores.shape == (len(eligible),) and np.isfinite(scores).all()
    best = int(scores.argmax())
    step = {"count": len(ids), "choice": int(eligible[best] + 1), "variance": float(policy.variance),
            "pair_count": len(policy.contrast.pairs), "ei": float(scores[best]),
            "length": float(policy.length), "noise_variance": float(policy.noise)}
    if mode == "reassigned":
        permutation = kwargs["permutation"]
        step["permutation"] = permutation.tolist()
        step["donor_distances"] = np.linalg.norm(_composition(x) - _composition(x[permutation]), axis=1).tolist()
    return step, policy.features @ policy.features.T


def replay(panel, data):
    x, targets, scans = data[panel["family"]]
    outcome = targets[:, panel["world"]]
    spectra = scans[:, :, panel["world"]]
    row = dict(panel)
    history_cache = {}

    def run_policy(mode):
        paid = list(panel["start"])
        steps = []
        while len(paid) < panel["budget"]:
            ids = np.array(paid, dtype=int) - 1
            assert len(np.unique(ids)) == len(paid) and ids.min() >= 0 and ids.max() < len(x)
            # Memoize only deterministic fits on an identical, ordered paid prefix.
            def decision(arm):
                key = (tuple(paid), arm)
                if key not in history_cache:
                    paid_scans = spectra[ids] if arm in {"structure", "reassigned"} else None
                    history_cache[key] = choose(x, ids, outcome[ids], paid_scans, arm)
                return history_cache[key]

            receipt, gram = decision(mode)
            step = receipt.copy()
            if mode == "structure":
                controls = {arm: decision(arm) for arm in POLICIES if arm != mode}
                step["same_choices"] = {arm: other[0]["choice"] for arm, other in controls.items()}
                for arm, key in (("geometry", "geometry_gram_change"), ("reassigned", "sham_gram_change")):
                    step[key] = float(np.linalg.norm(gram - controls[arm][1]))
                shuffled = controls["reassigned"][0]
                step["sham_moved"] = int(np.sum(np.array(shuffled["permutation"]) != np.arange(len(paid))))
                step["sham_mean_distance"] = float(np.mean(shuffled["donor_distances"]))
            assert step["choice"] not in paid and 1 <= step["choice"] <= len(x)
            paid.append(step["choice"])
            steps.append(step)
        return {"paid": paid, "observed": outcome[np.array(paid) - 1].tolist(), "steps": steps}

    for arm in POLICIES:
        row[arm] = run_policy(arm)
    row.update(maximum=float(outcome.max()), minimum=float(outcome.min()))
    return row


def init_worker(source):
    global archives
    archives = load_inputs(source)


def worker(panel):
    destination = HERE / "results" / f"panel-{panel['id']:02d}.json"
    row = replay(panel, archives)
    row["registration_sha256"] = digest(HERE / "registration.json")
    write_json(destination, row)
    return panel["id"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, default=DEFAULT)
    parser.add_argument("--stage", action="store_true")
    parser.add_argument("--workers", type=int, default=6)
    options = parser.parse_args()
    if options.stage:
        stage(options.archive)
        return
    reg = json.loads((HERE / "registration.json").read_text(encoding="utf-8"))
    assert digest(options.archive) == reg["e215_sha256"]
    assert all(digest(HERE / name) == sha for name, sha in reg["file_sha256"].items())
    (HERE / "results").mkdir(exist_ok=True)
    pending = []
    for panel in reg["panels"]:
        path = HERE / "results" / f"panel-{panel['id']:02d}.json"
        if path.exists():
            assert json.loads(path.read_text())["registration_sha256"] == digest(HERE / "registration.json")
        else:
            pending.append(panel)
    with ProcessPoolExecutor(options.workers, initializer=init_worker, initargs=(options.archive,)) as pool:
        futures = [pool.submit(worker, panel) for panel in pending]
        for position, future in enumerate(as_completed(futures), 1):
            print(f"Finished {position}/{len(pending)} pending panels. Panel {future.result()}", flush=True)


if __name__ == "__main__":
    main()
