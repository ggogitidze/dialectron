"""Configuration values for the dielectron resonance analysis."""

from __future__ import annotations

from pathlib import Path

import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
FIGURES_DIR = BASE_DIR / "figures"
OUTPUTS_DIR = BASE_DIR / "outputs"
README_PATH = BASE_DIR / "README.md"
FIT_RESULTS_PATH = OUTPUTS_DIR / "fit_results.json"

RANDOM_STATE = 42
PLOT_DPI = 150

FULL_SPECTRUM_RANGE = (2.0, 110.0)
FULL_SPECTRUM_BINS = np.logspace(
    np.log10(FULL_SPECTRUM_RANGE[0]),
    np.log10(FULL_SPECTRUM_RANGE[1]),
    180,
)
LOW_MASS_RANGE = (2.0, 12.0)
LOW_MASS_BINS = np.linspace(LOW_MASS_RANGE[0], LOW_MASS_RANGE[1], 220)
CHARGE_COMPARISON_BINS = np.logspace(
    np.log10(FULL_SPECTRUM_RANGE[0]),
    np.log10(FULL_SPECTRUM_RANGE[1]),
    140,
)
PT_BINS = np.linspace(0.0, 120.0, 60)
ETA_BINS = np.linspace(-3.2, 3.2, 65)
PHI_BINS = np.linspace(-3.2, 3.2, 65)

Z_DISPLAY_RANGE = (60.0, 120.0)
Z_FIT_RANGE = (70.0, 110.0)
Z_FIT_BINS = 100

Z_MASS_REFERENCE = 91.1880
Z_NATURAL_WIDTH_REFERENCE = 2.4952

README_RESULTS_START = "<!-- RESULTS_START -->"
README_RESULTS_END = "<!-- RESULTS_END -->"

RESONANCE_MARKERS = {
    "J/psi": 3.0969,
    "psi(2S)": 3.6861,
    "Upsilon(1S)": 9.4603,
    "Upsilon(2S)": 10.0233,
    "Upsilon(3S)": 10.3552,
    "Z": Z_MASS_REFERENCE,
}

FIGURE_PATHS = {
    "mass_spectrum_full": FIGURES_DIR / "mass_spectrum_full.png",
    "z_peak_fit": FIGURES_DIR / "z_peak_fit.png",
    "jpsi_upsilon_region": FIGURES_DIR / "jpsi_upsilon_region.png",
    "computed_vs_provided_mass": FIGURES_DIR / "computed_vs_provided_mass.png",
    "opposite_vs_same_sign": FIGURES_DIR / "opposite_vs_same_sign.png",
    "kinematics": FIGURES_DIR / "kinematics.png",
}

