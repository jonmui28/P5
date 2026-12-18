"""Allocate complete assay blocks between ordinary EI and diversity."""

import numpy as np

import strategy_j as diversity


ALTERNATIVES = {
    "structure_block_allocation": "structural_repeat_avoidance",
    "property_block_allocation": "property_repeat_avoidance",
}


def next_block(reward, start_count, block_size, exploration):
    """Replay block decisions using confirmed incumbent gains before each block."""
    completed = (len(reward) - start_count) // block_size
    counts = np.zeros(2, dtype=int)
    totals = np.zeros(2)
    initial = reward[:start_count]
    initial_scale = initial.std() if np.ptp(initial) > 0 else 0.0
    for block in range(completed + 1):
        if block < 2:
            arm = block
        else:
            mean = (totals + .5) / (counts + 1)
            optimism = exploration * np.sqrt(np.log(block + 1) / (counts + 1))
            arm = int(np.argmax(np.round(mean + optimism, 12)))
        if block == completed:
            return arm
        first = start_count + block * block_size
        past_best = reward[:first].max()
        gain = max(0.0, reward[first:first + block_size].max() - past_best)
        credit = min(1.0, gain / initial_scale) if initial_scale > 0 else float(gain > 0)
        counts[arm] += 1
        totals[arm] += credit


def scores(method, context, labels, params):
    """Use a frozen diversity policy when a completed-block allocator chooses it."""
    if method not in ALTERNATIVES:
        raise ValueError(f"unknown block allocation strategy {method!r}")
    reward = context.y[np.argsort(context.order)]
    if next_block(reward, 12, 4, params["block_exploration"]) == 0:
        return context.recipe_ei
    return diversity.scores(ALTERNATIVES[method], context, labels,
                            params | {"diversity_assays": list(range(13, 41))})
