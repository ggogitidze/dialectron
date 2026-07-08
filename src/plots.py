"""Figure generation for the dielectron resonance analysis."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from src.config import (
    CHARGE_COMPARISON_BINS,
    ETA_BINS,
    FULL_SPECTRUM_BINS,
    FULL_SPECTRUM_RANGE,
    LOW_MASS_BINS,
    LOW_MASS_RANGE,
    PHI_BINS,
    PLOT_DPI,
    PT_BINS,
    RESONANCE_MARKERS,
)
from src.fit import ZFitResult
from src.kinematics import MassValidationResult

sns.set_theme(style="whitegrid", context="talk")


def _annotate_resonances(ax: plt.Axes, y_position: float) -> None:
    """Draw vertical markers and labels for the main resonances."""
    x_min, x_max = ax.get_xlim()
    for label, mass in RESONANCE_MARKERS.items():
        if not (x_min <= mass <= x_max):
            continue
        ax.axvline(mass, color="0.45", linestyle="--", linewidth=1.0, alpha=0.8)
        ax.text(
            mass,
            y_position,
            label,
            rotation=90,
            va="bottom",
            ha="center",
            fontsize=9,
            color="0.25",
        )


def save_mass_validation_plot(
    validation: MassValidationResult,
    output_path: Path,
) -> None:
    """Save the recomputed-vs-provided mass validation figure."""
    fig, axes = plt.subplots(
        2,
        1,
        figsize=(10, 10),
        dpi=PLOT_DPI,
        gridspec_kw={"height_ratios": [3, 1]},
        sharex=True,
    )
    axes[0].scatter(
        validation.provided_mass,
        validation.computed_mass,
        s=8,
        alpha=0.18,
        color="#1f77b4",
        edgecolors="none",
        rasterized=True,
    )
    diagonal = np.array([validation.provided_mass.min(), validation.provided_mass.max()])
    axes[0].plot(diagonal, diagonal, color="#d62728", linestyle="--", linewidth=1.5)
    axes[0].set_ylabel("Recomputed mass [GeV]")
    axes[0].set_title("Recomputed vs provided invariant mass")
    axes[0].text(
        0.02,
        0.98,
        (
            f"Compared rows: {validation.compared_rows:,}\n"
            f"Max |dM| = {validation.max_abs_deviation:.4f} GeV\n"
            f"RMS(dM) = {validation.rms_deviation:.4f} GeV"
        ),
        transform=axes[0].transAxes,
        va="top",
        ha="left",
        bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "0.85"},
        fontsize=10,
    )

    axes[1].scatter(
        validation.provided_mass,
        validation.residuals,
        s=8,
        alpha=0.18,
        color="#ff7f0e",
        edgecolors="none",
        rasterized=True,
    )
    axes[1].axhline(0.0, color="black", linewidth=1.0, linestyle="--")
    axes[1].set_xlabel("Provided mass [GeV]")
    axes[1].set_ylabel("dM [GeV]")
    axes[1].set_xlim(FULL_SPECTRUM_RANGE)
    fig.tight_layout()
    fig.savefig(output_path, dpi=PLOT_DPI, bbox_inches="tight")
    plt.close(fig)


def save_mass_spectrum_full(
    masses: np.ndarray,
    output_path: Path,
) -> None:
    """Save the headline dielectron mass spectrum."""
    fig, ax = plt.subplots(figsize=(12, 7), dpi=PLOT_DPI)
    counts, _, _ = ax.hist(
        masses,
        bins=FULL_SPECTRUM_BINS,
        histtype="stepfilled",
        linewidth=1.5,
        color="#4c78a8",
        alpha=0.85,
    )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(FULL_SPECTRUM_RANGE)
    ax.set_xlabel("Invariant mass [GeV]")
    ax.set_ylabel("Events / bin")
    ax.set_title("Dielectron invariant-mass spectrum")
    _annotate_resonances(ax, y_position=max(counts) * 1.05)
    fig.tight_layout()
    fig.savefig(output_path, dpi=PLOT_DPI, bbox_inches="tight")
    plt.close(fig)


def save_low_mass_zoom(
    masses: np.ndarray,
    output_path: Path,
) -> None:
    """Save the low-mass resonance zoom figure."""
    fig, ax = plt.subplots(figsize=(10, 6), dpi=PLOT_DPI)
    counts, _, _ = ax.hist(
        masses,
        bins=LOW_MASS_BINS,
        histtype="step",
        linewidth=2.0,
        color="#59a14f",
    )
    ax.set_xlim(LOW_MASS_RANGE)
    ax.set_yscale("log")
    ax.set_xlabel("Invariant mass [GeV]")
    ax.set_ylabel("Events / bin")
    ax.set_title("Low-mass dielectron region (opposite-sign pairs)")
    _annotate_resonances(ax, y_position=max(counts) * 1.04)
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.12, top=0.93)
    fig.savefig(output_path, dpi=PLOT_DPI, bbox_inches="tight")
    plt.close(fig)


def save_charge_comparison_plot(
    opposite_sign_masses: np.ndarray,
    same_sign_masses: np.ndarray,
    output_path: Path,
) -> None:
    """Save the opposite-sign versus same-sign comparison figure."""
    fig, axes = plt.subplots(
        2,
        1,
        figsize=(12, 9),
        dpi=PLOT_DPI,
        sharex=True,
        sharey=True,
    )
    categories = [
        ("Opposite-sign pairs", opposite_sign_masses, "#1f77b4"),
        ("Same-sign pairs", same_sign_masses, "#e15759"),
    ]
    peak_height = 1.0
    for ax, (title, masses, color) in zip(axes, categories):
        counts, _, _ = ax.hist(
            masses,
            bins=CHARGE_COMPARISON_BINS,
            histtype="step",
            linewidth=2.0,
            color=color,
        )
        peak_height = max(peak_height, float(np.max(counts)))
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_ylabel("Events / bin")
        ax.set_title(title)
        ax.set_xlim(FULL_SPECTRUM_RANGE)
    for ax in axes:
        _annotate_resonances(ax, y_position=peak_height * 1.02)
    axes[-1].set_xlabel("Invariant mass [GeV]")
    fig.tight_layout()
    fig.savefig(output_path, dpi=PLOT_DPI, bbox_inches="tight")
    plt.close(fig)


def save_kinematics_plot(frame: pd.DataFrame, output_path: Path) -> None:
    """Save the single-electron kinematics figure."""
    fig, axes = plt.subplots(1, 3, figsize=(18, 5), dpi=PLOT_DPI)
    distributions = [
        ("pt", PT_BINS, "Transverse momentum [GeV]"),
        ("eta", ETA_BINS, "Pseudorapidity"),
        ("phi", PHI_BINS, "Azimuth [rad]"),
    ]
    for ax, (column_root, bins, xlabel) in zip(axes, distributions):
        ax.hist(
            frame[f"{column_root}1"].dropna(),
            bins=bins,
            histtype="step",
            linewidth=2.0,
            label="electron 1",
            color="#4c78a8",
        )
        ax.hist(
            frame[f"{column_root}2"].dropna(),
            bins=bins,
            histtype="step",
            linewidth=2.0,
            label="electron 2",
            color="#f28e2b",
        )
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Events / bin")
        ax.legend(frameon=False)
    axes[0].set_title("Electron kinematics")
    fig.tight_layout()
    fig.savefig(output_path, dpi=PLOT_DPI, bbox_inches="tight")
    plt.close(fig)


def save_z_fit_plot(result: ZFitResult, output_path: Path) -> None:
    """Save the Z-peak fit with a residual pull panel."""
    fig, axes = plt.subplots(
        2,
        1,
        figsize=(11, 9),
        dpi=PLOT_DPI,
        sharex=True,
        gridspec_kw={"height_ratios": [3, 1]},
    )
    axes[0].errorbar(
        result.fit_centers,
        result.fit_counts,
        yerr=result.fit_errors,
        fmt="o",
        color="#1f77b4",
        markersize=4,
        linewidth=1.0,
        label="Data (non-empty bins)",
    )
    axes[0].plot(result.fit_grid, result.fit_grid_model, color="#d62728", linewidth=2.0, label="Voigt + linear background")
    axes[0].plot(result.fit_grid, result.fit_grid_background, color="#7f7f7f", linewidth=1.5, linestyle="--", label="Background")
    axes[0].set_ylabel("Events / bin")
    axes[0].set_title("Z-peak fit (opposite-sign pairs)")
    axes[0].legend(frameon=False)
    axes[0].text(
        0.02,
        0.98,
        (
            f"Mass = {result.mass:.4f} +/- {result.mass_uncertainty:.4f} GeV\n"
            f"Natural width = {result.natural_width:.4f} +/- {result.natural_width_uncertainty:.4f} GeV\n"
            f"Detector resolution = {result.detector_resolution_sigma:.4f} +/- "
            f"{result.detector_resolution_sigma_uncertainty:.4f} GeV\n"
            f"chi2/ndf = {result.chi2:.2f} / {result.ndf} = {result.chi2_ndf:.3f}"
        ),
        transform=axes[0].transAxes,
        va="top",
        ha="left",
        bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "0.85"},
        fontsize=10,
    )

    axes[1].axhline(0.0, color="black", linewidth=1.0, linestyle="--")
    axes[1].scatter(result.fit_centers, result.fit_pulls, color="#4c78a8", s=24)
    axes[1].set_xlabel("Invariant mass [GeV]")
    axes[1].set_ylabel("(data-fit)/sigma")
    axes[1].set_xlim(result.fit_range)
    fig.tight_layout()
    fig.savefig(output_path, dpi=PLOT_DPI, bbox_inches="tight")
    plt.close(fig)
