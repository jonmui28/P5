"""Independent Synthetic D source, remap, and campaign verification."""

import argparse
import hashlib
from itertools import combinations, product
import json
import math
from pathlib import Path

import numpy as np


SOURCE_SHA256 = "dc8227bd7d4ab725854f8ae4620de30085bb939e9362f8b16a126be25c033f24"
SOURCE_MANIFEST_SHA256 = "37adf8bc2e5dfae887011672ccee184cb04ef947ef2a505cc46a18e71d814922"
START_SEED = 17920261218
AXIS_STEP = np.array([2, -2, 0])
MAP_SIZE = 80
CONDITIONS = ("identity", "swap")
ARMS = ("recipe", "uncertain", "xrd", "shuffle", "direct", "oracle")
ENDPOINTS = ("early", "terminal")


def file_digest(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def max_disjoint_unit_pairs(grid):
    """Each fixed third fraction and first-axis parity gives disjoint paths."""
    sites = {tuple(row) for row in grid}
    component_sizes = []
    for row in grid:
        if tuple(row - AXIS_STEP) in sites:
            continue
        size = 1
        while tuple(row + size * AXIS_STEP) in sites:
            size += 1
        component_sizes.append(size)
    require(sum(component_sizes) == len(grid), "unit-step graph lost at least one vertex")
    return sum(size // 2 for size in component_sizes)


def expected_starts(x, world):
    distance = [[round(math.dist(left, right), 12) for right in x] for left in x]
    first_sites = np.random.Generator(np.random.PCG64(np.random.SeedSequence([START_SEED, world])))
    ordered_starts, memberships = [], set()
    for initial in first_sites.permutation(len(x)):
        order = [int(initial)]
        available = set(range(len(x))) - set(order)
        while len(order) < 12:
            candidate = max(available, key=lambda query: (min(distance[paid][query] for paid in order), -query))
            available.remove(candidate)
            order.append(candidate)
        member_set = tuple(sorted(order))
        if member_set not in memberships:
            ordered_starts.append(order)
            memberships.add(member_set)
        if len(ordered_starts) == 4:
            break
    return ordered_starts


def verify_calibration(coordinates, spectra, trial_ids, calibration_ids, prepared):
    def design(rows):
        return np.column_stack((np.ones(len(rows)), coordinates[rows] @ np.array([.5, -.5, 0]), coordinates[rows, 2]))

    ref_design, test_design = design(calibration_ids), design(trial_ids)
    per_field = {key: 0.0 for key in ("achieved_features", "nominal_features", "feature_gradient_e",
                                    "feature_residual_covariance")}
    for world, world_spectra in enumerate(spectra):
        raw_reference = world_spectra[calibration_ids]
        center = np.average(raw_reference, axis=0)
        reference = raw_reference - center
        # Recover PCA axes through the dual eigensystem, independent of the staging SVD.
        values, vectors = np.linalg.eigh(reference @ reference.T)
        axes = reference.T @ vectors[:, -1:-3:-1] / np.sqrt(values[-1:-3:-1])
        for j in range(2):
            if axes[np.argmax(abs(axes[:, j])), j] < 0:
                axes[:, j] *= -1
        ref_scores = reference @ axes
        beta = np.linalg.solve(ref_design.T @ ref_design, ref_design.T @ ref_scores)
        residual = ref_scores - ref_design @ beta
        raw_covariance = residual.T @ residual / (len(calibration_ids) - 3)
        covariance = .75 * raw_covariance + .25 * np.eye(2) * max(np.trace(raw_covariance) / 2, 1e-12)
        independent = {"achieved_features": (world_spectra[trial_ids] - center) @ axes,
                       "nominal_features": test_design @ beta,
                       "feature_gradient_e": beta[1],
                       "feature_residual_covariance": covariance}
        for name, expected in independent.items():
            actual = prepared[name][world]
            require(np.allclose(actual, expected, rtol=1e-9, atol=1e-11), f"calibration mismatch in world {world}: {name}")
            per_field[name] = max(per_field[name], float(np.max(np.abs(actual - expected))))
        require(float(np.linalg.eigvalsh(covariance)[0]) > 0, f"nonpositive calibration covariance in world {world}")
    return per_field


def check_prepared(source_path, prepared_path):
    require(file_digest(source_path) == SOURCE_SHA256, "wrong or modified upstream Synthetic D source")
    source_manifest = source_path.with_name("validation-manifest.json")
    require(file_digest(source_manifest) == SOURCE_MANIFEST_SHA256, "wrong upstream world manifest")
    source_worlds = json.loads(source_manifest.read_text(encoding="utf-8"))["libraries"]
    with np.load(source_path, allow_pickle=False) as source, np.load(prepared_path, allow_pickle=False) as prepared:
        coordinates = source["x2"]
        grid = np.rint(coordinates * 40).astype(int)
        require(coordinates.shape == (177, 3) and np.allclose(grid / 40, coordinates, rtol=0, atol=1e-12),
                "unexpected upstream command geometry")
        require(np.all(grid >= 0) and np.all(grid.sum(axis=1) == 40) and len(np.unique(grid, axis=0)) == 177,
                "source geometry violates the fixed simplex or omits a distinct recipe")
        require(max_disjoint_unit_pairs(grid) == 40, "archive no longer supports exactly forty disjoint swaps")

        trial_ids = prepared["command_source_ids"]
        calibration_ids = prepared["calibration_source_ids"]
        require(trial_ids.shape == (MAP_SIZE,) and calibration_ids.shape == (97,), "wrong trial or calibration size")
        require(np.issubdtype(trial_ids.dtype, np.integer) and np.issubdtype(calibration_ids.dtype, np.integer),
                "source IDs must be integer source row ordinals")
        require(np.array_equal(np.sort(np.concatenate((trial_ids, calibration_ids))), np.arange(177)),
                "trial/calibration IDs must partition the 177 source specimens")
        require(np.array_equal(prepared["command_x"], coordinates[trial_ids]), "nominal recipes changed in staging")

        mapping = prepared["achieved_for_command"]
        require(mapping.shape == (2, MAP_SIZE) and np.issubdtype(mapping.dtype, np.integer), "wrong mapping schema")
        identity, swap = mapping
        canonical = np.arange(MAP_SIZE)
        require(np.array_equal(identity, canonical), "identity condition changed an ID")
        require(np.array_equal(np.sort(swap), canonical), "swap condition changed the reachable specimen set")
        require(np.array_equal(swap[swap], canonical) and np.all(swap != canonical), "mapping is not forty disjoint swaps")
        trial_grid = grid[trial_ids]
        steps = trial_grid[swap] - trial_grid
        require(np.all(np.all(steps == AXIS_STEP, axis=1) | np.all(steps == -AXIS_STEP, axis=1)),
                "some mappings do not preserve the third fraction and move exactly 5 at.% on axes 0 and 1")

        require(np.array_equal(prepared["achieved_y"], source["y"][:, trial_ids]), "an archived target value changed")
        require(np.array_equal(prepared["achieved_spectra"], source["xrd"][:, trial_ids]), "an archived spectrum changed")
        require(np.array_equal(np.sort(prepared["achieved_y"][:, swap], axis=1),
                               np.sort(prepared["achieved_y"], axis=1)), "reachable property order statistics changed")

        worlds = prepared["world_ids"]
        starts = prepared["starts"]
        require(worlds.shape == (8,) and len(set(worlds.tolist())) == 8, "world IDs are not unique")
        require(worlds.tolist() == [world["id"] for world in source_worlds], "world labels are unmatched or reordered")
        for seed_kind in ("phase_seed", "property_seed", "start_seed"):
            require(len({world[seed_kind] for world in source_worlds}) == 8, f"upstream worlds repeat {seed_kind}")
        require(starts.shape == (8, 4, 12) and np.issubdtype(starts.dtype, np.integer), "wrong starting-panel schema")
        require(np.all((starts >= 0) & (starts < MAP_SIZE)), "a start contains a calibration or out-of-range ID")
        for world, world_starts in enumerate(starts):
            canonical_starts = np.sort(world_starts, axis=1)
            require(np.all(np.diff(canonical_starts, axis=1) > 0), "repeated command within a twelve-assay start")
            require(len(np.unique(canonical_starts, axis=0)) == 4, "repeated starting membership within a world")
            require(np.array_equal(world_starts, expected_starts(coordinates[trial_ids], world)),
                    f"recorded start differs from nominal-only maximin reconstruction in world {world}")
        require(np.array_equal(prepared["contrast_direction"], [1, -1, 0]), "unregistered achieved-input contrast")
        calibration_errors = verify_calibration(coordinates, source["xrd"], trial_ids, calibration_ids, prepared)

    return {
        "source_sha256": SOURCE_SHA256,
        "source_manifest_sha256": SOURCE_MANIFEST_SHA256,
        "prepared_sha256": file_digest(prepared_path),
        "commands": MAP_SIZE,
        "calibration_specimens": 97,
        "disjoint_swaps": int(np.count_nonzero(swap > canonical)),
        "common_target_extrema": True,
        "unchanged_compositions_targets_and_spectra": True,
        "worlds": len(worlds),
        "starts_per_world": starts.shape[1],
        "counted_initial_commands": starts.shape[2],
        "nominal_start_paths_recreated": starts.shape[0] * starts.shape[1],
        "calibration_recreated_with_held_out_trials": True,
        "maximum_absolute_calibration_differences": calibration_errors,
    }


def count_effective_shuffles(paid, scalar, edges):
    pending = set(paid)
    effective = 0
    for left, right in edges:
        if left in pending and right in pending and np.isfinite(scalar[[left, right]]).all():
            pending.difference_update((left, right))
            effective += 2 * int(abs(scalar[left] - scalar[right]) > 1e-12)
        if len(pending) < 2:
            break
    return effective


def close_to(actual, expected, where, *, threshold=1e-12):
    require(np.allclose(actual, expected, rtol=0, atol=threshold), f"reported value mismatch at {where}")


def read_trajectory_scores(bank, paths):
    worlds = bank["world_ids"].tolist()
    known_path = dict()
    x = bank["command_x"]
    pair_order = sorted(combinations(range(len(x)), 2), key=lambda edge: (round(math.dist(*x[list(edge)]), 12), *edge))
    burden = bank["achieved_y"]
    mapping = {name: bank["achieved_for_command"][i] for i, name in enumerate(CONDITIONS)}
    projection = np.linalg.solve(bank["feature_residual_covariance"], bank["feature_gradient_e"][..., None])[..., 0]
    scale = np.einsum("wa,wa->w", bank["feature_gradient_e"], projection)
    scalar = {name: np.einsum("wia,wa->wi", bank["achieved_features"][:, dest] - bank["nominal_features"], projection)
              / scale[:, None] for name, dest in mapping.items()}
    calibration = []
    for world in range(len(worlds)):
        diagnostic = {"world": world, "readout_noise_sd_fraction": 1 / math.sqrt(scale[world])}
        for name, dest in mapping.items():
            delta = x[dest, 0] - x[:, 0]
            observed = scalar[name][world]
            diagnostic[name] = {"offset_mae_fraction": float(np.mean(abs(observed - delta))),
                                "nominal_mae_fraction": float(np.mean(abs(delta))),
                                "sign_accuracy_nonzero": float(np.mean(np.sign(observed) == np.sign(delta)))
                                if name == "swap" else None}
        calibration.append(diagnostic)
    activity = {name: {"prefix_checks": 0, "changed_choices": 0, "min_effective": 2 * MAP_SIZE,
                       "max_effective": 0, "starts_with_changed_choice": 0, "readouts_moved_sum": 0}
                for name in CONDITIONS}
    quadrature = {"total": 0, "same_choice": 0, "maximum_ei_change": 0.0}
    with paths.open(encoding="utf-8-sig") as stream:
        for line in stream:
            if not line.strip():
                continue
            row = json.loads(line)
            w, start, case, arm = (row[name] for name in ("world", "start", "condition", "arm"))
            require(type(w) is int and 0 <= w < 8 and row["world_id"] == worlds[w] and type(start) is int and
                    0 <= start < 4 and case in CONDITIONS and arm in ARMS, "path world, condition, start or arm is invalid")
            key = w, case, start, arm
            require(key not in known_path, f"duplicate trajectory {key}")
            chosen = row["chosen"]
            require(len(chosen) == 40 and len(set(chosen)) == 40 and all(type(i) is int and 0 <= i < 80 for i in chosen),
                    f"invalid paid path {key}")
            require(np.array_equal(chosen[:12], bank["starts"][w, start]), f"unmatched counted start {key}")
            specimen_ids = mapping[case][chosen]
            require(len(set(specimen_ids)) == 40, f"specimen was charged twice {key}")
            world_targets = burden[w]
            minimum, maximum = min(world_targets), max(world_targets)
            require(maximum > minimum, f"nonpositive target span in {worlds[w]}")
            regret = [(maximum - max(world_targets[specimen_ids[:i]])) / (maximum - minimum)
                      for i in range(1, 41)]
            known_path[key] = regret

            diagnostic = row["diagnostics"]
            comparisons = diagnostic["same_history_shuffle"]
            quad = diagnostic["first_prefix_quadrature"]
            if start == 0 and arm in ("xrd", "uncertain"):
                require(type(quad["same_choice"]) is bool and quad["primary_order"] == 5 and quad["check_order"] == 9
                        and 0 <= quad["max_absolute_ei_change"] < math.inf, f"invalid quadrature diagnostic {key}")
                quadrature["total"] += 1
                quadrature["same_choice"] += int(quad["same_choice"])
                quadrature["maximum_ei_change"] = max(quadrature["maximum_ei_change"], quad["max_absolute_ei_change"])
            else:
                require(quad is None, f"unexpected quadrature diagnostic {key}")

            if arm != "xrd":
                require(comparisons == [], f"unexpected same-history comparison {key}")
                continue
            require(len(comparisons) == 28, f"incomplete same-history comparisons {key}")
            changes = 0
            for paid, comparison in enumerate(comparisons, start=12):
                previous = chosen[:paid]
                reassigned = comparison["reassigned_choice"]
                observed_effective = comparison["effective_reassigned"]
                require(comparison["assays_paid"] == paid and comparison["selected"] == chosen[paid] and
                        type(reassigned) is int and 0 <= reassigned < 80 and reassigned not in previous,
                        f"malformed same-history comparison {key}/{paid}")
                effective = count_effective_shuffles(previous, scalar[case][w], pair_order)
                require(observed_effective == effective, f"wrong same-history readout activity {key}/{paid}")
                summary = activity[case]
                summary["prefix_checks"] += 1
                summary["readouts_moved_sum"] += effective
                summary["min_effective"] = min(summary["min_effective"], effective)
                summary["max_effective"] = max(summary["max_effective"], effective)
                changes += int(reassigned != chosen[paid])
            summary = activity[case]
            summary["changed_choices"] += changes
            summary["starts_with_changed_choice"] += int(changes > 0)
    require(len(known_path) == 384, "missing paths from the predeclared factorial design")
    return known_path, activity, quadrature, calibration


def verify_outputs(prepared_path, paths_path, summary_path):
    reporting = json.loads(summary_path.read_text(encoding="utf-8-sig"))
    require(file_digest(prepared_path) == reporting["input_sha256"], "summary prepared file hash mismatch")
    require(file_digest(paths_path) == reporting["paths_sha256"], "summary trajectories hash mismatch")
    with np.load(prepared_path, allow_pickle=False) as bank:
        scores, activity, quadrature, calibration = read_trajectory_scores(bank, paths_path)
    require(reporting["trajectories"] == len(scores) and reporting["adaptive_selections"] == len(scores) * 28 and
            reporting["worlds"] == 8 and reporting["starts_per_world"] == 4, "incorrect report campaign counts")
    for expected, reported in zip(calibration, reporting["calibration"], strict=True):
        require(reported["world"] == expected["world"] and reported["scalar_proxy_available"] is True,
                "wrong calibration world or proxy availability")
        close_to(reported["readout_noise_sd_fraction"], expected["readout_noise_sd_fraction"], "readout sd")
        for case in CONDITIONS:
            for name in ("nominal_mae_fraction", "offset_mae_fraction"):
                close_to(reported[case][name], expected[case][name], (case, name))
            require(reported[case]["sign_accuracy_nonzero"] == expected[case]["sign_accuracy_nonzero"],
                    f"sign-accuracy mismatch in {case} calibration")

    per_world = dict()
    for case, arm in product(CONDITIONS, ARMS):
        curves = np.array([[scores[w, case, start, arm] for start in range(4)] for w in range(8)])
        world_endpoints = np.transpose([curves[:, :, 12:20].mean(axis=(1, 2)), curves[:, :, -1].mean(axis=1)])
        per_world[case, arm] = world_endpoints
        reported = reporting["mean_regret"][case][arm]
        close_to([reported[name] for name in ENDPOINTS], world_endpoints.mean(axis=0), (case, arm, "means"))
        close_to(reported["mean_curve"], curves.reshape(32, 40).mean(axis=0), (case, arm, "curve"))
        require(reported["optimum_hits_at_40"] == np.count_nonzero(curves[:, :, -1] <= 1e-12),
                f"wrong assay-40 optimum count for {case}/{arm}")

    random_worlds = np.random.Generator(np.random.PCG64(START_SEED)).integers(0, 8, (50_000, 8))
    count_matrix = np.zeros((len(random_worlds), 8), dtype=np.int8)
    for w in range(8):
        count_matrix[:, w] = (random_worlds == w).sum(axis=1)
    contrasts = dict()
    for comparator in ("recipe", "uncertain", "shuffle", "direct"):
        difference = per_world["swap", comparator] - per_world["swap", "xrd"]
        contrasts[f"swap_vs_{comparator}"] = difference
        if comparator in ("uncertain", "direct"):
            identity = per_world["identity", comparator] - per_world["identity", "xrd"]
            contrasts[f"swap_minus_identity_vs_{comparator}"] = difference - identity
    independently_reconstructed = dict()
    for contrast, values in contrasts.items():
        bootstrap_means = (count_matrix @ values) / 8
        lower, upper = np.percentile(bootstrap_means, [100 * .05 / 24, 100 * (1 - .05 / 24)], axis=0)
        independently_reconstructed[contrast] = dict()
        for idx, horizon in enumerate(ENDPOINTS):
            actual = reporting["adjusted_contrasts"][contrast][horizon]
            effect, interval = float(values[:, idx].mean()), [float(lower[idx]), float(upper[idx])]
            close_to(actual["world_gains"], values[:, idx], (contrast, horizon, "world values"))
            close_to(actual["mean"], effect, (contrast, horizon, "mean"))
            close_to(actual["familywise_95_interval"], interval, (contrast, horizon, "interval"))
            independently_reconstructed[contrast][horizon] = {"gain": effect, "adjusted_interval": interval}

    for horizon in ENDPOINTS:
        incremental = all(independently_reconstructed[f"swap_vs_{a}"][horizon]["gain"] >= .05 and
                          independently_reconstructed[f"swap_vs_{a}"][horizon]["adjusted_interval"][0] > 0
                          for a in ("uncertain", "shuffle", "direct"))
        interaction = independently_reconstructed["swap_minus_identity_vs_uncertain"][horizon]["adjusted_interval"][0] > 0
        require(reporting["criteria"][horizon] == {"all_incremental_contrasts_pass": incremental,
                                                 "interaction_pass": interaction,
                                                 "statistical_criterion_met_pending_activity": incremental and interaction},
                f"incorrect evidence criterion at {horizon}")

    return {"paths_sha256": file_digest(paths_path), "assessment_sha256": file_digest(summary_path),
            "trajectories": len(scores), "confirmed_assays_recomputed": len(scores) * 40,
            "world_bootstrap_draws": len(random_worlds), "contrasts": independently_reconstructed,
            "same_history_reassignment": activity, "quadrature_sensitivity": quadrature,
            "calibration_independently_recomputed": True,
            "mechanism_criteria": reporting["criteria"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("prepared", type=Path)
    parser.add_argument("--paths", type=Path)
    parser.add_argument("--summary", type=Path)
    parser.add_argument("--output", type=Path)
    options = parser.parse_args()
    source_audit = check_prepared(options.source, options.prepared)
    if options.paths is None and options.summary is None:
        report = source_audit
    else:
        require(options.paths and options.summary, "provide the trajectory and reporting files together")
        report = {"source": source_audit, "result": verify_outputs(options.prepared, options.paths, options.summary)}
    encoded = json.dumps(report, indent=2, allow_nan=False) + "\n"
    if options.output is None:
        print(encoded, end="")
    else:
        options.output.write_text(encoded, encoding="utf-8")


if __name__ == "__main__":
    main()
