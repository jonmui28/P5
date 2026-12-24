"""Bind the original observation arrays, switch flags and IDs from the E215 release."""

import argparse
from collections import Counter
from hashlib import file_digest, sha256
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.io import loadmat


HERE = Path(__file__).resolve().parent
P5 = HERE.parents[2] / "Agentic-Research-Workspace/P5"
DEFAULT = P5 / "artifacts/p5-experiment-0215-p5-cameo-experimental-boundaries.zip"
PARENT = "studies/p5-cameo-experimental-boundaries/"
UPSTREAM = HERE.parent / "p5-cameo-upstream"


def digest(file):
    with file.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def write(file, payload):
    file.write_text(json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                    encoding="utf-8", newline="\n")


def stage(archive):
    assert not list((HERE / "results").glob("panel-*.json"))
    assert not (HERE / "registration.json").exists()
    assert digest(archive) == "ad2aa7bae82df54942e084d0052ae27f87c0a7a9be379788162de25999664222"
    (HERE / "original").mkdir(exist_ok=True)
    (HERE / "results").mkdir(exist_ok=True)
    panels, sources, logs = [], {}, {}
    with ZipFile(archive) as z:
        assert z.testzip() is None
        for prefix, count in (("", 48), ("bicuv-campaign/", 24)):
            study = PARENT + prefix
            reg = json.loads(z.read(study + "registration.json"))
            assert len(reg["panels"]) == count
            summary = json.loads(z.read(study + ("summary.json" if prefix else "campaign-summary.json")))
            family = reg["panels"][0]["family"]
            for part in ("public", "evaluator"):
                name = f"{family}-{part}.mat"
                blob = z.read(study + name)
                assert sha256(blob).hexdigest() == reg["file_sha256"][name]
                (HERE / name).write_bytes(blob)
                sources[name] = digest(HERE / name)
            x = loadmat(HERE / (family + "-public.mat"))["composition"]
            hidden = loadmat(HERE / (family + "-evaluator.mat"))
            assert x.shape == ((288, 3) if prefix else (921, 3))
            assert np.allclose(x.sum(axis=1), 1) and (x >= 0).all()
            assert len(np.unique(x, axis=0)) == len(x)
            assert np.isfinite(hidden["spectra"]).all() and (np.linalg.norm(hidden["spectra"], axis=1) > 0).all()
            for panel in reg["panels"]:
                previous_id = panel["id"]
                trace = f"panel-{previous_id:02d}.json"
                blob = z.read(study + "results/" + trace)
                assert sha256(blob).hexdigest() == summary["trace_hashes"][trace]
                row = json.loads(blob)
                expected = {k: panel[k] for k in ("family", "condition", "cluster", "world", "start", "budget")}
                assert all(row[k] == value for k, value in expected.items())
                assert panel["initial_count"] == len(set(panel["start"])) == 6 and panel["budget"] == 40
                assert panel["start"] == sorted(panel["start"])
                y = hidden["target"][:, panel["world"]]
                for mode in ("cameo", "ei"):
                    old = row[mode]
                    assert old["status"] == "complete" and old["paid"][:6] == panel["start"]
                    assert len(old["paid"]) == len(set(old["paid"])) == 40
                    np.testing.assert_allclose(y[np.asarray(old["paid"]) - 1], old["observed"], rtol=1e-12, atol=1e-12)
                flags = row["cameo"]["property_steps"]
                assert len(flags) == 34 and flags == sorted(flags) and any(flags)
                new_id = len(panels)
                destination = HERE / "original" / f"panel-{new_id:02d}.json"
                destination.write_bytes(blob)
                sources[destination.relative_to(HERE).as_posix()] = digest(destination)
                panels.append({**panel, "id": new_id})
                logs[new_id] = {"e215_row": previous_id, "prefix_count": 6 + flags.index(True),
                                "original_path": study + "results/" + trace}
        upstream = json.loads(z.read(PARENT + "direct/generated/source_receipt.json"))
        for name, stamp in upstream["sources_sha256"].items():
            assert digest(UPSTREAM / name) == stamp, name
    assert [p["id"] for p in panels] == list(range(72))
    assert [p["start"] for p in panels[:24]] == [p["start"] for p in panels[24:48]]
    assert [p["cameo_seed"] for p in panels[:24]] == [p["cameo_seed"] for p in panels[24:48]]
    writerecord = {"experiment": 218, "panels": panels, "e215_sha256": digest(archive),
                   "file_sha256": sources, "source_panels": logs, "controller": upstream["release"],
                   "upstream_hashes": upstream["sources_sha256"]}
    write(HERE / "panels.json", writerecord)
    print(len(panels), "paired histories verified with both recorded policies.")
    print({name: dict(Counter(logs[p["id"]]["prefix_count"] for p in panels if p["condition"] == name))
           for name in sorted({p["condition"] for p in panels})})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, default=DEFAULT)
    stage(parser.parse_args().archive)
