"""Prospective-style routing between exact archived AFLOW campaign continuations."""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist, pdist, squareform


PAIRS = ((159, 165, "repeat_avoidance"), (162, 164, "supervised_forest"))
VERSIONS = ("measured_pilot", "property_pilot", "nominal_pilot", "reassigned_pilot")
ARMS = ("recipe_ei", "measured", "nominal", "swapped", "ablation")
CONSTANTS = {"recipe_ei": "recipe_ei", "always_measured": "measured", "always_property": "ablation",
             "always_nominal": "nominal", "always_reassigned": "swapped"}
CONTROLS = (*VERSIONS[1:], *CONSTANTS)
COUNTS = {"start": 12, "early": [13, 20], "total": 40}
FEATURES = ("best_paid_reward", "paid_reward_sd", "mean_paid_pair_recipe_distance",
            "mean_paid_nearest_recipe_distance", "marker_distance_vs_recipe_distance_correlation",
            "marker_distance_vs_property_distance_correlation")
ENDPOINTS = ("early", "final")
SEED, DRAWS, ALPHA, RIDGE, MARGIN = 17320261218, 20000, 0.05, 4.0, 20.0


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value, indent=2):
    return (json.dumps(value, indent=indent, allow_nan=False) + "\n").encode()


def read_bytes(base, relative, expected):
    path = (base / relative).resolve()
    require(path.is_relative_to(base.resolve()), "artifact path escapes sealed input bundle")
    data = path.read_bytes()
    require(digest(data) == expected, f"changed sealed input {relative}")
    return data


def file_input(base, spec):
    return read_bytes(base, spec["path"], spec["sha256"])


def checked_paid(paid, rewards, n_rows):
    rewards = np.asarray(rewards, dtype=float)
    require(len(paid) == len(set(paid)) == 12 and
            all(type(i) is int and 0 <= i < n_rows for i in paid) and
            rewards.shape == (12,) and np.isfinite(rewards).all(), "invalid initial-only 12-assay record")
    return paid, rewards


def corr(left, right):
    if len(left) < 2:
        return 0.0
    left, right = left - left.mean(), right - right.mean()
    norm = np.linalg.norm(left) * np.linalg.norm(right)
    return float(np.clip((left @ right) / norm, -1, 1)) if norm > 1e-15 else 0.0


def residuals(distances, rewards):
    """Pilot leave-one-out residuals with fixed RBF covariance and fitted intercept."""
    positive = distances[distances > 0]
    scale = float(np.median(positive)) if len(positive) else 1.0
    gram = np.exp(-0.5 * np.square(distances / scale)) + 0.1 * np.eye(len(rewards))
    precision = np.linalg.solve(gram, np.eye(len(rewards)))
    constant = precision.sum(axis=1)
    centered_precision = precision - np.outer(constant, constant) / constant.sum()
    return (centered_precision @ rewards) / np.diag(centered_precision)


def features(paid, rewards, sampled, nominal, measured):
    """Construct each selector's features from the twelve supplied observations."""
    idx = np.asarray(paid)
    require(len(sampled) == len(nominal) == len(measured) == len(rewards) == len(idx) == 12,
            "selector must receive only the twelve counted pilot rows")
    pair_distance = pdist(sampled)
    distances = squareform(pair_distance)
    neighbors = distances.copy()
    np.fill_diagonal(neighbors, np.inf)
    common = [rewards.max(), rewards.std(), pair_distance.mean(), neighbors.min(axis=1).mean()]
    mask = np.isfinite(measured)
    present = np.flatnonzero(mask)
    marker = measured
    rotated = marker.copy()
    ordered = present[np.argsort(idx[present])]
    rotated[ordered] = np.roll(marker[ordered], len(present) // 2)
    local_recipe = pdist(sampled[mask])
    local_reward = pdist(rewards[mask, None])
    markers = (marker, residuals(distances, rewards), nominal, rotated)
    result = {}
    for mode, values in zip(VERSIONS, markers, strict=True):
        delta = pdist(values[mask, None])
        result[mode] = [*map(float, common), corr(delta, local_recipe), corr(delta, local_reward)]
    return result


def paid_features(pilots, x, nominal, measured):
    """Restrict archived readouts and recipe descriptors before feature construction."""
    return [features(paid, y, x[paid], nominal[paid], measured[paid]) for paid, y in pilots]


def fit(train, outcome):
    mean, scale = train.mean(axis=0), train.std(axis=0)
    scale[scale <= 1e-12] = 1.0
    x = (train - mean) / scale
    intercept = float(outcome.mean())
    effect = np.linalg.solve(x.T @ x + RIDGE * np.eye(x.shape[1]), x.T @ (outcome - intercept))
    return {"intercept": intercept, "feature_center": mean.tolist(), "feature_scale": scale.tolist(),
            "coefficients": effect.tolist()}


def predict(model, fresh):
    standardized = (fresh - np.asarray(model["feature_center"])) / np.asarray(model["feature_scale"])
    return model["intercept"] + standardized @ np.asarray(model["coefficients"])


def validate_registration(rows, regs, inputs):
    for old, fresh, _ in PAIRS:
        train, held = regs[old], regs[fresh]
        for key in ("method", "ablation_method", "strategy_sha256", "parameters"):
            require(train[key] == held[key], f"frozen continuation changed across {old}/{fresh}: {key}")
        for spec, name, count in ((train, "aflow", 48), (held, "aflow_full_holdout", 24)):
            n = spec["experiment"]
            bank = spec["banks"][name]
            require(n in rows and spec["counts"] == COUNTS and set(spec["arms"]) == set(ARMS) and
                    bank["family"] == "aflow" and bank["rows"] == 1036 and bank["starts"] == count and
                    bank["nominal_sha256"] == inputs["nominal"]["sha256"] and
                    bank["structure_sha256"] == inputs["geometry"]["sha256"] and
                    bank["structure_key"] == "volume_log_ratio", "wrong exact AFLOW bank or paid information")
        require(train["banks"]["aflow"]["evaluation_sha256"] == held["banks"]["aflow_full_holdout"]["evaluation_sha256"] and
                held["banks"]["aflow_full_holdout"]["parent_sha256"] == inputs["fresh_parent"]["sha256"],
                "fresh continuation did not preserve full AFLOW evaluator and exact held-out panels")


def load_bank(base, row, source, name):
    campaign = json.loads(read_bytes(base, row["campaign"], row["campaign_sha256"]))
    require(campaign["experiment"] == source["experiment"] and campaign["mode"] == "campaign" and
            campaign["bindings"]["registration_sha256"] == row["registration_sha256"] and
            campaign["bindings"]["worker_sha256"] == source["runner_sha256"] and
            campaign["bindings"]["strategy_sha256"] == source["strategy_sha256"], "campaign receipt mismatch")
    bank = campaign["banks"][name]
    expected = source["banks"][name]
    require(bank["rows"] == expected["rows"] and len(bank["trials"]) == expected["starts"] and
            np.isfinite(bank["optimum"]), "wrong frozen campaign cohort")
    return bank


def pilot_prefixes(bank):
    return [checked_paid(row["paid"], row["arms"]["recipe_ei"]["assays"][:12], bank["rows"]) for row in bank["trials"]]


def continuation_values(bank, pilots):
    results = {arm: [] for arm in ARMS}
    seen = {}
    for trial, (paid, prefixes) in zip(bank["trials"], pilots, strict=True):
        require(trial["paid"] == paid and set(trial["arms"]) == set(ARMS), "ordered pilot did not match every continuation")
        for arm in ARMS:
            path = trial["arms"][arm]
            sites = path["sites"]
            y, loss = (np.asarray(path[k], dtype=float) for k in ("assays", "regret"))
            require(len(sites) == len(set(sites)) == 40 and sites[:12] == paid and
                    all(type(i) is int and 0 <= i < bank["rows"] for i in sites) and
                    y.shape == loss.shape == (40,) and np.isfinite(y).all() and np.isfinite(loss).all() and
                    np.array_equal(y[:12], prefixes) and np.all(loss >= 0) and
                    np.array_equal(loss, bank["optimum"] - np.maximum.accumulate(y)),
                    "archived paid reward or confirmed regret did not reproduce")
            for site, reward in zip(sites, y, strict=True):
                require(seen.setdefault(site, float(reward)) == reward, "inconsistent reward within frozen evaluator")
            results[arm].append([loss[12:20].mean(), loss[39]])
    return {arm: np.asarray(results[arm], dtype=float) for arm in ARMS}


def train_and_commit(original_features, held_features, target):
    models, decisions = {}, {}
    for mode in VERSIONS:
        training = np.asarray([row[mode] for row in original_features])
        held = np.asarray([row[mode] for row in held_features])
        model = models[mode] = fit(training, target)
        scores = predict(model, held)
        decisions[mode] = {"scores_mev_atom": scores.tolist(), "use_measured": (scores > 0).tolist()}
    return models, decisions


def same_pilots(first, second):
    return len(first) == len(second) and all(paid == other and np.array_equal(assays, likewise)
                                             for (paid, assays), (other, likewise) in zip(first, second, strict=True))


def check_partition(original, held):
    before = {frozenset(paid) for paid, _ in original}
    after = {frozenset(paid) for paid, _ in held}
    require(len(before) == len(original) and len(after) == len(held) and not before & after,
            "duplicate or overlapping unordered original and fresh pilot memberships")


def commit_phase(base, inputs, rows, regs):
    with np.load(io.BytesIO(file_input(base, inputs["nominal"])), allow_pickle=False) as pool:
        x, proxy, ids = pool["x"], pool["vec"], pool["source_ids"]
    with np.load(io.BytesIO(file_input(base, inputs["geometry"])), allow_pickle=False) as pool:
        volume = pool["volume_log_ratio"]
        require(np.array_equal(ids, pool["source_ids"]), "misaligned paired AFLOW readout IDs")
    require(x.ndim == 2 and x.shape[0] == len(proxy) == len(volume) == 1036 and
            np.isfinite(x).all() and np.isfinite(proxy).all() and not np.isinf(volume).any(), "invalid paid AFLOW predictors")
    parent = json.loads(file_input(base, inputs["fresh_parent"]))
    prefix = json.loads(file_input(base, inputs["fresh_pilots"]))
    require(parent["mode"] == "panels" and parent["nominal_rows"] == 1036 and
            len(parent["trials"]) == len(prefix["trials"]) == 24, "invalid sealed fresh pilot panel")
    held = []
    for expected, pilot in zip(parent["trials"], prefix["trials"], strict=True):
        require(set(pilot) == {"paid", "assays"} and expected["paid"] == pilot["paid"],
                "fresh pilot tape may contain only ordered IDs and 12 acquired rewards")
        held.append(checked_paid(pilot["paid"], pilot["assays"], len(x)))
    held_features = paid_features(held, x, proxy, volume)
    first_original, sealed = None, []
    for old, fresh, name in PAIRS:
        bank = load_bank(base, rows[old], regs[old], "aflow")
        original = pilot_prefixes(bank)
        check_partition(original, held)
        if first_original is None:
            first_original = original
        else:
            require(same_pilots(first_original, original), "original studies did not use the same sealed pilot tape")
        original_paths = continuation_values(bank, original)
        target = (original_paths["ablation"] - original_paths["measured"]).mean(axis=1)
        train = paid_features(original, x, proxy, volume)
        models, decisions = train_and_commit(train, held_features, target)
        sealed.append({"method_family": name, "training_experiment": old, "fresh_experiment": fresh,
                       "original_pilots": len(original), "fresh_pilots": len(held), "models": models,
                       "decisions": decisions})
    commitment = {"schema_version": 1, "models_and_labels": sealed, "ordered_fresh_pilots": [paid for paid, _ in held],
                  "features": list(FEATURES), "original_target": "Mean of early and final matched-property minus measured regret in original starts",
                  "switch_rule": "Fit original data only. Use the measured continuation when the predicted balanced gain is strictly positive.",
                  "ridge": RIDGE}
    return commitment, held


def evaluate(paths, decisions, indices, tail):
    measured, prop = paths["measured"], paths["ablation"]
    structure_gain = prop - measured
    choice = {version: np.asarray(decisions[version]["use_measured"], dtype=bool) for version in VERSIONS}
    losses = {label: paths[arm] for label, arm in CONSTANTS.items()}
    losses.update({label: np.where(use[:, None], measured, prop) for label, use in choice.items()})
    routing = {}
    for name, active in choice.items():
        helpful = structure_gain >= MARGIN
        routing[name] = {"chose_measured_starts": int(active.sum()),
                         "differs_from_measured_pilot_starts": int(np.count_nonzero(active != choice[VERSIONS[0]])),
                         "practically_helpful_always_measured_starts": dict(zip(ENDPOINTS, map(int, helpful.sum(axis=0)))),
                         "practically_helpful_starts_routed_to_property":
                             dict(zip(ENDPOINTS, map(int, (helpful & ~active[:, None]).sum(axis=0))))}
    contrasts = {}
    for control in CONTROLS:
        gains = losses[control] - losses[VERSIONS[0]]
        intervals = np.quantile(gains[indices].mean(axis=1), [tail, 1 - tail], axis=0).T
        contrasts[control] = {k: {"mean": float(gains[:, i].mean()), "interval": intervals[i].tolist()}
                              for i, k in enumerate(ENDPOINTS)}
    balance = structure_gain.mean(axis=1)
    oracle_choice = balance > 0
    balanced = np.where(oracle_choice[:, None], structure_gain, 0)
    per_endpoint = np.maximum(structure_gain, 0)
    return {"regret_mev_atom": {name: dict(zip(ENDPOINTS, map(float, value.mean(axis=0))))
                               for name, value in losses.items()}, "measured_pilot_gain_vs": contrasts,
            "routing_diagnostics": routing,
            "hindsight_gain_vs_matched_property": {
                "same_choice_balanced_oracle": dict(zip(ENDPOINTS, map(float, balanced.mean(axis=0)))),
                "balanced_oracle_selected_structure": int(oracle_choice.sum()),
                "separate_endpoint_upper_bounds": dict(zip(ENDPOINTS, map(float, per_endpoint.mean(axis=0))))},
            "paired_endpoints_mev_atom": {name: value.tolist() for name, value in losses.items()}}


def run(manifest, commitment_path):
    raw = manifest.read_bytes()
    inputs = json.loads(raw)
    rows = {row["experiment"]: row for row in inputs["runs"]}
    require(inputs["schema_version"] == 1 and len(inputs["runs"]) == len(rows) == 4 and set(rows) == {159, 162, 164, 165},
            "unexpected enrolled pilot transfer cases")
    base = manifest.parent
    regs = {n: json.loads(read_bytes(base, row["registration"], row["registration_sha256"])) for n, row in rows.items()}
    validate_registration(rows, regs, inputs)
    evaluator_hashes = {spec["banks"]["aflow" if number in (159, 162) else "aflow_full_holdout"]["evaluation_sha256"]
                        for number, spec in regs.items()}
    require(len(evaluator_hashes) == 1, "the two policy families must share the exact AFLOW evaluator")
    commitment, held = commit_phase(base, inputs, rows, regs)
    commitment["input_manifest_sha256"] = digest(raw)
    data = encode(commitment)
    if commitment_path.exists():
        require(commitment_path.read_bytes() == data, "existing commitment differs from the original sealed pilot model")
    else:
        with commitment_path.open("xb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        require(commitment_path.read_bytes() == data, "pilot commitment failed its pre-evaluation readback")

    index = np.random.default_rng(SEED).integers(len(held), size=(DRAWS, len(held)))
    family_size = len(PAIRS) * len(CONTROLS) * len(ENDPOINTS)
    tail = ALPHA / (2 * family_size)
    results = {}
    for record in commitment["models_and_labels"]:
        fresh = record["fresh_experiment"]
        bank = load_bank(base, rows[fresh], regs[fresh], "aflow_full_holdout")
        paths = continuation_values(bank, held)
        results[record["method_family"]] = evaluate(paths, record["decisions"], index, tail)
    return {"schema_version": 1, "input_manifest_sha256": digest(raw), "commitment_sha256": digest(data),
            "commitment_file": commitment_path.name, "source_family": "aflow", "fresh_unique_memberships": len(held),
            "independent_source_families": 1, "counts": COUNTS, "families": results,
            "inference": {"bootstrap_draws": DRAWS, "seed": SEED, "alpha": ALPHA, "family_size": family_size,
                          "two_sided_quantile_tail": tail, "practical_gain_margin_mev_atom": MARGIN,
                          "sampling_unit": "Matched fresh starts, shared between both frozen policy pairs, one source family.",
                          "scope": "Retrospective held-out-start replay using existing outcomes. Reported aggregates were public before analysis design. No claims about independent source transfer or prospectively generated outcomes.",
                          "property_pilot": "Property-only input at routing. Once selected, it can still assign the measured continuation. Always-property uses no structure downstream.",
                          "reassigned_pilot": "Sort the readable paid rows by nominal ID, roll markers by half that roster, preserve missingness, apply to original and fresh pilots only.",
                          "gate": "No campaign or start is excluded. The committed selector only chooses between two completed continuations.",
                          "oracle": "The balanced oracle uses fresh outcomes and chooses one common continuation per start. Endpoint-specific bounds are optimistic and can use different choices."}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    commitment = args.output.with_name(f"{args.output.stem}_pilot_commitment.json")
    args.output.write_bytes(encode(run(args.manifest, commitment)))
    print(f"Evaluated both frozen AFLOW policy families after sealing {commitment.name}.")


if __name__ == "__main__":
    main()
