"""Unit tests for weighted fit bookkeeping."""

from __future__ import annotations

import unittest

import numpy as np

from src.fit import build_binned_fit_inputs, compute_weighted_chi2


class FitBookkeepingTests(unittest.TestCase):
    """Checks for non-empty-bin selection and chi-square accounting."""

    def test_empty_bins_are_excluded_from_fit_inputs(self) -> None:
        masses = np.array([70.1, 70.2, 70.3, 73.2, 73.3, 73.4])
        histogram = build_binned_fit_inputs(masses, fit_range=(70.0, 75.0), histogram_bins=5)

        self.assertEqual(histogram.counts.tolist(), [3.0, 0.0, 0.0, 3.0, 0.0])
        self.assertEqual(histogram.fit_counts.tolist(), [3.0, 3.0])
        self.assertEqual(histogram.fit_errors.tolist(), [np.sqrt(3.0), np.sqrt(3.0)])
        self.assertEqual(histogram.fitted_bin_count, 2)

    def test_chi_square_uses_only_non_empty_bins(self) -> None:
        observed = np.array([4.0, 9.0, 16.0])
        expected = np.array([5.0, 8.0, 14.0])
        errors = np.sqrt(observed)
        chi2, ndf, chi2_ndf = compute_weighted_chi2(
            observed=observed,
            expected=expected,
            bin_errors=errors,
            n_parameters=2,
        )

        expected_chi2 = ((4.0 - 5.0) / 2.0) ** 2 + ((9.0 - 8.0) / 3.0) ** 2 + ((16.0 - 14.0) / 4.0) ** 2
        self.assertAlmostEqual(chi2, expected_chi2)
        self.assertEqual(ndf, 1)
        self.assertAlmostEqual(chi2_ndf, expected_chi2)


if __name__ == "__main__":
    unittest.main()
