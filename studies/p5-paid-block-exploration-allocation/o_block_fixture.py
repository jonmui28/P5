"""Fabricated checks for chronological block allocation."""

import numpy as np

from strategy_o import next_block


base = np.arange(12, dtype=float)
block_without_gain = np.repeat(2.0, 4)
block_with_gain = np.repeat(24.0, 4)
assert next_block(base, 12, 4, .35) == 0
assert next_block(np.r_[base, 50, 60, 70], 12, 4, .35) == 0
assert next_block(np.r_[base, block_without_gain], 12, 4, .35) == 1
assert next_block(np.r_[base, block_with_gain, block_without_gain], 12, 4, .35) == 0
preference = np.r_[base, block_without_gain, block_with_gain]
assert next_block(preference, 12, 4, .35) == 1
assert next_block(preference * 2 - 5, 12, 4, .35) == 1
assert next_block(np.r_[preference, -1, -2, 800], 12, 4, .35) == 1
print("Verified both forced blocks, recorded gain allocation, and common affine rescaling.")
