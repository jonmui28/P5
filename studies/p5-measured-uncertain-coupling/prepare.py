"""Stage historical development arrays or create an outcome-free resource fixture."""

import argparse
from pathlib import Path

import numpy as np


def save(path, x, blocks, y, spectra, ids):
    np.savez_compressed(path, x=x, blocks=blocks, y=y, spectra=spectra, ids=ids)


def fractions(values):
    return values / values.sum(axis=1, keepdims=True)


def history(root, output):
    with np.load(root / "p5-e110-run/e110/private/crmno_e110_holdout.npz", allow_pickle=False) as source:
        library_offsets = source["library_offsets"]
        blocks = np.repeat(source["library_ids"], np.diff(library_offsets))
        row_offsets = library_offsets[source["pool_offsets"]]
        for tag, start, stop in zip("ab", row_offsets[:-1], row_offsets[1:]):
            sl = slice(start, stop)
            save(output / f"crmno_{tag}.npz", fractions(source["composition"][sl]),
                 blocks[sl], source["property_eV"][sl], source["intensity"][sl],
                 source["sample_ids"][sl])
    source_file = root / "p5-measured-followon-qualification/private/bacus_7wafer_canonical.npz"
    with np.load(source_file, allow_pickle=False) as source:
        for tag, sl in (("a", slice(0, 4)), ("b", slice(4, 7))):
            x = source["composition"][sl].reshape(-1, 3)
            blocks = np.repeat(source["library_ids"][sl], source["sample_ids"].shape[1])
            save(output / f"bacus_{tag}.npz", fractions(x), blocks,
                 source["property_eV"][sl].ravel(),
                 source["intensity"][sl].reshape(len(x), -1),
                 source["sample_ids"][sl].ravel())


def fixture(output):
    rng = np.random.default_rng(113199)
    n, channels = 966, 4500
    x = rng.dirichlet([1.8, 1.8, 1.8], n)
    blocks = np.repeat(np.arange(3), n // 3)
    phase = np.tanh(20 * (x[:, 0] - 0.4)) + rng.normal(0, 0.3, n)
    angle = np.linspace(20, 80, channels)
    spectra = 0.2 + rng.gamma(1, 0.02, size=(n, channels))
    spectra += np.exp(-0.5 * ((angle[None, :] - 43 - 2 * phase[:, None]) / 0.2) ** 2)
    y = 0.5 * x[:, 2] + 0.3 * phase + rng.normal(0, 0.1, n)
    save(output / "fixture.npz", x, blocks, y, spectra, np.arange(n))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--historical-root", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.historical_root:
        history(args.historical_root, args.output)
    else:
        fixture(args.output)


if __name__ == "__main__":
    main()
