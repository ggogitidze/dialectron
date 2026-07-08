"""Helpers for charge-split spectra and kinematics extraction."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class ChargeSeparatedMasses:
    """Mass arrays split by charge category."""

    all_masses: np.ndarray
    opposite_sign_masses: np.ndarray
    same_sign_masses: np.ndarray


def split_masses_by_charge(
    frame: pd.DataFrame,
    mass_column: str = "mass_computed",
) -> ChargeSeparatedMasses:
    """Return all, opposite-sign, and same-sign mass arrays."""
    masses = frame[mass_column].to_numpy()
    charge_product = frame["Q1"].to_numpy() * frame["Q2"].to_numpy()
    opposite_mask = charge_product < 0
    same_mask = charge_product > 0
    return ChargeSeparatedMasses(
        all_masses=masses,
        opposite_sign_masses=masses[opposite_mask],
        same_sign_masses=masses[same_mask],
    )


def electron_kinematics(frame: pd.DataFrame) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Return electron-wise kinematic arrays for plotting."""
    return {
        "pt": (frame["pt1"].to_numpy(), frame["pt2"].to_numpy()),
        "eta": (frame["eta1"].to_numpy(), frame["eta2"].to_numpy()),
        "phi": (frame["phi1"].to_numpy(), frame["phi2"].to_numpy()),
    }

