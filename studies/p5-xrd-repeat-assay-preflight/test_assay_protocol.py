"""Fabricated evaluator fixtures for counted repeats and held-back targets."""

import unittest

import numpy as np

from assay_protocol import AssayTape


class AssayProtocolFixture(unittest.TestCase):
    def tape(self, reveal=True):
        return AssayTape([[4.0, 0.6], [0.8, 0.8], [0.9, 1.0]], [[1.0], [2.0], [3.0]],
                         [0.5, 0.8, 1.0], cap=3, reveal_structure=reveal)

    def test_a_repeat_spends_one_slot_without_revealing_a_new_structure(self):
        tape = self.tape()
        first = tape.assay(0)
        self.assertEqual((first.replicate, first.target, first.structure), (0, 4.0, (1.0,)))
        second = tape.assay(0)
        self.assertEqual((second.replicate, second.target, second.structure), (1, 0.6, None))
        self.assertEqual(tape.remaining, 1)
        np.testing.assert_array_equal(tape.eligible(), [1, 2])
        with self.assertRaises(ValueError):
            tape.assay(0)
        tape.assay(1)
        self.assertEqual(tape.remaining, 0)
        self.assertEqual(tape.eligible().size, 0)
        with self.assertRaises(ValueError):
            tape.assay(2)

    def test_reference_regret_does_not_reward_the_largest_noisy_reading(self):
        tape = self.tape()
        tape.assay(0)
        tape.assay(1)
        self.assertAlmostEqual(tape.regret(0), 0.5)
        self.assertAlmostEqual(tape.regret(1), 0.2)
        with self.assertRaises(ValueError):
            tape.regret(2)

    def test_property_only_and_structure_policy_get_same_replicate_ordinals(self):
        structured = self.tape()
        property_only = self.tape(reveal=False)
        for specimen in (1, 0, 0):
            first = structured.assay(specimen)
            second = property_only.assay(specimen)
            self.assertEqual((first.specimen, first.replicate, first.target),
                             (second.specimen, second.replicate, second.target))
            self.assertIsNone(second.structure)


if __name__ == "__main__":
    unittest.main()
