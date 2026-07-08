"""Dataset loading and invariant-mass reconstruction."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

EXPECTED_COLUMNS = [
    "Run",
    "Event",
    "E1",
    "px1",
    "py1",
    "pz1",
    "pt1",
    "eta1",
    "phi1",
    "Q1",
    "E2",
    "px2",
    "py2",
    "pz2",
    "pt2",
    "eta2",
    "phi2",
    "Q2",
    "M",
]
REQUIRED_INPUT_COLUMNS = [
    "E1",
    "px1",
    "py1",
    "pz1",
    "Q1",
    "E2",
    "px2",
    "py2",
    "pz2",
    "Q2",
]


@dataclass(frozen=True)
class DatasetSummary:
    """Row counts collected during data loading."""

    total_rows: int
    analysis_rows: int
    dropped_rows_missing_required: int
    missing_provided_mass_rows: int
    opposite_sign_rows: int
    same_sign_rows: int

    def to_dict(self) -> dict[str, int]:
        """Return a JSON-serializable view of the summary."""
        return {
            "total_rows": self.total_rows,
            "analysis_rows": self.analysis_rows,
            "dropped_rows_missing_required": self.dropped_rows_missing_required,
            "missing_provided_mass_rows": self.missing_provided_mass_rows,
            "opposite_sign_rows": self.opposite_sign_rows,
            "same_sign_rows": self.same_sign_rows,
        }


@dataclass(frozen=True)
class MassValidationResult:
    """Metrics and arrays for comparing recomputed and provided masses."""

    compared_rows: int
    max_abs_deviation: float
    mean_abs_deviation: float
    rms_deviation: float
    computed_mass: np.ndarray
    provided_mass: np.ndarray
    residuals: np.ndarray

    def to_dict(self) -> dict[str, float | int]:
        """Return a JSON-serializable view of the validation metrics."""
        return {
            "compared_rows": self.compared_rows,
            "max_abs_deviation": self.max_abs_deviation,
            "mean_abs_deviation": self.mean_abs_deviation,
            "rms_deviation": self.rms_deviation,
        }


def load_dielectron_data(data_path: Path) -> tuple[pd.DataFrame, DatasetSummary]:
    """Load the dielectron CSV, normalize headers, and drop invalid rows."""
    frame = pd.read_csv(data_path)
    frame = frame.rename(columns=lambda column: column.strip())

    missing_columns = sorted(set(EXPECTED_COLUMNS) - set(frame.columns))
    if missing_columns:
        raise ValueError(f"Missing expected columns: {missing_columns}")

    total_rows = int(len(frame))
    missing_provided_mass_rows = int(frame["M"].isna().sum())
    cleaned = frame.dropna(subset=REQUIRED_INPUT_COLUMNS).copy()
    dropped_rows_missing_required = total_rows - int(len(cleaned))

    charge_product = cleaned["Q1"] * cleaned["Q2"]
    opposite_sign_rows = int((charge_product < 0).sum())
    same_sign_rows = int((charge_product > 0).sum())

    summary = DatasetSummary(
        total_rows=total_rows,
        analysis_rows=int(len(cleaned)),
        dropped_rows_missing_required=dropped_rows_missing_required,
        missing_provided_mass_rows=missing_provided_mass_rows,
        opposite_sign_rows=opposite_sign_rows,
        same_sign_rows=same_sign_rows,
    )
    return cleaned, summary


def invariant_mass_from_four_vectors(
    e1: np.ndarray,
    px1: np.ndarray,
    py1: np.ndarray,
    pz1: np.ndarray,
    e2: np.ndarray,
    px2: np.ndarray,
    py2: np.ndarray,
    pz2: np.ndarray,
) -> np.ndarray:
    """Compute the invariant mass of a two-electron system."""
    energy_sum = e1 + e2
    px_sum = px1 + px2
    py_sum = py1 + py2
    pz_sum = pz1 + pz2
    mass_squared = energy_sum**2 - (px_sum**2 + py_sum**2 + pz_sum**2)
    return np.sqrt(np.clip(mass_squared, a_min=0.0, a_max=None))


def compute_invariant_mass(frame: pd.DataFrame) -> np.ndarray:
    """Compute invariant mass from a cleaned dielectron dataframe."""
    return invariant_mass_from_four_vectors(
        frame["E1"].to_numpy(),
        frame["px1"].to_numpy(),
        frame["py1"].to_numpy(),
        frame["pz1"].to_numpy(),
        frame["E2"].to_numpy(),
        frame["px2"].to_numpy(),
        frame["py2"].to_numpy(),
        frame["pz2"].to_numpy(),
    )


def validate_mass_column(
    computed_mass: np.ndarray,
    provided_mass: pd.Series,
) -> MassValidationResult:
    """Compare the recomputed mass against the provided CSV column."""
    valid_mask = provided_mass.notna().to_numpy()
    provided_values = provided_mass.to_numpy()[valid_mask]
    computed_values = computed_mass[valid_mask]
    residuals = computed_values - provided_values

    return MassValidationResult(
        compared_rows=int(valid_mask.sum()),
        max_abs_deviation=float(np.max(np.abs(residuals))),
        mean_abs_deviation=float(np.mean(np.abs(residuals))),
        rms_deviation=float(np.sqrt(np.mean(residuals**2))),
        computed_mass=computed_values,
        provided_mass=provided_values,
        residuals=residuals,
    )

