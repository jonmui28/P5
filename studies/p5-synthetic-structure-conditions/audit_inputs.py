"""Export the matching synthetic evaluator tapes for cross-platform audit."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

import generator


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registration", type=Path)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    registration = json.loads(args.registration.read_text(encoding="utf-8"))
    target, intact, independent = [], [], []
    for part in range(16):
        result = json.loads((args.results / f"part-{part}.json").read_text(encoding="utf-8"))
        for family in result["families"]:
            planned = registration["families"][len(target)]
            if family["seed"] != planned["seed"]:
                raise ValueError("Evaluator regeneration differs from the registered family order.")
            scan_codes, null_codes = [], []
            y = None
            for key, cell in registration["cells"].items():
                data = generator.world(family["seed"], cell)
                y = np.ascontiguousarray(data["y"], dtype="<f8")
                if hashlib.sha256(y.tobytes()).hexdigest() != family["cells"][key]["objective_sha256"]:
                    raise ValueError("Evaluator regeneration did not match the original target tape.")
                scan_codes.append(data["signal"])
                null_codes.append(data["null_signal"])
            target.append(y)
            intact.append(scan_codes)
            independent.append(null_codes)
    np.savez_compressed(args.results / "evaluator_tapes.npz", target=target, intact=intact,
                        independent=independent, cells=list(registration["cells"]))


if __name__ == "__main__":
    main()
