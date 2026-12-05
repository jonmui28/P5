"""Preserve P5 blocks 1–7 and stage a separate, single-block local recovery."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from shutil import copyfile

from research_factory import generic_campaign as factory
from research_factory.approval import sha256_file

from p5_phase1_score import gate_votes, map_metrics, point
from p5_phase1_structure import CHECKPOINTS, CHARTER, METHODS, ROOT, SEEDS, write_json

RESUME = "p5-phase1-structure-resume-v1"
ORIGINAL = ROOT / "runs" / "_campaigns" / CHARTER
RECOVERY = ROOT / "runs" / "_recovery" / RESUME
DATA = f"runs/input/{CHARTER}"
SOURCE = ROOT / DATA
FILES = (
    "experiments/p5_phase1_structure.py",
    "experiments/synthetic_d_pima_clusters.py",
    f"{DATA}/manifest.json",
    f"{DATA}/training.npz",
    f"{DATA}/evaluator.npz",
)
WORKER = '''"""Run only the remaining block of the approved P5 Phase 1 design."""
import json
from pathlib import Path
import sys

from experiments.p5_phase1_structure import INPUT, run_block, write_json


def main():
    request_path, response_path = map(Path, sys.argv[1:])
    request = json.loads(request_path.read_text(encoding="utf-8"))
    if request != {
        "schema_version": 1,
        "measurement_id": "p5-phase1-structure-resume-v1:1",
        "inputs": {"block": 7},
    }:
        raise ValueError("Recovery authorizes only original block index 7.")
    response = run_block(7, INPUT)
    response["measurement_id"] = request["measurement_id"]
    write_json(response_path, response)


if __name__ == "__main__":
    main()
'''


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_events(directory):
    return [json.loads(line) for line in (directory / "events.jsonl").read_text(encoding="utf-8").splitlines()]


def check_response(path, measurement_id, manifest_entry):
    data = read_json(path)
    if data["measurement_id"] != measurement_id or data["block"] != manifest_entry:
        raise ValueError(f"Response identity differs from the reviewed block: {path}")
    scheduled = {(n, method, seed) for n in CHECKPOINTS for method in METHODS
                 for seed in ((None,) if method == "pca" else SEEDS)}
    observed = {(r["checkpoint"], r["method"], r["seed"]) for r in data["fits"]}
    if observed != scheduled or len(data["fits"]) != len(scheduled):
        raise ValueError(f"Response is missing scheduled pipelines or contains duplicates: {path}")
    for row in data["fits"]:
        if "fit_error" not in row:
            for view in ("query", "paired") if row["checkpoint"] == 40 else ("query",):
                for stratum in ("all", "coexistence"):
                    if not {"rows", "nrmse", "geometry"}.issubset(row[view][stratum]):
                        raise ValueError(f"Incomplete scoring response: {path}")
    failed = sum("fit_error" in r for r in data["fits"])
    if data["observations"] != {
        "completed_pipelines": len(scheduled) - failed,
        "failed_pipelines": failed,
        "virtual_training_spectra": 40,
        "physical_measurements": 0,
    }:
        raise ValueError(f"Response counts differ from the scheduled block: {path}")
    # Re-encoding rejects nonfinite numeric outputs.
    json.dumps(data, allow_nan=False)
    return data


def stage():
    charter_path = ROOT / "campaigns" / f"{CHARTER}.json"
    old = factory.load_charter(charter_path, ROOT)
    approval = factory._approval(charter_path, ROOT, old)
    status = factory.campaign_status(charter_path, ROOT)
    events = read_events(ORIGINAL)
    completed = {e["step"]: e for e in events if e["type"] == "completed"}
    failed = [e for e in events if e["type"] == "failed"]
    if status["status"] != "failed" or sorted(completed) != list(range(1, 7)):
        raise ValueError("Expected six logged blocks in a terminal failed campaign.")
    if len(failed) != 1 or failed[0]["step"] != 7 or not failed[0]["error"].startswith("TimeoutExpired"):
        raise ValueError("Expected the recorded controller timeout in original block 7.")
    if (ORIGINAL / "steps" / "0008").exists():
        raise ValueError("Original block 8 already has artifacts; investigate before creating a recovery.")
    manifest = read_json(SOURCE / "manifest.json")
    receipts = []
    for step in range(1, 8):
        work = ORIGINAL / "steps" / f"{step:04d}"
        started = next(e for e in events if e["type"] == "started" and e["step"] == step)
        request, decision, response = (work / f"{name}.json" for name in ("request", "decision", "response"))
        if sha256_file(request) != started["request_sha256"] or sha256_file(decision) != started["decision_sha256"]:
            raise ValueError(f"Original request or decision changed: block {step}")
        if read_json(request) != {
            "schema_version": 1, "measurement_id": f"{CHARTER}:{step}", "inputs": {"block": step - 1}
        }:
            raise ValueError(f"Unexpected original request: block {step}")
        verified = check_response(response, f"{CHARTER}:{step}", manifest["blocks"][step - 1])
        if step in completed and read_json(work / "result.json")["observations"] != verified["observations"]:
            raise ValueError(f"Response differs from the originally logged observations: block {step}")
        receipts.append({
            "step": step,
            "artifact": response.relative_to(ROOT).as_posix(),
            "sha256": sha256_file(response),
            "outcome": "factory_completed" if step in completed else "recovered_worker_response",
            "mlflow_run_id": completed.get(step, {}).get("mlflow_run_id"),
            "observations": verified["observations"],
        })

    RECOVERY.mkdir(parents=True, exist_ok=False)
    for relative in FILES:
        target = RECOVERY / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(ROOT / relative, target)
        if sha256_file(target) != approval["fingerprints"][f"source:{relative}"]:
            raise ValueError(f"Recovery copy differs from originally approved source: {relative}")
    write_json(RECOVERY / "recovery-inputs.json", {
        "source_charter": CHARTER,
        "source_charter_sha256": sha256_file(charter_path),
        "source_approval_sha256": sha256_file(ORIGINAL / "charter.approval.json"),
        "source_ledger_sha256": sha256_file(ORIGINAL / "events.jsonl"),
        "source_failure": failed[0],
        "responses": receipts,
        "remaining_original_block": 8,
        "remaining_virtual_training_spectra": 40,
        "physical_measurements": 0,
    })
    (RECOVERY / "measurement.py").write_text(WORKER, encoding="utf-8")
    config = (ROOT / "research-factory.toml").read_text(encoding="utf-8")
    start = config.index("source_files = [")
    end = config.index("]", start) + 1
    pins = "source_files = " + json.dumps([*FILES, "recovery-inputs.json"], indent=4)
    (RECOVERY / "research-factory.toml").write_text(config[:start] + pins + config[end:], encoding="utf-8")

    charter = deepcopy(old)
    charter["charter_id"] = RESUME
    charter["goal"]["question"] = (
        "Complete only the final 40-spectrum training history (original block 8) of the "
        "property-free P5 Synthetic D study. Preserve blocks 1–6 and the recovered block 7 response."
    )
    charter["budget"] = {"max_total_measurements": 1, "max_new_measurements": 1}
    charter["policy"]["schedule"] = [{"block": 7}]
    path = RECOVERY / "charter.json"
    write_json(path, charter)
    checked = factory.load_charter(path, RECOVERY)
    print(json.dumps({
        "charter": str(path), "project": str(RECOVERY),
        "approval_phrase": factory.approval_phrase(checked, sha256_file(path)),
        "registered_prior_blocks": 6,
        "recovered_worker_blocks": 1,
        "remaining_replay_blocks": 1,
        "remaining_virtual_training_spectra": 40,
    }, indent=2))


def summarize():
    manifest = read_json(SOURCE / "manifest.json")
    receipt = read_json(RECOVERY / "recovery-inputs.json")
    if sha256_file(ORIGINAL / "events.jsonl") != receipt["source_ledger_sha256"]:
        raise ValueError("The original event ledger changed after recovery was prepared.")
    campaign = RECOVERY / "runs" / "_campaigns" / RESUME
    state = factory.campaign_status(RECOVERY / "charter.json", RECOVERY)
    if state["status"] != "complete" or state["completed_steps"] != 1:
        raise ValueError("The one-block recovery cartridge has not completed.")
    blocks = []
    for index, previous in enumerate(receipt["responses"]):
        path = ROOT / previous["artifact"]
        if sha256_file(path) != previous["sha256"]:
            raise ValueError(f"Recorded original response changed: {path}")
        blocks.append(check_response(path, f"{CHARTER}:{index + 1}", manifest["blocks"][index]))
    last_response = campaign / "steps" / "0001" / "response.json"
    blocks.append(check_response(last_response, f"{RESUME}:1", manifest["blocks"][7]))
    done = next(event for event in read_events(campaign) if event["type"] == "completed")
    metrics, raw = map_metrics(blocks)
    votes = gate_votes(metrics, blocks)
    gates = {}
    for key in next(iter(votes.values())):
        if key == "cluster_evidence":
            continue
        row = [vote[key] for vote in votes.values()]
        passed, scorable = row.count(True), len(row) - row.count(None)
        gates[key] = {"passing": passed, "scorable": scorable,
                      "status": "pass" if passed >= 3 else "inconclusive" if scorable < 3 else "miss"}
    recommendation = (
        "PIMA K=3" if any(gates[key]["status"] == "pass" for key in ("k3_prediction", "k3_clustering")) else
        "PIMA K=1" if any(gates[key]["status"] == "pass" for key in ("k1_prediction", "k1_geometry"))
        else "PCA plus ridge as the reference"
    )
    map_scores = []
    for map_id, entries in metrics.items():
        for (checkpoint, method, view, stratum), values in entries.items():
            map_scores.append(dict(map=map_id, checkpoint=checkpoint, method=method, view=view,
                                   stratum=stratum, **values))
    output = RECOVERY / "phase1_summary"
    output.mkdir(exist_ok=True)
    write_json(output / "summary.json", {
        "recommendation": recommendation, "gates": gates, "votes": votes,
        "map_metrics": map_scores, "fit_metrics": raw, "original_responses": receipt["responses"],
        "final_response": {"sha256": sha256_file(last_response), "mlflow_run_id": done["mlflow_run_id"]},
    })
    lines = [
        "# P5 Phase 1 combined results", "",
        f"Follow-up recommendation: **{recommendation}**.", "",
        "Seven responses come from the original charter. The first six were logged by the factory. "
        "Block 7 is a validated worker response recovered after a controller timeout. "
        "The remaining block comes from the separate one-block local charter.", "",
        "| Training pairs | PCA plus ridge | PIMA K=1 | PIMA K=3 |", "| ---: | ---: | ---: | ---: |",
    ]
    for n in CHECKPOINTS:
        row = []
        for method in METHODS:
            values = [data[(n, method, "query", "all")]["nrmse"] for data in metrics.values()]
            row.append(point(sum(values) / len(values) if all(x is not None for x in values) else None))
        lines.append(f"| {n} | " + " | ".join(row) + " |")
    lines += ["", "See summary.json for map, seed, history, coexistence, and paired-view results.", ""]
    (output / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print(output / "summary.md")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("stage", "summarize"))
    args = parser.parse_args()
    {"stage": stage, "summarize": summarize}[args.action]()
