"""Bind E132 to the archived Yang PBE formulas and cell-shape deviations."""

import argparse
from hashlib import file_digest, sha256
from io import BytesIO
import json
from pathlib import Path
import re

import numpy as np
from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent / "p5-e129-physics-prior"
SPECIES = ("K", "Rb", "Cs", "MA", "FA", "Ca", "Sr", "Ba", "Ge", "Sn", "Pb", "Cl", "Br", "I")
TOKEN = re.compile(r"(" + "|".join(SPECIES) + r")([0-9]+(?:\.[0-9]+)?)?")
STRUCTURE_COLUMNS = (
    "Deviation of Cubicity b axis", "Deviation of Cubicity c axis", "Deviation of Cubicity at alpha",
    "Deviation of Cubicity at beta", "Deviation of Cubicity at gamma",
)
FIELDS = ("b", "c", "alpha", "beta", "gamma")
UNIT_WITNESS = "FAGeBr2.25Cl0.75"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def write_atomic(path, contents):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(contents)
    temporary.replace(path)


def formula_key(formula):
    plain = formula.replace("_", "").strip()
    matches = list(TOKEN.finditer(plain))
    amounts = {token[1]: float(token[2] or 1) for token in matches}
    check("".join(token[0] for token in matches) == plain and len(amounts) == len(matches),
          f"Unsupported workbook formula {formula}.")
    fractions = np.array([amounts.get(element, 0) for element in SPECIES])
    for start, end, expected_sum in ((0, 5, 1), (5, 11, 1), (11, 14, 3)):
        check(np.isclose(fractions[start:end].sum(), expected_sum, atol=1e-8, rtol=0),
              f"Unexpected sublattice occupancy in workbook formula {formula}.")
        fractions[start:end] /= expected_sum
    return tuple(np.round(fractions, 8))


def workbook_rows(sheet, x, formulas):
    header = next(sheet.iter_rows(min_row=1, max_row=1, max_col=9, values_only=True))
    check(header[0] == "Formula" and header[3] == "SLME @ 5um" and header[4:9] == STRUCTURE_COLUMNS,
          "Expected Yang PBE formula, 5 µm SLME and the five cubicity columns.")
    records = {}
    for number, (formula,) in enumerate(sheet.iter_rows(min_row=2, max_col=1, values_only=True), start=2):
        key = formula_key(formula)
        check(key not in records, f"The author workbook repeats the normalized formula {formula}.")
        records[key] = (number, formula)
    check(len(records) == 488 and sum(key[2] == 1 for key in records) == 76, "The pure-Cs candidate roster changed.")
    check(x.shape == (76, 14) and formulas.shape == (76,), "Unexpected E129 nominal recipe shape.")
    saved_keys = [tuple(np.round(row, 8)) for row in x]
    check(saved_keys == sorted(saved_keys) and len(set(saved_keys)) == 76, "E129 recipe ordering is not canonical.")
    check(set(saved_keys) == {key for key in records if key[2] == 1}, "The E129 nominal roster differs from the workbook.")
    ordered = [records[key] for key in saved_keys]
    check(all(formula_key(formula) == key for formula, key in zip(formulas, saved_keys)), "The E129 formula text and recipe arrays disagree.")
    check([formula for _, formula in ordered] == formulas.tolist(), "The exact source formula strings differ from E129.")
    witness_row = records[formula_key(UNIT_WITNESS)][0]
    return ordered, witness_row


def assemble(base, parent, metadata_only=False):
    protocol_path = base / "registration.json"
    protocol = json.loads(protocol_path.read_text(encoding="utf-8-sig"))
    workbook = parent / "perovs_data_final.xlsx"
    original = parent / "development.npz"
    book_hash = digest(workbook)
    parent_hash = digest(original)
    check(book_hash == protocol["publisher_workbook_sha256"], "Pinned publisher workbook SHA-256 differs.")
    check(parent_hash == protocol["e129_development_sha256"], "Pinned E129 development SHA-256 differs.")
    book = load_workbook(workbook, read_only=True, data_only=True)
    if "PBE" not in book.sheetnames:
        raise ValueError("The PBE source worksheet was not found.")
    sheet = book["PBE"]
    with np.load(original, allow_pickle=False) as parent_archive:
        x, formulas = parent_archive["x"], parent_archive["formulas"]
        ordered, witness_row = workbook_rows(sheet, x, formulas)
        if metadata_only:
            book.close()
            print("Verified workbook header and exact 76-row pure-Cs recipe join. No property or structure values extracted.")
            return
        frozen = {key: parent_archive[key] for key in parent_archive.files}
    # This author example is in the paper and outside the pure-Cs replay roster.
    witness = float(sheet.cell(witness_row, 5).value)
    check(np.isfinite(witness) and abs(witness - 0.164) <= 0.0006,
          "The workbook's 16.4% paper example does not validate raw fraction units; review source units.")
    archive_rows = [index for index, _ in ordered]
    published_property = np.asarray([sheet.cell(index, 4).value for index in archive_rows], dtype=float)
    np.testing.assert_array_equal(published_property * 100, frozen["y"])
    observed_dc = np.asarray([
        [sheet.cell(index, col).value for col in range(5, 10)] for index in archive_rows
    ], dtype=float)
    book.close()
    check(observed_dc.shape == (76, 5) and np.isfinite(observed_dc).all() and np.all(observed_dc >= 0),
          "The source has missing or invalid percent-of-cubicity component ratios.")
    # Publisher equation (8) is a per-recipe mean, computed from the paid components by the worker.
    sink = BytesIO()
    np.savez_compressed(sink, **frozen, observed_dc=observed_dc)
    payload = sink.getvalue()
    write_atomic(base / "development.npz", payload)
    receipt = {
        "experiment": 132,
        "registration_sha256": digest(protocol_path),
        "source_doi": protocol["source_doi"],
        "publisher_commit": protocol["publisher_commit"],
        "workbook_sha256": book_hash,
        "parent_development_sha256": parent_hash,
        "development_sha256": sha256(payload).hexdigest(),
        "source_worksheet": "PBE",
        "observed_dc_excel_columns": ["E", "F", "G", "H", "I"],
        "observed_dc_columns": list(FIELDS),
        "observed_dc_headers": list(STRUCTURE_COLUMNS),
        "observed_dc_units": "dimensionless fractional absolute relative deviations",
        "equation_8": "Arithmetic mean of the five dimensionless components. The worker derives this per paid recipe.",
        "source_unit_witness": {
            "formula": UNIT_WITNESS, "paper_deviation_percent_rounded": 16.4, "workbook_b_axis_fraction": witness,
        },
        "development_rows": len(archive_rows),
        "canonical_workbook_row_indices": archive_rows,
        "source_join": "Exact formula strings and normalized 14-component keys in frozen E129 order, with exact target parity.",
        "archive_fields": {name: list(array.shape) for name, array in {**frozen, "observed_dc": observed_dc}.items()},
        "policy_scope": "Only nominal recipe inputs, paid cubicity and paid SLME enter E132 policy decisions.",
    }
    write_atomic(base / "input_receipt.json", (json.dumps(receipt, indent=2, allow_nan=False) + "\n").encode("utf-8"))
    print("Verified 76 E129 formulas and 380 archived PBE deviations. Wrote development.npz and input_receipt.json.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default=ROOT, type=Path)
    parser.add_argument("--parent", default=PARENT, type=Path)
    parser.add_argument("--metadata-only", action="store_true")
    args = parser.parse_args()
    assemble(args.base, args.parent, args.metadata_only)


if __name__ == "__main__":
    main()
