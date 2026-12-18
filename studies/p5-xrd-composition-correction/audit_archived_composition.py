"""Count changes in elemental inventories in the public E140 archive."""

import argparse
from ast import literal_eval
from collections import Counter
import csv
import gzip
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from zipfile import ZipFile


STUDY = Path("studies/p5-sqs-observation-leverage")
ARCHIVE = Path("artifacts/p5-experiment-0140-p5-sqs-observation-leverage.zip")


def elemental_inventory(snapshot):
    structure = literal_eval(snapshot)
    inventory = Counter()
    for site in structure["sites"]:
        species = site["species"]
        if len(species) != 1 or species[0]["occu"] != 1:
            raise ValueError("This archive must use one fully occupied species per site.")
        inventory[species[0]["element"]] += 1
    return inventory


def audit(project_dir):
    labels = json.loads((project_dir / STUDY / "nominal_roster.json").read_bytes())
    receipt = json.loads((project_dir / STUDY / "selected_source_rows_receipt.json").read_bytes())
    nominal = {row["fid"]: Counter(dict(row["counts"])) for row in labels}
    if len(nominal) != len(labels):
        raise ValueError("Duplicate nominal source IDs.")
    with ZipFile(project_dir / ARCHIVE) as package:
        source = package.read(str(STUDY.as_posix() + "/" + receipt["export"]))
    actual_hash = sha256(source).hexdigest()
    if actual_hash != receipt["export_sha256"]:
        raise ValueError("The raw row export does not match the published receipt.")
    rows = csv.DictReader(StringIO(gzip.decompress(source).decode("utf-8-sig")))
    opened = set()
    counts = Counter({"nominal_initial_mismatch": 0, "initial_relaxed_mismatch": 0, "nominal_relaxed_mismatch": 0})
    for row in rows:
        fid = row["fid"]
        if fid in opened:
            raise ValueError(f"Duplicate raw source ID {fid}.")
        opened.add(fid)
        initial = elemental_inventory(row["structure_ini_as_dict"])
        relaxed = elemental_inventory(row["structure_as_dict"])
        counts["nominal_initial_mismatch"] += initial != nominal[fid]
        counts["initial_relaxed_mismatch"] += initial != relaxed
        counts["nominal_relaxed_mismatch"] += nominal[fid] != relaxed
    if opened != nominal.keys() or len(opened) != receipt["n_rows"]:
        raise ValueError("The verified raw export and frozen nominal roster do not match.")
    return {"archive": ARCHIVE.as_posix(), "source_rows_sha256": actual_hash, "rows_checked": len(opened), **counts}


if __name__ == "__main__":
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("project_dir", type=Path)
    args = arguments.parse_args()
    print(json.dumps(audit(args.project_dir), indent=2))
