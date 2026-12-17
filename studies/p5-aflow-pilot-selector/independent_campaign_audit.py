"""Independent E146 reconstruction of public starting panels and full AFLOW replays."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist, pdist

from frozen_independent_audit import laplace, max_policy, recipe_fit
from independent_cutoff_audit import independent_scores, matern


EXPERIMENT = 146
INITIAL = 12
TOTAL = 40
FIXED = ("recipe_ei", "measured_phase")
SELECTORS = ("weighted_coverage", "readable_fraction")
ARM_NAMES = (*FIXED, *SELECTORS)
ENDS = ("early", "final")
CONTRASTS = (("weighted_coverage", "recipe_ei"), ("weighted_coverage", "measured_phase"),
             ("weighted_coverage", "readable_fraction"), ("readable_fraction", "recipe_ei"),
             ("readable_fraction", "measured_phase"))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def value_sha(data):
    serialized = json.dumps(data, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(serialized).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def reconstruct_panels(distances, seed, count):
    """Recompute original-order maximin choices directly from public distances."""
    all_rows = set(range(len(distances)))
    seen, panels = set(), []
    permutation = np.random.default_rng(seed).permutation(len(distances))
    for raw_anchor in permutation:
        chosen = [int(raw_anchor)]
        unselected = all_rows - set(chosen)
        while len(chosen) < INITIAL:
            candidate = min(unselected, key=lambda row: (-round(float(np.min(distances[row, chosen])), 12), row))
            chosen.append(candidate)
            unselected.remove(candidate)
        membership = frozenset(chosen)
        if membership not in seen:
            seen.add(membership)
            panels.append(chosen)
        if len(panels) == count:
            return panels
    raise ValueError("could not reconstruct the full matched panel")


def verified_panels(base, settings, features, source_ids):
    original = base / "round1"
    if base.name == "round2" and not original.exists():
        original = base.parent
    if not original.exists():
        return reconstruct_panels(cdist(features, features), settings["seed"], settings["starts"])
    with np.load(original / "nominal.npz", allow_pickle=False) as bank:
        old_features = bank["x"]
        old_source_ids = bank["source_ids"].tolist()
    with np.load(base / "nominal.npz", allow_pickle=False) as bank:
        need(np.array_equal(bank["source_ids"], source_ids), "retained input source IDs differ")
    retained_ids = set(map(tuple, source_ids))
    removed = [i for i, ids in enumerate(old_source_ids) if tuple(ids) not in retained_ids]
    need(len(removed) == 1 and set(old_source_ids[removed[0]]) ==
         {"aflow:613999710e347a30", "aflow:ec83f3dfc59cbc2f"}, "unapproved AFLOW source exclusion")
    retained = [i for i, ids in enumerate(old_source_ids) if i not in removed]
    need(np.array_equal(features, old_features[retained]) and source_ids.tolist() ==
         [old_source_ids[i] for i in retained], "retained public features or ordering changed after access")
    original_panels = reconstruct_panels(cdist(old_features, old_features), settings["seed"], settings["starts"])
    old = read_json(original / "panels.json")
    need(original_panels == old["panels"] and value_sha(original_panels) == old["panels_sha256"],
         "original public panel does not reproduce before remapping")
    index = {old_row: new_row for new_row, old_row in enumerate(retained)}
    need(all(not set(panel).intersection(removed) for panel in original_panels),
         "a paid initial composition would change under the technical amendment")
    remapped = [[index[i] for i in panel] for panel in original_panels]
    approved = read_json(base / "panels.json")
    need(approved["panels"] == remapped and approved["panels_sha256"] == value_sha(remapped)
         and settings["panels_file_sha256"] == sha(base / "panels.json"),
         "amended panel differs from exact ordered original compositions")
    return remapped


def candidate(distances, median, paid, assays, labels, blend_count):
    """Recompute the frozen acquisition with independent dense posterior equations."""
    order = np.argsort(paid)
    indices = paid[order]
    query = np.setdiff1d(np.arange(len(distances)), indices)
    values = assays[order]
    values = (values - values.mean()) / max(values.std(), 1e-9)
    inside = distances[np.ix_(indices, indices)]
    cross = distances[np.ix_(indices, query)]
    kernels = [(matern(inside, median * scale), matern(cross, median * scale)) for scale in (.5, 1.5)]
    _, scores, weights = recipe_fit(kernels, values)
    if labels is not None:
        ordered_labels = labels[order]
        known = ordered_labels >= 0
        observed_count = int(known.sum())
        if observed_count:
            phase_scores = []
            for kernel, kernel_cross in kernels:
                scoped = kernel[np.ix_(known, known)]
                test = kernel_cross[known]
                fits = [laplace(scoped, test, values[known], ordered_labels[known] == phase) for phase in (0, 1)]
                phase_scores.append(max_policy(*fits, values.max())[1])
            influence = observed_count / (observed_count + blend_count)
            scores = (1 - influence) * scores + influence * (weights @ phase_scores)
    return int(query[np.lexsort((query, -np.round(scores, 12)))[0]])


def verify_trial(trial, expected_start, features, distances, median, reward, phase, settings):
    need(trial["paid"] == expected_start, "ordered pilot differs from public maximin panel")
    start = np.asarray(expected_start)
    paid_y, readable = reward[start], phase[start] >= 0
    need(trial["pilot"] == {"assays": paid_y.tolist(), "readable": readable.tolist()},
         "pilot contains an unpaid or mismatched reward or readout flag")
    scores = independent_scores(features, start, paid_y, readable)
    for name in SELECTORS:
        need(np.isclose(scores[name], trial["scores"][name], atol=2e-12, rtol=0.0),
             f"{name} pilot score differs from independent posterior")
        chosen = FIXED[int(scores[name] >= settings["thresholds"][name])]
        need(trial["selected"][name] == chosen, f"{name} cutoff selected an incorrect continuation")
    need(set(trial["arms"]) == set(FIXED), "campaign contains duplicate or unexpected continuations")
    regrets = {}
    for arm in FIXED:
        run = trial["arms"][arm]
        path = run["sites"]
        need(path[:INITIAL] == expected_start and len(path) == TOTAL and len(set(path)) == TOTAL
             and all(type(index) is int and 0 <= index < len(reward) for index in path),
             f"invalid {arm} assay sequence")
        ids = np.asarray(path)
        measured = reward[ids]
        curve = reward.max() - np.maximum.accumulate(measured)
        need(np.array_equal(run["assays"], measured) and np.array_equal(run["regret"], curve),
             f"{arm} paid results differ from the archive evaluator")
        for count in range(INITIAL, TOTAL):
            labels = phase[ids[:count]] if arm == "measured_phase" else None
            expected = candidate(distances, median, ids[:count], measured[:count], labels,
                                 settings["phase"]["blend_count"])
            need(expected == path[count], f"{arm} disagrees at assay {count + 1} on pilot {expected_start}")
        regrets[arm] = curve
    for key in SELECTORS:
        regrets[key] = regrets[trial["selected"][key]]
    return regrets


def verify_binding(base, raw, settings, panels):
    exact = {
        "experiment": EXPERIMENT,
        "registration_sha256": sha(base / "registration.json"),
        "worker_sha256": sha(base / "worker.py"),
        "plan_review_sha256": sha(base / "PLAN_REVIEW.md"),
        "input_receipt_sha256": sha(base / "input_receipt.json"),
        "nominal_inputs_sha256": sha(base / "nominal.npz"),
        "geometry_stage_review_sha256": sha(base / "GEOMETRY_STAGE_REVIEW.md"),
        "frozen_worker_sha256": sha(base / "frozen_worker.py"),
        "pilot_selector_sha256": sha(base / "pilot_selector.py"),
        "cutoff_receipt_sha256": sha(base / "cutoff_receipt.json"),
        "evaluation_sha256": sha(base / "evaluation.npz"),
        "launch_receipt_sha256": sha(base / "launch_receipt.json"),
        "n_rows": settings["nominal_recipe_count"],
    }
    if settings["nominal_recipe_count"] == 1036:
        exact["panels_file_sha256"] = sha(base / "panels.json")
    need(raw["bindings"] == exact, "raw AFLOW outcomes do not bind to the exact independently reviewed launch")
    need(settings["panels_sha256"] == raw["panels_sha256"] == value_sha(panels),
         "public panel digest differs from the registration")
    decisions = [{key: trial[key] for key in ("paid", "pilot", "scores", "selected")} for trial in raw["trials"]]
    need(raw["decision_sha256"] == value_sha(decisions), "serialized pilot decision does not reproduce its digest")


def summarize(regrets, trials, inference):
    endpoints = {arm: np.column_stack((curve[:, 12:20].mean(axis=1), curve[:, -1])) for arm, curve in regrets.items()}
    adoption = {key: sum(trial["selected"][key] == "measured_phase" for trial in trials) for key in SELECTORS}
    n = len(trials)
    rng = np.random.default_rng(inference["bootstrap_seed"])
    indexes = rng.integers(n, size=(inference["bootstrap_draws"], n))
    tail = inference["familywise_alpha"] / (2 * len(CONTRASTS) * len(ENDS))
    comparisons = {}
    for arm, baseline in CONTRASTS:
        delta = endpoints[baseline] - endpoints[arm]
        adjusted = np.quantile(delta[indexes].mean(axis=1), [tail, 1 - tail], axis=0)
        comparisons[f"{arm}_vs_{baseline}"] = {
            period: {"mean_gain": float(delta[:, column].mean()), "adjusted_interval": adjusted[:, column].tolist(),
                     "wins": int(sum(delta[:, column] > 0)), "ties": int(sum(delta[:, column] == 0)),
                     "losses": int(sum(delta[:, column] < 0))}
            for column, period in enumerate(ENDS)
        }
    weighted_vs_fixed = [comparisons[f"weighted_coverage_vs_{policy}"] for policy in FIXED]
    practical = all(effect["final"]["mean_gain"] >= inference["practical_gain_mev_atom"]
                    and effect["final"]["adjusted_interval"][0] > 0 for effect in weighted_vs_fixed)
    companion = min(effect["early"]["adjusted_interval"][0] for effect in weighted_vs_fixed)
    no_harm = companion >= -inference["early_harm_margin_mev_atom"]
    oracle = np.minimum(*(endpoints[arm] for arm in FIXED))
    fixed_rate_controls = {}
    for selector, count in adoption.items():
        weight = count / n
        expected = endpoints[FIXED[0]].mean(axis=0) * (1 - weight) + endpoints[FIXED[1]].mean(axis=0) * weight
        gains = expected - endpoints[selector].mean(axis=0)
        fixed_rate_controls[selector] = {period: {"mean_regret": float(expected[col]),
                                                 "selector_gain": float(gains[col])}
                                         for col, period in enumerate(ENDS)}
    return {
        "starts": n,
        "pilot_adoptions": adoption,
        "regret": {
            arm: {"early": float(values[:, 0].mean()), "final": float(values[:, 1].mean()),
                  "exact_optima_at_40": int(sum(values[:, 1] == 0)),
                  "regret_over_100_at_40": int(sum(values[:, 1] > 100)),
                  "worst_regret_at_40": float(max(values[:, 1]))}
            for arm, values in endpoints.items()},
        "paired_comparisons": comparisons,
        "matched_random": fixed_rate_controls,
        "oracle": {period: {arm: float((endpoints[arm][:, col] - oracle[:, col]).mean()) for arm in FIXED}
                   for col, period in enumerate(ENDS)},
        "terminal_practical_gain_vs_both": practical,
        "companion_harm_safeguard": no_harm,
        "registered_selector_success": practical and no_harm,
    }


def compare_summary(independent, main, path="assessment"):
    if isinstance(independent, dict):
        for key, value in independent.items():
            compare_summary(value, main[key], f"{path}/{key}")
    elif isinstance(independent, list):
        need(np.allclose(independent, main, rtol=0, atol=1e-10), f"independent interval differs at {path}")
    elif isinstance(independent, float):
        need(np.isclose(independent, main, rtol=0, atol=1e-10), f"independent mean differs at {path}")
    else:
        need(independent == main, f"independent result differs at {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage_dir", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    base = args.stage_dir
    settings = read_json(base / "registration.json")
    raw = read_json(base / "campaign.json")
    need((settings["experiment"], raw["experiment"], raw["mode"]) == (EXPERIMENT, EXPERIMENT, "campaign"),
         "experiment or run mode differs from AFLOW campaign")
    with np.load(base / "nominal.npz", allow_pickle=False) as archive:
        need(set(archive.files) == {"x", "composition", "vec", "source_ids"}, "nominal descriptors are not isolated")
        features = archive["x"]
        source_ids = archive["source_ids"]
    with np.load(base / "evaluation.npz", allow_pickle=False) as archive:
        need(set(archive.files) == {"y", "phase"}, "evaluation tape contains additional private archive outcomes")
        reward, phase = archive["y"], archive["phase"]
    need(len(features) == len(reward) == len(phase) == settings["nominal_recipe_count"] == raw["nominal_rows"]
         and reward.shape == phase.shape == (len(features),)
         and np.isfinite(reward).all() and np.isin(phase, [-1, 0, 1]).all()
         and raw["optimum"] == reward.max() and len(raw["trials"]) == settings["starts"],
         "invalid full archive or recorded campaign count")
    distances = cdist(features, features)
    median = np.median(pdist(features))
    panels = verified_panels(base, settings, features, source_ids)
    verify_binding(base, raw, settings, panels)
    verified = [verify_trial(trial, panel, features, distances, median, reward, phase, settings)
                for trial, panel in zip(raw["trials"], panels, strict=True)]
    curves = {arm: np.array([row[arm] for row in verified]) for arm in ARM_NAMES}
    summary = summarize(curves, raw["trials"], settings["inference"])
    weighted_cutoff = settings["thresholds"]["weighted_coverage"]
    hypothetical = [independent_scores(features, panel, reward[panel], np.ones(INITIAL, dtype=bool))
                    ["weighted_coverage"] >= weighted_cutoff for panel in panels]
    measured = [trial["selected"]["weighted_coverage"] == "measured_phase" for trial in raw["trials"]]
    summary["all_readable_hypothetical_adoptions"] = sum(hypothetical)
    summary["changes_vs_all_readable_hypothetical"] = sum(a != b for a, b in zip(hypothetical, measured, strict=True))
    summary["unreadable_recipes_evaluator_only"] = int(np.count_nonzero(phase < 0))
    compare_summary(summary, read_json(base / "assessment.json"))
    report = {"experiment": EXPERIMENT, "campaign_sha256": sha(base / "campaign.json"),
              "independent_policy_choices_verified": len(verified) * len(FIXED) * (TOTAL - INITIAL),
              "independent_selector_choices_verified": len(verified) * len(SELECTORS),
              **summary}
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
