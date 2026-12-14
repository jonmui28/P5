"""Separate public recipe inputs and sealed GPSS development outcomes."""
import hashlib
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).parent
ROOT = HERE.parents[2]
SOURCE = ROOT / "tmp/p5-e108-run/e108/ARCHIVED_GPSS_INPUT.npz"
EXPECTED_SHA = "0faefde02108f9a06180e9904f18b4c76e2faf40e03850c50c6d508981102ac1"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def fingerprint(path):
    return {
        "file": path.name,
        "bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def main():
    source_pin = fingerprint(SOURCE)
    check(source_pin["sha256"] == EXPECTED_SHA, "Wrong E108 source")
    with np.load(SOURCE, allow_pickle=False) as data:
        recipes = data["x"]
        ids = data["site_ids"]
        axis = data["angles_deg"]
        spectra = data["xrd_counts"]
        conductivity = data["ionic_conductivity_s_cm"]
        formula_group = data["formula_group"]

    n = len(ids)
    check(n == 352 and len(np.unique(ids)) == n, "Unexpected lot identities")
    check(recipes.shape == (352, 22) and np.isfinite(recipes).all(), "Invalid recipe array")
    check(len(np.unique(recipes, axis=0)) == n, "Duplicate total recipe keys")
    check(axis.shape == (8282,) and np.isfinite(axis).all() and np.all(np.diff(axis) > 0), "Invalid XRD axis")
    check(spectra.shape == (352, 8282) and np.all((spectra > 0).any(axis=1)), "Invalid native XRD counts")
    check(conductivity.shape == (n,) and np.all(np.isfinite(conductivity) & (conductivity > 0)), "Invalid conductivity")
    check(formula_group.shape == (n,), "Invalid nominal formula groups")

    public = HERE / "gpss_development_public.npz"
    private = HERE / "gpss_development_evaluator.npz"
    np.savez_compressed(public, x=recipes, ids=ids, blocks=np.zeros(n, dtype=np.int16), formula_group=formula_group, theta=axis)
    np.savez_compressed(private, ids=ids, y=np.log10(conductivity), spectra=spectra, angle=axis)

    result = {
        "scope": "Development-only E114 candidate environment from measured E108 archive. Holds one finite adaptive historical campaign.",
        "source": source_pin,
        "source_record": "https://zenodo.org/records/19396297",
        "p5_archive_provenance": "https://github.com/jonmui28/P5/blob/main/studies/p5-gpss-long-horizon-xrd-replay/DATA_PROVENANCE.md",
        "recipe_rows": n,
        "nominal_formula_groups": len(np.unique(formula_group)),
        "known_independent_campaigns": 1,
        "native_angle_channels": len(axis),
        "eligible_same_lot_records": n,
        "objective": "maximize log10 publisher-corrected room-temperature ionic conductivity in S/cm",
        "physically_independent_repeats": "No eligible independently prepared exactly repeated total recipe in this deduplicated design archive.",
        "repeat_based_phase_diagnostic": "unavailable",
        "input": {
            "public_recipe_npz": fingerprint(public),
            "public_schema": {"x":"E108 21 normalized nominal elemental fractions and a scaled target temperature", "ids":"canonical publisher synthesis lot ID", "blocks":"one known campaign only", "formula_group":"same nominal normalized elemental composition", "theta":"public calibrated instrument axis in degrees 2theta"},
            "evaluator_only_npz": fingerprint(private),
            "evaluator_schema": {"ids":"same canonical keys/order as public file", "y":"finite log10 conductivity", "spectra":"native integer count spectra", "angle":"native increasing 2theta angle grid in degrees"},
            "release_rule":"No evaluator values accompany the recipe model. It receives rows only through each trajectory's charged observation API.",
        },
    }
    receipt = HERE / "gpss_development_source_receipt.json"
    receipt.write_text(json.dumps(result, indent=2)+"\n", encoding="utf8")
    print(json.dumps(result["input"], indent=2))


if __name__ == "__main__":
    main()
