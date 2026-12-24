"""Preserve the original campaign and continue interrupted native replays."""
import argparse
import json
import shutil
import subprocess
from stage import HERE, UPSTREAM, digest, write


def check_sources():
    reg = json.loads((HERE / "registration.json").read_text())
    assert all(digest(HERE / name) == sha for name, sha in reg["file_sha256"].items())
    assert all(digest(UPSTREAM / name) == sha for name, sha in reg["upstream_hashes"].items())
    return reg


def freeze():
    target = HERE / "registration-amendment.json"
    assert not target.exists()
    assert "approved" in (HERE / "amendment-review.md").read_text(encoding="utf-8").lower()
    files = ("AMENDMENT.md", "amendment-review.md", "registration.json", "resume.py", "resume_panel.m")
    receipt = {"file_sha256": {name: digest(HERE / name) for name in files},
               "prior_records": {path.name: digest(path) for path in (HERE / "results").glob("panel-*.json")},
               "rule": "First completed paired run. Identical mapping IDs and switch required. E215 sensitivity."}
    write(target, receipt)
    print(digest(target), flush=True)


def resume(begin, end):
    assert 0 <= begin <= end < 72
    amendment = json.loads((HERE / "registration-amendment.json").read_text())
    for folder, key in ((HERE, "file_sha256"), (HERE / "results", "prior_records")):
        assert all(digest(folder / name) == sha for name, sha in amendment[key].items())
    results = HERE / "results"
    for i in range(begin, end+1):
        stem = f"panel-{i:02d}"
        assert not (results / (stem+".diagnostic.json")).exists()
        prior = results / (stem+".failed.json")
        if prior.exists():
            row = json.loads(prior.read_text())
            assert row["failed_arm"] == "cameo" and row["cameo"]["failure_id"] == "E218:Replay"
            reference = json.loads((HERE / "original" / (stem+".json")).read_text())["cameo"]
            n = 7 + reference["property_steps"].index(True)
            assert len(row["cameo"]["paid"]) == 40 and row["cameo"]["paid"][:n] == reference["paid"][:n]
    stem = f"resume-{begin:02d}-{end:02d}"
    logs = HERE / "logs"
    logs.mkdir(exist_ok=True)
    if all((results / f"panel-{i:02d}.json").is_file() for i in range(begin, end+1)):
        return
    with (logs / (stem + ".txt")).open("x", encoding="utf-8") as stream:
        command = [shutil.which("matlab"), "-wait", "-logfile", str(logs / (stem+".log")),
                   "-batch", f"resume_panel({begin},{end})"]
        subprocess.run(command, cwd=HERE, stdout=stream, stderr=subprocess.STDOUT, check=True, timeout=5400)
    assert all((results / f"panel-{i:02d}.json").is_file() for i in range(begin, end+1))
    print("Complete", stem, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--freeze", action="store_true")
    parser.add_argument("--first", type=int)
    parser.add_argument("--last", type=int)
    args = parser.parse_args()
    check_sources()
    if args.freeze:
        freeze()
    else:
        resume(args.first, args.last)
