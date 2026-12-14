"""Create a fabricated sealed replay fixture for the exact worker."""

import sys
from pathlib import Path

import numpy as np


def main():
    output = Path(sys.argv[1])
    output.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(114303)
    count = 352
    theta = np.linspace(10, 100, 8282)
    x = rng.dirichlet([1, 1, 1], count)
    ids = np.arange(count)
    phase = 1 / (1 + np.exp(-8 * (x[:, 0] - x[:, 1])))
    patterns = np.stack([
        1.0 * np.exp(-0.5 * ((theta - 14.7) / 0.11)**2) + 0.8 * np.exp(-0.5 * ((theta - 28.4) / 0.12)**2),
        1.0 * np.exp(-0.5 * ((theta - 30.1) / 0.11)**2) + 0.7 * np.exp(-0.5 * ((theta - 50.2) / 0.12)**2),
    ])
    scans = 20 * (phase[:, None] * patterns[0] + (1 - phase[:, None]) * patterns[1])
    scans += rng.normal(0, 0.2, scans.shape)
    y = 0.55 * phase - 0.35 * x[:, 2] + rng.normal(0, 0.02, count)
    np.savez_compressed(output / "public.npz", x=x, theta=theta, ids=ids, blocks=np.zeros(count, dtype=int))
    np.savez_compressed(output / "evaluator.npz", ids=ids, y=y, spectra=scans)
    np.savez_compressed(output / "templates.npz", theta=theta, templates=patterns,
                        phase_names=np.array(["phase_a", "phase_b"]))


if __name__ == "__main__":
    main()
