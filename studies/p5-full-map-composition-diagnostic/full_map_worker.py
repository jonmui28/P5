"""Run the E179 full achieved-composition map hindsight reference."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
from time import perf_counter

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.spatial.distance import cdist

from campaign_worker import (
    CONDITIONS, LENGTH_MULTIPLIERS, NOISE_VARIANCE, PREPARED_SHA256, START, TOTAL,
    Paid, actual_paid_arrays, choose, require,
)
from composition_gp import GPComponent, RecipeInputs, mixture_ei


E179_WORKERS = {
    "campaign_worker.py": "3dd2512924f7f12fee41fa73d744294dc5d7c86b2a6efb7285782699244e235f",
    "composition_gp.py": "22a6d9f8dd4aa1300d36f61f3558abc6fd9131d4b5dba7e2cca39210f58448f2",
}
TAPE_FIELDS = ("command_x", "achieved_for_command", "achieved_y", "starts", "world_ids")


def read_fields(archive):
    """Deserialize only the required arrays, without touching diffraction fields."""
    return {key: archive[key] for key in TAPE_FIELDS}


def read_tape(path):
    with np.load(path, allow_pickle=False) as archive:
        data = read_fields(archive)
    x, mapping, reward = (data[key] for key in ("command_x", "achieved_for_command", "achieved_y"))
    starts, ids = data["starts"], data["world_ids"]
    require(x.shape == (80, 3) and np.isfinite(x).all() and np.all(x >= 0) and
            np.allclose(x.sum(axis=1), 1, atol=1e-10, rtol=0), "invalid archived composition grid")
    require(mapping.shape == (2, 80) and np.issubdtype(mapping.dtype, np.integer) and
            np.array_equal(mapping[0], np.arange(80)) and np.array_equal(np.sort(mapping[1]), np.arange(80)) and
            np.array_equal(mapping[1, mapping[1]], mapping[0]), "invalid archived condition maps")
    difference = x[mapping[1]] - x
    require(np.allclose(difference, difference[:, :1] * [1., -1., 0.], atol=1e-10, rtol=0) and
            np.allclose(np.abs(difference[:, 0]), .05, atol=1e-10, rtol=0), "expected the exact registered ±5 at.% map")
    require(reward.shape == (8, 80) and np.isfinite(reward).all() and ids.shape == (8,) and len(set(ids)) == 8 and
            starts.shape == (8, 4, START) and np.issubdtype(starts.dtype, np.integer) and
            np.all((starts >= 0) & (starts < 80)) and all(len(set(row)) == START for row in starts.reshape(-1, START)),
            "invalid matched worlds or ordered pilots")
    return data


class PropertyTape:
    """Keep achieved-row properties private and reveal one paid selection at a time."""

    def __init__(self, mapping, reward):
        self.__map = mapping
        self.__reward = reward

    def observe(self, command):
        return Paid(command, float(self.__reward[self.__map[command]]))


class FullMapPolicy:
    """An evaluator-only composition map with the original E179 property fit."""

    def __init__(self, commanded, achieved):
        distance = cdist(commanded, commanded)
        median = float(np.median(distance[np.triu_indices(len(commanded), 1)]))
        require(np.isfinite(median) and median > 0, "invalid median commanded distance")
        self.lengths = tuple(ratio * median for ratio in LENGTH_MULTIPLIERS)
        self.inputs = RecipeInputs(commanded, achieved[:, None, :], np.ones((len(commanded), 1)))

    def scores(self, history):
        sites, query, reward, _, _ = actual_paid_arrays(history, len(self.inputs.nominal))
        paid, candidates = self.inputs.subset(sites), self.inputs.subset(query)
        # All drift hypotheses now share the same paid and candidate descriptors.
        # Their paid true-shift likelihood sums to a common factor across the two kernels.
        components = [GPComponent(paid, candidates, length, 0.) for length in self.lengths]
        values, _ = mixture_ei(components, reward, noise_variance=NOISE_VARIANCE)
        require(values.shape == query.shape and np.isfinite(values).all(), "invalid full-map acquisition scores")
        return query, values


def run_path(policy, evaluator, start):
    history = [evaluator.observe(int(command)) for command in start]
    while len(history) < TOTAL:
        selected = choose(*policy.scores(history))
        history.append(evaluator.observe(selected))
    return [row.command for row in history]


def frozen_digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prepared", type=Path)
    parser.add_argument("paths", type=Path)
    args = parser.parse_args()
    base = Path(__file__).resolve().parent
    for file, digest in E179_WORKERS.items():
        require(frozen_digest(base / file) == digest, f"changed pinned E179 implementation: {file}")
    digest = frozen_digest(args.prepared)
    require(digest == PREPARED_SHA256, "changed E179 prepared archive")
    print(f"Prepared SHA-256 {digest}", flush=True)
    began = perf_counter()
    data = read_tape(args.prepared)
    x, maps = data["command_x"], data["achieved_for_command"]
    policies = [FullMapPolicy(x, x[rows]) for rows in maps]
    total_paths = 0
    with args.paths.open("x", encoding="utf-8", newline="\n") as output:
        for world, world_id in enumerate(data["world_ids"]):
            for condition, mapping, policy in zip(CONDITIONS, maps, policies, strict=True):
                evaluator = PropertyTape(mapping, data["achieved_y"][world])
                for start_index, start in enumerate(data["starts"][world]):
                    chosen = run_path(policy, evaluator, start)
                    line = {"world": world, "world_id": str(world_id), "condition": condition, "start": start_index,
                            "arm": "full_map", "chosen": chosen}
                    output.write(json.dumps(line, separators=(",", ":"), allow_nan=False) + "\n")
                    total_paths += 1
            output.flush()
            print(f"Completed world {world}: {total_paths}/64 paths", flush=True)
    require(total_paths == 64, "incomplete matched world paths")
    print(f"Completed {total_paths} full-map paths in {perf_counter() - began:.2f} s", flush=True)


if __name__ == "__main__":
    main()
