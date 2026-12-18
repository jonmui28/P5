"""Verify descriptive adaptive versus fixed schedule effects on matched E165 starts."""
import argparse
import json
from pathlib import Path

import numpy as np

from independent_series_audit import completed_campaign, read, require, sha


REFERENCE = "a4a38df8e5fe2bf6cacf0f7bebf41e3a9f02b83232fbfb5ad974a3c8353372fd"


def compare(stage, reference):
    raw, _ = completed_campaign(stage,166)
    require(sha(reference) == REFERENCE, "descriptive comparison does not use the exact published E165 record")
    fixed, adaptive = read(reference),read(raw)
    require(fixed["experiment"] == 165 and adaptive["experiment"] == 166,
            "incorrect frozen schedule or adaptive result")
    settings = read(stage/"registration.json")
    lo, hi = settings["counts"]["early"]
    banks = {}
    for bank, adaptive_case in adaptive["banks"].items():
        fixed_case = fixed["banks"][bank]
        require(fixed_case["rows"] == adaptive_case["rows"] and fixed_case["optimum"] == adaptive_case["optimum"],
                f"{bank}: candidate scope and optimum differ")
        early, terminal = [], []
        for different, current in zip(fixed_case["trials"], adaptive_case["trials"],strict=True):
            require(different["paid"] == current["paid"] and different["arms"]["recipe_ei"] == current["arms"]["recipe_ei"],
                    f"{bank}: fixed schedule history or exact recipe baseline differs")
            gain = np.asarray(different["arms"]["measured"]["regret"]) - current["arms"]["measured"]["regret"]
            early.append(float(gain[lo-1:hi].mean()))
            terminal.append(float(gain[-1]))
        banks[bank] = {"paired_early_gain":float(np.mean(early)),"paired_terminal_gain":float(np.mean(terminal)),
                       "per_start_early_gain":early,"per_start_terminal_gain":terminal}
    return {"experiment":166,"fixed_reference":165,"fixed_reference_sha256":REFERENCE,
            "comparison":"Descriptive E165 fixed minus E166 adaptive measured regret","banks":banks}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",type=Path)
    p.add_argument("reference",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    a.output.write_text(json.dumps(compare(a.stage,a.reference),indent=2,allow_nan=False)+"\n",encoding="utf-8")
