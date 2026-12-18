"""Evaluator-side interface for fixed-specimen first assays and repeats."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class PaidAssay:
    specimen: int
    replicate: int
    target: float
    structure: tuple[float, ...] | None


class AssayTape:
    """Expose one archived assay at a time and retain truth for scoring."""

    def __init__(self, repeats, structures, reference, *, cap=40, reveal_structure=False):
        self._repeats = tuple(tuple(float(y) for y in row) for row in repeats)
        self._structures = tuple(tuple(float(value) for value in row) for row in structures)
        self._reference = np.asarray(reference, dtype=float).copy()
        count = len(self._repeats)
        if (count < 1 or type(cap) is not int or cap < 1 or len(self._structures) != count or
                self._reference.shape != (count,) or not np.isfinite(self._reference).all() or
                any(not row or not np.isfinite(row).all() for row in self._repeats) or
                any(not row or not np.isfinite(row).all() for row in self._structures)):
            raise ValueError("Require known specimens, finite fixed references, and finite nonempty assay tapes.")
        self.cap = cap
        self._reveal_structure = bool(reveal_structure)
        self._spent = 0
        self._paid_counts = np.zeros(count, dtype=int)

    @property
    def remaining(self):
        return self.cap - self._spent

    def eligible(self):
        if self.remaining == 0:
            return np.empty(0, dtype=int)
        return np.flatnonzero(self._paid_counts < [len(row) for row in self._repeats])

    def assay(self, specimen):
        if type(specimen) is not int or not 0 <= specimen < len(self._repeats):
            raise ValueError("Invalid specimen ID.")
        replicate = int(self._paid_counts[specimen])
        if self.remaining == 0 or replicate >= len(self._repeats[specimen]):
            raise ValueError("No counted assay remains for this specimen.")
        self._spent += 1
        self._paid_counts[specimen] += 1
        structure = self._structures[specimen] if self._reveal_structure and replicate == 0 else None
        return PaidAssay(specimen, replicate, self._repeats[specimen][replicate], structure)

    def regret(self, recommendation):
        if type(recommendation) is not int or not 0 <= recommendation < len(self._repeats):
            raise ValueError("Invalid recommendation.")
        if self._paid_counts[recommendation] == 0:
            raise ValueError("Recommendation requires an assayed specimen.")
        return float(self._reference.max() - self._reference[recommendation])
