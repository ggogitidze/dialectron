"""Unit tests for dataset loading and cleanup."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.kinematics import load_dielectron_data


class LoadingTests(unittest.TestCase):
    """Checks for header normalization and row retention rules."""

    def test_header_whitespace_is_stripped_and_missing_m_rows_are_retained(self) -> None:
        frame = pd.DataFrame(
            [
                {
                    "Run": 1,
                    "Event": 11,
                    "E1": 45.6,
                    "px1 ": 0.0,
                    "py1": 0.0,
                    "pz1": 45.6,
                    "pt1": 1.0,
                    "eta1": 0.1,
                    "phi1": 0.2,
                    "Q1": -1,
                    "E2": 45.6,
                    "px2": 0.0,
                    "py2": 0.0,
                    "pz2": -45.6,
                    "pt2": 1.0,
                    "eta2": -0.1,
                    "phi2": -0.2,
                    "Q2": 1,
                    "M": None,
                },
                {
                    "Run": 1,
                    "Event": 12,
                    "E1": 30.0,
                    "px1 ": 2.0,
                    "py1": 1.0,
                    "pz1": 29.0,
                    "pt1": 2.2,
                    "eta1": 0.2,
                    "phi1": 0.3,
                    "Q1": 1,
                    "E2": 30.0,
                    "px2": -2.0,
                    "py2": -1.0,
                    "pz2": -29.0,
                    "pt2": 2.2,
                    "eta2": -0.2,
                    "phi2": -0.3,
                    "Q2": -1,
                    "M": 60.0,
                },
            ]
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / "dielectron.csv"
            frame.to_csv(csv_path, index=False)
            loaded, summary = load_dielectron_data(csv_path)

        self.assertIn("px1", loaded.columns)
        self.assertNotIn("px1 ", loaded.columns)
        self.assertEqual(len(loaded), 2)
        self.assertEqual(summary.missing_provided_mass_rows, 1)
        self.assertEqual(summary.dropped_rows_missing_required, 0)


if __name__ == "__main__":
    unittest.main()

