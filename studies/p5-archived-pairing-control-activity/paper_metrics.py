"""Calculate four distinct publication diagnostics from exact published benchmark outcomes."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

import benchmark_attribution as source


PINNED = {167: "9a1936d58fd4508c26d1ac28e998cea826d380c08654b901de2425f9a27bec74",
          168: "5317c40a46999f3217c0a73a843946751d635874e37cf51064631ed97a904f0a"}
ENDPOINTS = ("early", "final")
CONTROLS = ("recipe_ei", "ablation", "nominal", "swapped")
BLOCKS = {"13–20": (12, 20), "21–28": (20, 28), "29–36": (28, 36), "37–40": (36, 40)}
NUMBERS = {"timing": 174, "headroom": 175, "lineage": 176, "pairing": 177}


def checked_document(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"changed published reference {path.name}")
    return json.loads(data)


def comparisons(audit):
    return {f"{run['experiment']}:{name}": (run, case) for run in audit["runs"]
            if run["structure_free_matched_ablation"] for name, case in run["banks"].items()}


def time_diagnostic(manifest, archive, cases):
    by_exp = {row["experiment"]: row for row in archive["runs"]}
    results = {}
    by_curve = {n: source.sealed_json(manifest.parent, r["campaign"], r["campaign_sha256"])
                for n, r in by_exp.items() if any(tag.startswith(f"{n}:") for tag in cases)}
    for tag, (run, case) in cases.items():
        n, name = tag.split(":", 1)
        raw = by_curve[int(n)]["banks"][name]["trials"]
        if [t["paid"] for t in raw] != [t["paid"] for t in case["paired_starts"]]:
            raise ValueError(f"archived starting histories changed for {tag}")
        measured = np.array([trial["arms"]["measured"]["regret"] for trial in raw])
        variants = {}
        for arm in CONTROLS:
            control = np.array([trial["arms"][arm]["regret"] for trial in raw])
            benefit = control - measured
            if benefit.shape != (case["starts"], 40):
                raise ValueError("wrong horizon for saved paths")
            if arm == "ablation" and not np.isclose(benefit[:, 12:20].mean(),
                       case["contrasts"]["measured_vs_property"]["early"]["mean"], atol=1e-9, rtol=0):
                raise ValueError("timing window differs from published endpoint")
            variants[arm] = {"block_mean_gains": {block: float(benefit[:, sl[0]:sl[1]].mean())
                                                   for block, sl in BLOCKS.items()},
                             "assay_40": float(benefit[:, 39].mean()),
                             "positive_early_and_terminal_starts": int(np.sum((benefit[:, 12:20].mean(1) > 0)
                                                                             & (benefit[:, 39] > 0))),
                             "nonzero_early_terminal_sign_changes": int(np.sum(benefit[:, 12:20].mean(1)
                                                                              * benefit[:, 39] < 0))}
        results[tag] = {"source_family": case["source_family"], "starts": case["starts"], "controls": variants}
    return results


def headroom_diagnostic(cases, ceilings):
    results = {}
    for tag, (_, case) in cases.items():
        table = {}
        for time, name in zip(ENDPOINTS, ("early_13_20", "assay_40"), strict=True):
            floor = {arm: case["regret"][arm][time]["mean"] for arm in CONTROLS}
            candidate = ceilings[tag]["scopes"]["controlled_common"]["bounds"][name]
            joint = min(floor.values())
            if candidate["lp_upper_bound"] > joint + 1e-7:
                raise ValueError("actual continuation ceiling exceeds zero-regret ideal")
            if joint < 20:
                diagnosis = "no_headroom_even_with_zero_regret"
            elif candidate["lp_upper_bound"] < 20:
                diagnosis = "headroom_exists_but_recorded_continuations_insufficient"
            elif candidate["binary_feasible_lower_bound"] >= 20:
                diagnosis = "hindsight_continuation_meets_point_threshold"
            else:
                diagnosis = "bounds_bracket_practical_threshold"
            table[time] = {"perfect_zero_regret_gain_caps_by_control": floor, "joint_ideal_cap": joint,
                           "recorded_lp_upper_bound": candidate["lp_upper_bound"], "diagnosis": diagnosis}
        results[tag] = {"source_family": case["source_family"], "endpoints": table}
    return results


def lineage_diagnostic(cases):
    groups = defaultdict(list)
    for tag, (run, case) in cases.items():
        groups[case["source_family"]].append((tag, case))
    def summarize(cells):
        return {window: {"ordinary_ei": float(np.mean([c["contrasts"]["measured_vs_ei"][window]["mean"] for _, c in cells])),
                         "matched_property": float(np.mean([c["contrasts"]["measured_vs_property"][window]["mean"] for _, c in cells])),
                         "practical_plain_ei_gains": sum(c["contrasts"]["measured_vs_ei"][window]["status"] == "practical_gain"
                                                         for _, c in cells)} for window in ENDPOINTS}
    tables = {family: summarize(cells) for family, cells in groups.items()}
    lineage_equal = {window: {name: float(np.mean([group[window][name] for group in tables.values()]))
                              for name in ("ordinary_ei", "matched_property")} for window in ENDPOINTS}
    return {"count_by_family": {f: len(v) for f, v in groups.items()}, "each_family": tables,
            "case_weighted_descriptive": summarize([(tag, c) for tag, (_, c) in cases.items()]),
            "lineage_weighted_descriptive": lineage_equal,
            "leave_one_lineage_out_descriptive": {excluded: summarize([row for family, rows in groups.items()
                                                                      if family != excluded for row in rows])
                                                   for excluded in sorted(groups)}}


def pairing_diagnostic(cases):
    groups = defaultdict(list)
    rows = {}
    for tag, (run, case) in cases.items():
        activity = case["activity"]
        status = "adequate" if activity["passes_original_activity_rule"] else "limited"
        groups[status].append(case)
        rows[tag] = {"source_family": case["source_family"], "original_activity_status": status,
                     "qualifying_steps_early": activity["windows"]["early"]["active_swap_decisions"],
                     "all_steps_early": activity["windows"]["early"]["decisions"],
                     "qualifying_steps_later": activity["windows"]["later"]["active_swap_decisions"],
                     "all_steps_later": activity["windows"]["later"]["decisions"],
                     "adequate_starts": activity["active_starts"], "starts": case["starts"]}
    summary = {label: {"cases": len(cells), "by_endpoint": {w: {
        "matched_outcomes": dict(Counter(c["contrasts"]["measured_vs_property"][w]["status"] for c in cells)),
        "swap_outcomes": dict(Counter(c["contrasts"]["measured_vs_swapped"][w]["status"] for c in cells)),
        "matched_upper_limit_below_margin": sum(c["contrasts"]["measured_vs_property"][w]
                                                ["rules_out_gain_at_margin"] for c in cells),
        "headroom_and_matched_upper_below_margin": sum(c["endpoints"][w]["matched_property_headroom_at_least_practical_margin"]
                                                       and c["contrasts"]["measured_vs_property"][w]["rules_out_gain_at_margin"]
                                                       for c in cells),
    } for w in ENDPOINTS}} for label, cells in groups.items()}
    return {"threshold_groups": summary, "cases": rows}


def run(mode, manifest):
    audit = checked_document(Path("published_e167.json"), PINNED[167])
    ceilings = checked_document(Path("published_e168.json"), PINNED[168])
    if audit["input_manifest_sha256"] != ceilings["input_manifest_sha256"] or sha256(manifest.read_bytes()).hexdigest() != audit["input_manifest_sha256"]:
        raise ValueError("reference studies use another benchmark archive")
    cases = comparisons(audit)
    if len(cases) != 42 or set(cases) != set(ceilings["archives"]):
        raise ValueError("changed primary eligible scope")
    if mode == "timing":
        results = time_diagnostic(manifest, json.loads(manifest.read_bytes()), cases)
    elif mode == "headroom":
        results = headroom_diagnostic(cases, ceilings["archives"])
    elif mode == "lineage":
        results = lineage_diagnostic(cases)
    else:
        results = pairing_diagnostic(cases)
    return {"experiment": NUMBERS[mode], "mode": mode, "primary_cases": len(cases),
            "reference_sha256": PINNED, "input_manifest_sha256": audit["input_manifest_sha256"], "results": results}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=NUMBERS)
    p.add_argument("manifest", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(run(args.mode, args.manifest), out, indent=2, allow_nan=False)
        out.write("\n")
