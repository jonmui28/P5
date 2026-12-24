"""Seal or execute the reviewed E218 fork without changing the upstream release."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import shutil
import subprocess

from stage import HERE, UPSTREAM, digest, write


def freeze():
    assert not (HERE / "registration.json").exists() and not list((HERE / "results").glob("panel-*.json"))
    panels = json.loads((HERE / "panels.json").read_text(encoding="utf-8"))
    reviewed = (HERE / "independent-review.md").read_text(encoding="utf-8")
    assert "approved" in reviewed.lower() and len(panels["panels"]) == 72
    assert all(digest(HERE / name) == sha for name, sha in panels["file_sha256"].items())
    assert all(digest(UPSTREAM / name) == sha for name, sha in panels["upstream_hashes"].items())
    code = json.loads((HERE / "controller-receipt.json").read_text(encoding="utf-8"))
    assert code["e215_commit"] == panels["controller"]
    assert all(digest(HERE / n) == value for n, value in code["staged_sha256"].items())
    review = {"review": {"verdict": "ready", "source": "independent-review.md"},
              "design_sha256": digest(HERE / "DESIGN.md")}
    write(HERE / "review.json", review)
    files = ["DESIGN.md", "independent-review.md", "review.json", "panels.json", "stage.py",
             "stage_controller.py", "controller-receipt.json", "launch.py", "run_panel.m", "local_donors.m"]
    files.extend(code["staged_sha256"])
    panels["file_sha256"].update({n: digest(HERE / n) for n in files})
    panels["protocol"] = {
        "arms": ["ei", "prefix_ei", "cameo", "reassigned"],
        "early_counts": [[10, 20], [13, 20]], "primary_count": 40, "adjusted_contrasts": 36,
        "resamples": 50000, "seed": 21801,
        "original_ei_policy": "E215 archived fitted composition expected improvement",
        "reassignment": "acquired spectra at and after the native first property decision, switch fixed",
    }
    write(HERE / "registration.json", panels)
    print("Frozen E218 registration", digest(HERE / "registration.json"), flush=True)


def execute(first, last, workers, chunk):
    receipt = json.loads((HERE / "registration.json").read_text(encoding="utf-8"))
    design = json.loads((HERE / "review.json").read_text(encoding="utf-8"))
    assert design["review"]["verdict"] == "ready" and design["design_sha256"] == digest(HERE / "DESIGN.md")
    assert all(digest(HERE / n) == sha for n, sha in receipt["file_sha256"].items())
    assert all(digest(UPSTREAM / n) == sha for n, sha in receipt["upstream_hashes"].items())
    assert 0 <= first <= last < len(receipt["panels"]) and 1 <= workers <= 8 and chunk > 0
    results, logs = HERE / "results", HERE / "logs"
    results.mkdir(exist_ok=True)
    logs.mkdir(exist_ok=True)
    matlab = shutil.which("matlab")
    assert matlab

    def worker(begin, end):
        stem = f"panels-{begin:02d}-{end:02d}"
        log = logs / f"{stem}.log"
        stdout = logs / f"{stem}.txt"
        expected = [results / f"panel-{j:02d}.json" for j in range(begin, end + 1)]
        if all(file.is_file() for file in expected):
            return stem
        assert not any((results / f"panel-{j:02d}.failed.json").exists() for j in range(begin, end + 1))
        with stdout.open("a", encoding="utf-8") as stream:
            command = [matlab, "-wait", "-logfile", str(log), "-batch", f"run_panel({begin},{end})"]
            code = subprocess.run(command, cwd=HERE, stdout=stream, stderr=subprocess.STDOUT, timeout=5400).returncode
        if code or not all(file.is_file() for file in expected):
            raise RuntimeError(f"Inspect {stem}. Exit {code}. Retain paid traces and log for verification.")
        return stem

    with ThreadPoolExecutor(workers) as pool:
        tasks = [pool.submit(worker, i, min(i + chunk - 1, last)) for i in range(first, last + 1, chunk)]
        for done, future in enumerate(as_completed(tasks), 1):
            print(f"Finished {done}/{len(tasks)} chunks. {future.result()}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--freeze", action="store_true")
    parser.add_argument("--first", type=int, default=0)
    parser.add_argument("--last", type=int, default=71)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--chunk", type=int, default=4)
    args = parser.parse_args()
    if args.freeze:
        freeze()
    else:
        execute(args.first, args.last, args.workers, args.chunk)
