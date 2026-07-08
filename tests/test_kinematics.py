"""Unit tests for invariant-mass reconstruction."""

from __future__ import annotations

import unittest

import numpy as np

from src.kinematics import invariant_mass_from_four_vectors


class InvariantMassTests(unittest.TestCase):
    """Checks for invariant-mass calculations."""

    def test_back_to_back_45p6_gev_electrons_reconstruct_to_91p2(self) -> None:
        mass = invariant_mass_from_four_vectors(
            e1=np.array([45.6]),
            px1=np.array([0.0]),
            py1=np.array([0.0]),
            pz1=np.array([45.6]),
            e2=np.array([45.6]),
            px2=np.array([0.0]),
            py2=np.array([0.0]),
            pz2=np.array([-45.6]),
        )
        self.assertTrue(np.isclose(mass[0], 91.2, atol=1e-6))


if __name__ == "__main__":
    unittest.main()

