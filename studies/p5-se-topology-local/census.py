"""Measure structure guard support under a geometry-only schedule from a public archive."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
from subprocess import check_output
from urllib.parse import urlencode

import numpy as np
from scipy.spatial.distance import cdist


API = "https://contribs-api.materialsproject.org/contributions/?"
FIELDS = "id,identifier,formula,data.elements,data.oxidation,data.tolerance"
SLOTS = ("B1", "B2")
LIMIT = 500
SEED = 13420261217
STARTS = 48


def request(slot, labels, page=1):
    params = {"project": "Multinary_Oxides", f"data__elements__{slot}__exact": "Se",
              "_fields": FIELDS + (",data.perovskite" if labels else ""), "_limit": LIMIT,
              "_sort": "id", "page": page}
    url = API + urlencode(params)
    body = check_output(["curl.exe", "-fsSL", "--retry", "2", "--max-time", "30", url])
    obj = json.loads(body)
    receipt = {"query": url, "sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body), "rows": len(obj["data"])}
    return receipt, obj


def fetch(slot, labels):
    receipt, first = request(slot, labels)
    pages = [(receipt, first)]
    with ThreadPoolExecutor(max_workers=3) as pool:
        pages.extend(pool.map(lambda p: request(slot, labels, p), range(2, first["total_pages"] + 1)))
    fields = {"elements", "oxidation", "tolerance", *({"perovskite"} if labels else ())}
    rows = [row for _, page in pages for row in page["data"]]
    if len(rows) != first["total_count"] or len({row["id"] for row in rows}) != len(rows):
        raise ValueError(f"incomplete or duplicated projection for Se on {slot}")
    if any(page["total_count"] != len(rows) or page["total_pages"] != len(pages) for _, page in pages):
        raise ValueError(f"source count changed while paging Se on {slot}")
    if any(set(row["data"]) != fields or row["data"]["elements"][slot] != "Se" for row in rows):
        raise ValueError(f"unexpected schema or source filter for Se on {slot}")
    return rows, [r for r, _ in pages]


def eligible(rows):
    found = {}
    for row in rows:
        values = row["data"]
        a1, a2, b1, b2 = (values["elements"][site] for site in ("A1", "A2", "B1", "B2"))
        if a1 != a2 or b1 == b2:
            continue
        se = "B1" if b1 == "Se" else "B2"
        if values["oxidation"][se]["value"] != 4:
            continue
        key = (a1, *sorted((b1, b2)))
        if key in found:
            raise ValueError(f"multiple records for canonical nominal recipe {key}")
        found[key] = row
    return dict(sorted(found.items()))


def recipe_geometry(roster):
    keys = list(roster)
    a_set = sorted({key[0] for key in keys})
    b_set = sorted({symbol for key in keys for symbol in key[1:]})
    a_occupancy = np.array([[float(key[0] == atom) for atom in a_set] for key in keys])
    b_occupancy = np.array([[0.5 * float(atom in key[1:]) for atom in b_set] for key in keys])
    tolerance = np.array([[v["data"]["tolerance"][q]["value"] for q in ("t", "tau")] for v in roster.values()])
    if not np.isfinite(tolerance).all() or (tolerance.std(axis=0) == 0).any():
        raise ValueError("invalid shared nominal tolerance coordinates")
    features = np.column_stack((a_occupancy, b_occupancy, 0.5 * (tolerance - tolerance.mean(axis=0)) / tolerance.std(axis=0)))
    return cdist(features, features), a_set, b_set


def schedules(distance):
    rng = np.random.default_rng(SEED)
    memberships = set()
    result = []
    for _ in range(10000):
        picked = list(map(int, rng.choice(len(distance), size=2, replace=False)))
        clearance = distance[picked].min(axis=0)
        while len(picked) < 40:
            clearance[picked] = -np.inf
            selected = int(np.argmax(np.round(clearance, 12)))
            picked.append(selected)
            clearance = np.minimum(clearance, distance[selected])
        membership = tuple(sorted(picked[:12]))
        if membership in memberships:
            continue
        memberships.add(membership)
        result.append(picked)
        if len(result) == STARTS:
            return np.array(result)
    raise ValueError("geometry did not yield 48 distinct start memberships")


def availability(labels, paths, keys):
    results = {}
    for n in (12, 13, 20, 40):
        counts = labels[paths[:, :n]].sum(axis=1)
        minority = np.minimum(counts, n - counts)
        a_counts = [len({keys[index][0] for index in path[:n]}) for path in paths]
        results[n] = {"started": len(paths), "supports_some_incumbent": int(np.sum(minority >= 2)),
                      "supports_every_incumbent": int(np.sum(minority >= 3)),
                      "min_of_smaller_class_count": int(minority.min()), "median_of_smaller_class_count": float(np.median(minority)),
                      "max_of_smaller_class_count": int(minority.max()), "median_distinct_nominal_A": float(np.median(a_counts))}
    return results


def proposed_anchor_support(dist, paid, labels, anchor, pairs, bandwidth):
    active_labels = labels[paid].copy()
    anchor_pos = np.searchsorted(paid, anchor)
    movable = np.flatnonzero(paid != anchor)
    rotation_order = movable[np.lexsort((paid[movable], np.round(dist[anchor, paid[movable]], 12)))]
    rotated = active_labels.copy()
    rotated[rotation_order] = active_labels[np.roll(rotation_order, len(rotation_order) // 2)]
    donors = dist[np.ix_(pairs, paid)]
    nearest = np.argsort(np.round(donors, 12), axis=1, kind="stable")[:, :4]
    weights = np.exp(-0.5 * (np.take_along_axis(donors, nearest, axis=1) / bandwidth) ** 2)
    probabilities = []
    for states in (active_labels, rotated):
        same = states == states[anchor_pos]
        others = same[movable]
        if min(others.sum(), len(others) - others.sum()) < 2:
            probabilities.append((np.full(len(pairs), same.mean()), False))
            continue
        values = (0.5 * same.mean() + (weights * same[nearest]).sum(axis=1)) / (0.5 + weights.sum(axis=1))
        probabilities.append((values, np.ptp(values) >= 0.05))
    moved = np.mean(rotated[movable] != active_labels[movable])
    shift = np.abs(probabilities[0][0] - probabilities[1][0]).mean()
    return probabilities[0][1], bool(moved >= 1 / 3 and shift >= 0.05)


def without_property(distance, paths, labels):
    bandwidth = 0.5 * float(np.median(distance[np.triu_indices(len(distance), 1)]))
    supports = np.empty((len(paths), 14, 4), dtype=bool)
    for trace_index, path in enumerate(paths):
        for slot, n in enumerate(range(13, 40, 2)):
            paid = np.sort(path[:n])
            available = np.setdiff1d(np.arange(len(distance)), paid, assume_unique=True)
            first = (slot % 3) * 8
            pass_by_anchor = []
            for anchor in paid:
                unordered = np.lexsort((available, np.round(distance[anchor, available], 12)))
                candidates = available[unordered[first:first + 8]]
                pass_by_anchor.append(proposed_anchor_support(distance, paid, labels, anchor, candidates, bandwidth))
            tests = np.array(pass_by_anchor)
            supports[trace_index, slot] = [tests[:, 0].any(), tests[:, 0].all(), tests[:, 1].any(), tests[:, 1].all()]
    return {"local_slots": int(supports.shape[0] * supports.shape[1]),
            "local_slots_where_forecast_can_activate": int(supports[:, :, 0].sum()),
            "local_slots_where_forecast_activates_for_every_anchor": int(supports[:, :, 1].sum()),
            "starts_with_5_rotations_if_some_anchors_qualify": int((supports[:, :, 2].sum(axis=1) >= 5).sum()),
            "starts_with_5_rotations_for_every_anchor": int((supports[:, :, 3].sum(axis=1) >= 5).sum()),
            "first_local_slot_starts_where_forecast_can_activate": int(supports[:, 0, 0].sum()),
            "first_local_slot_starts_where_forecast_activates_for_every_anchor": int(supports[:, 0, 1].sum())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("mode", choices=("nominal", "support"))
    args = parser.parse_args()
    sources = [fetch(position, False) for position in SLOTS]
    pool = [row for rows, _ in sources for row in rows]
    roster = eligible(pool)
    if len(roster) < 63:
        raise ValueError("insufficient recipes for 40 assays plus the three local geometry strata")
    distance, a_set, b_set = recipe_geometry(roster)
    paths = schedules(distance)
    nominal_reference = [[key, row["id"]] for key, row in roster.items()]
    receipt = {
        "nominal_rows": len(roster), "A_elements": len(a_set), "B_elements": len(b_set),
        "seed": SEED, "start_count": STARTS, "eligible_source_rows_by_query": {slot:len(eligible(rows)) for slot,(rows,_) in zip(SLOTS,sources)},
        "nominal_columns": FIELDS, "nominal_source_pages": [page for _, pages in sources for page in pages],
        "nominal_roster_sha256": hashlib.sha256(json.dumps(nominal_reference, separators=(",", ":")).encode()).hexdigest(),
        "geometry_schedule_sha256": hashlib.sha256(json.dumps(paths.tolist(), separators=(",", ":")).encode()).hexdigest(),
    }
    if args.mode == "support":
        reference = json.loads((args.base / "nominal_receipt.json").read_text(encoding="utf-8"))
        if receipt != reference:
            raise ValueError("source or schedule changed after the nominal freeze")
        state_files = [fetch(position, True) for position in SLOTS]
        states = eligible([row for rows, _ in state_files for row in rows])
        if states.keys() != roster.keys():
            raise ValueError("source connectivity projection changed the cohort")
        selected_states = []
        for key, nominal in roster.items():
            candidate = states[key].copy()
            candidate["data"] = candidate["data"].copy()
            state = candidate["data"].pop("perovskite")
            if nominal != candidate or state not in ("Yes", "No"):
                raise ValueError("candidate values changed or a source state is unrecognized")
            selected_states.append(state == "Yes")
        labels = np.array(selected_states, dtype=int)
        receipt["support_source_pages"] = [r for _, pages in state_files for r in pages]
        receipt["source_classes"] = {"retained": int(labels.sum()), "lost": int(len(labels) - labels.sum())}
        receipt["support_by_panel"] = {
            name: availability(labels, paths[subset], list(roster))
            for name, subset in {"pooled": slice(None), "first_half": slice(24), "second_half": slice(24, None)}.items()
        }
        receipt["forecast_and_rotation_support"] = without_property(distance, paths, labels)
    path = args.base / f"{args.mode}_receipt.json"
    path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items() if not key.endswith("_pages")}, indent=2))


if __name__ == "__main__":
    main()
