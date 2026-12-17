"""Stage immutable published parent banks and validate an unsigned E145 registration draft."""

import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile


E142_COMMIT = "6068e2eb195ce9339d8e8d194f44c1a49286e075"
SLUGS = {142: "p5-phase-attribution", 143: "p5-tmd-phase-replication", 144: "p5-alloy-phase-replication"}
FILES = {"nominal": ("nominal.npz", "nominal.npz"), "evaluation": ("development.npz", "evaluation.npz"),
         "settings": ("registration.json", "settings.json"), "campaign": ("campaign.json", "campaign.json"),
         "gate": ("headroom_gate.json", "gate.json")}
ARMS = ("recipe_ei", "nominal_phase", "masked_censored", "masked_equality", "measured_censored", "measured_equality")
PARENT_ARMS = {"recipe_ei", "nominal_phase", "masked_vec", "measured_phase"}
ENDPOINTS = ("early", "final")
COMMON_FIELDS = {"x.npy", "composition.npy", "vec.npy"}


def sha(contents):
    return hashlib.sha256(contents).hexdigest()


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def frozen_write(path, value):
    if path.is_file():
        if path.read_bytes() != value:
            raise FileExistsError(f"existing staged bytes differ: {path.name}")
        return
    with path.open("xb") as output:
        output.write(value)


def json_bytes(value):
    return (json.dumps(value, indent=2, allow_nan=False) + "\n").encode()


def git_show(repository, commit, relative):
    return subprocess.check_output(["git", "-C", str(repository), "show", f"{commit}:{relative}"])


def completed_job(receipt, stage, raw_file, checksum):
    jobs = [row for row in receipt["jobs"] if (row["stage"], row["state"], row["exit_code"], row["raw_result"],
                                             row["raw_result_sha256"]) == (stage, "COMPLETED", "0:0", raw_file, checksum)]
    if len(jobs) != 1:
        raise ValueError(f"expected one completed published {stage} job certifying the archived raw bytes")
    return jobs[0]["job_id"]


def valid_gate(gate, settings, observed_headroom, expected):
    if any(gate.get(key) != value for key, value in expected.items()):
        raise ValueError("baseline gate does not bind the designated source, worker and headroom")
    margin = settings["headroom_margin"]
    baselines = gate["baseline_regret"]
    if (set(baselines) != {"recipe_ei", "nominal_phase"} or set(settings["headroom_endpoints"]) != set(ENDPOINTS)
            or any(set(row) != set(ENDPOINTS) or any(not math.isfinite(value) for value in row.values())
                   for row in baselines.values())):
        raise ValueError("baseline qualification receipt has incomplete endpoints")
    eligible = [endpoint for endpoint in ENDPOINTS if all(row[endpoint] >= margin for row in baselines.values())]
    if not eligible or gate["continues"] is not True or gate["qualifying_endpoints"] != eligible:
        raise ValueError("parent did not pass the actual common baseline headroom gate")
    observed = observed_headroom["baseline_regret"]
    if (set(observed) != set(baselines)
            or any(set(observed[arm]) != set(row)
                   or any(not math.isclose(observed[arm][endpoint], value, rel_tol=0, abs_tol=1e-12)
                          or (observed[arm][endpoint] >= margin) != (value >= margin)
                          for endpoint, value in row.items())
                   for arm, row in baselines.items())):
        raise ValueError("campaign changed its published baseline qualification values")
    return eligible


def verify_paths(parent, settings):
    if (parent["mode"] != "campaign" or parent["experiment"] != settings["experiment"]
            or parent["development_rows"] != settings["nominal_recipe_count"]
            or settings["counts"] != {"start": 12, "early": [13, 20], "total": 40}
            or settings["starts"] != 24 or len(parent["trials"]) != settings["starts"]):
        raise ValueError("published parent does not contain the exact complete fixed reserved campaign")
    starts = set()
    for record in parent["trials"]:
        initial = record["paid"]
        if len(initial) != 12 or len(set(initial)) != 12 or tuple(sorted(initial)) in starts:
            raise ValueError("a published reserved start is malformed or repeated")
        starts.add(tuple(sorted(initial)))
        if not PARENT_ARMS.issubset(record["arms"]):
            raise ValueError("parent did not record all four policies reused by the censoring comparison")
        for name in PARENT_ARMS:
            path = record["arms"][name]
            sites = path["sites"]
            if (len(sites) != 40 or len(set(sites)) != 40 or sites[:12] != initial or len(path["assays"]) != 40
                    or len(path["regret"]) != 40 or any(type(site) is not int or not 0 <= site < parent["development_rows"]
                                                        for site in sites)):
                raise ValueError("required parent paid trajectories are incomplete or misaligned")


def verify_payloads(files):
    for key, expected in (("nominal", COMMON_FIELDS | {"source_ids.npy"}),
                          ("evaluation", COMMON_FIELDS | {"y.npy", "structure.npy"})):
        with ZipFile(io.BytesIO(files[key])) as tape:
            if len(tape.namelist()) != len(expected) or set(tape.namelist()) != expected:
                raise ValueError(f"unexpected public or evaluator-only fields in {key}")


def qualify_parent(number, read_member, files):
    settings, campaign, gate = (json.loads(files[key]) for key in ("settings", "campaign", "gate"))
    if settings["experiment"] != number or settings["nominal_inputs_sha256"] != sha(files["nominal"]):
        raise ValueError("publication tabular inputs do not match the registered nominal tape")
    expected = {"experiment": number, "registration_sha256": sha(files["settings"]),
                "dataset_sha256": sha(files["evaluation"])}
    if any(campaign.get(key) != value for key, value in expected.items()):
        raise ValueError("reserved campaign is not bound to the published registration and data")
    execution = json.loads(read_member("execution_receipt.json"))
    if execution["experiment"] != number:
        raise ValueError("execution receipt identifies the wrong parent")
    run = completed_job(execution, "campaign", "campaign.json", sha(files["campaign"]))
    if number == 142:
        inherited = read_member("e141_registration.json")
        headroom = read_member("e141_headroom.json")
        if (settings["parent_registration_sha256"] != sha(inherited)
                or settings["parent_headroom_sha256"] != sha(headroom)
                or settings["parent_headroom_gate_sha256"] != sha(files["gate"])
                or settings["dataset_sha256"] != expected["dataset_sha256"]
                or campaign["worker_sha256"] != settings["wrapper_sha256"]
                or any(campaign.get(key) != settings[key] for key in ("parent_registration_sha256", "parent_headroom_sha256",
                                                                     "parent_headroom_gate_sha256", "nominal_inputs_sha256"))):
            raise ValueError("E142 did not preserve the inherited E141 baseline qualification chain")
        gate_settings = json.loads(inherited)
        if any(gate_settings[k] != settings[k] for k in ("counts", "phase", "seed", "starts", "panels_sha256",
                                                       "nominal_inputs_sha256", "nominal_recipe_count")):
            raise ValueError("E142 changed E141 original starts or model settings")
        gate_binding = {**expected, "experiment": 141, "registration_sha256": sha(inherited),
                        "worker_sha256": settings["parent_worker_sha256"], "headroom_sha256": sha(headroom)}
        endpoint_tape = {"baseline_regret": campaign["parent_baseline_regret"]}
        inherited_experiment = 141
    else:
        headroom = read_member("headroom.json")
        completed_job(execution, "headroom", "headroom.json", sha(headroom))
        worker_hash = settings["worker_sha256"]
        if (campaign["worker_sha256"] != worker_hash or campaign["headroom_sha256"] != sha(headroom)
                or campaign["headroom_gate_sha256"] != sha(files["gate"])):
            raise ValueError("reserved campaign did not use this bank's exact baseline release")
        gate_settings = settings
        gate_binding = {**expected, "worker_sha256": worker_hash, "headroom_sha256": sha(headroom)}
        endpoint_tape = json.loads(headroom)
        inherited_experiment = number
    eligible = valid_gate(gate, gate_settings, endpoint_tape, gate_binding)
    if number == 142 and campaign["parent_qualifying_endpoints"] != eligible:
        raise ValueError("E142 changed the set of E141 qualifying endpoints")
    verify_paths(campaign, settings)
    verify_payloads(files)
    return {"headroom_experiment": inherited_experiment, "qualifying_endpoints": eligible,
            "headroom_margin_mev_atom": gate_settings["headroom_margin"], "confirmed_headroom": gate["baseline_regret"],
            "reserved_campaign_job_id": run, "reserved_starts": settings["starts"],
            "rows": settings["nominal_recipe_count"], "parent_panels_sha256": settings["panels_sha256"]}


def stage_bank(base, repository, number, commit):
    if not re.fullmatch(r"[0-9a-f]{40}", commit) or (number == 142 and commit != E142_COMMIT):
        raise ValueError("supply the exact verified full parent publication commit")
    slug = SLUGS[number]
    prefix = f"studies/{slug}/"
    archive_path = f"artifacts/p5-experiment-{number:04d}-{slug}.zip"
    manifest = json.loads(git_show(repository, commit, "artifacts/manifest.json"))
    published = next(row for row in manifest["archives"] if row["path"] == archive_path)
    readable = {row["path"]: row for row in manifest["readable_snapshots"]}
    published_zip = git_show(repository, commit, archive_path)
    if sha(published_zip) != published["sha256"] or len(published_zip) != published["bytes"]:
        raise ValueError("immutable archive does not match the published archive manifest")
    with ZipFile(io.BytesIO(published_zip)) as archive:
        def read_member(name):
            relative = prefix + name
            member = archive.read(relative)
            if relative in readable:
                pinned = readable[relative]
                if (sha(member) != pinned["sha256"] or len(member) != pinned["bytes"]
                        or sha(git_show(repository, commit, relative)) != pinned["sha256"]):
                    raise ValueError(f"archived copy differs from committed readable source: {name}")
            return member

        files = {key: read_member("e141_headroom_gate.json" if number == 142 and key == "gate" else original)
                 for key, (original, _) in FILES.items()}
        qualification = qualify_parent(number, read_member, files)
    entries = {key: {"file": f"e{number}_{suffix}", "sha256": sha(files[key])}
               for key, (_, suffix) in FILES.items()}
    for key, entry in entries.items():
        staged = base / entry["file"]
        if staged.is_file() and digest(staged) != entry["sha256"]:
            raise FileExistsError(f"existing staged parent differs: {staged.name}")
    receipt = {"experiment": number, "commit": commit, "archive": archive_path, "archive_sha256": published["sha256"],
               **qualification, "files": entries}
    for key, entry in entries.items():
        frozen_write(base / entry["file"], files[key])
    frozen_write(base / f"e{number}_parent_receipt.json", json_bytes(receipt))
    return receipt


def registration_draft(base, requested):
    if len(set(requested)) != len(requested) or 142 not in requested:
        raise ValueError("the explicit bank selection must include the original E142 development tape")
    banks, parents = {}, {}
    for number in sorted(requested):
        path = base / f"e{number}_parent_receipt.json"
        receipt = read(path)
        if receipt["experiment"] != number or set(receipt["files"]) != set(FILES):
            raise ValueError("staged parent receipt does not match exact required files")
        data = {}
        for key, entry in receipt["files"].items():
            if entry["file"] != f"e{number}_{FILES[key][1]}" or digest(base / entry["file"]) != entry["sha256"]:
                raise ValueError(f"staged E{number} file is unsealed: {key}")
            data[key] = (base / entry["file"]).read_bytes()
        gate = json.loads(data["gate"])
        verify_paths(json.loads(data["campaign"]), json.loads(data["settings"]))
        if gate["continues"] is not True or gate["qualifying_endpoints"] != receipt["qualifying_endpoints"]:
            raise ValueError("staged parent does not retain its passing qualification endpoints")
        verify_payloads(data)
        key = f"e{number}"
        banks[key] = receipt["files"]
        parents[key] = {"commit": receipt["commit"], "headroom_experiment": receipt["headroom_experiment"],
                        "qualifying_endpoints": receipt["qualifying_endpoints"], "parent_receipt_sha256": digest(path)}
    settings = {"experiment": 145, "arms": ARMS, "banks": banks, "parent_eligibility": parents,
                "worker_sha256": digest(base / "worker.py"), "frozen_worker_sha256": digest(base / "frozen_worker.py"),
                "attribution_worker_sha256": digest(base / "attribution_worker.py"), "analyzer_sha256": digest(base / "analyze.py"),
                "preflight_sha256": digest(base / "preflight.json"),
                "inference": {"familywise_alpha": 0.05, "bootstrap_draws": 30000, "bootstrap_seed": 14520261218},
                "paired_contrast_endpoint_count": 20 * len(banks),
                "interpretation": "Reproduce four archived paths per bank. Evaluate paired simple-regret changes on counts 13–20 and 40. "
                                  "Comparisons span all admitted banks, with prior headroom-qualified periods informing transfer and other periods descriptive."}
    frozen_write(base / "registration.draft.json", json_bytes(settings))
    return settings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    stage = commands.add_parser("stage")
    stage.add_argument("repository", type=Path)
    stage.add_argument("parent", type=int, choices=SLUGS)
    stage.add_argument("commit")
    draft = commands.add_parser("draft")
    draft.add_argument("banks", type=int, nargs="+", choices=SLUGS)
    args = parser.parse_args()
    if args.command == "stage":
        print(json.dumps(stage_bank(args.base, args.repository, args.parent, args.commit), indent=2))
    else:
        print(json.dumps(registration_draft(args.base, args.banks), indent=2))


if __name__ == "__main__":
    main()
