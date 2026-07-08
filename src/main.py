"""Pipeline entry point for the CMS dielectron resonance analysis."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.config import (
    FIGURE_PATHS,
    FIT_RESULTS_PATH,
    FIGURES_DIR,
    OUTPUTS_DIR,
    README_PATH,
    README_RESULTS_END,
    README_RESULTS_START,
    Z_FIT_BINS,
    Z_FIT_RANGE,
    Z_MASS_REFERENCE,
    Z_NATURAL_WIDTH_REFERENCE,
)
from src.fit import fit_z_peak
from src.kinematics import compute_invariant_mass, load_dielectron_data, validate_mass_column
from src.plots import (
    save_charge_comparison_plot,
    save_kinematics_plot,
    save_low_mass_zoom,
    save_mass_spectrum_full,
    save_mass_validation_plot,
    save_z_fit_plot,
)
from src.spectrum import split_masses_by_charge


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data",
        type=Path,
        required=True,
        help="Path to dielectron.csv",
    )
    return parser.parse_args()


def ensure_output_directories() -> None:
    """Ensure figure and JSON output directories exist."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)


def build_results_payload(
    dataset_summary: dict[str, int],
    validation_summary: dict[str, float | int],
    z_fit_summary: dict[str, float | int | list[float]],
) -> dict[str, object]:
    """Assemble the JSON results structure."""
    return {
        "dataset": dataset_summary,
        "mass_validation": validation_summary,
        "z_fit": z_fit_summary,
        "references": {
            "z_mass_reference": Z_MASS_REFERENCE,
            "z_natural_width_reference": Z_NATURAL_WIDTH_REFERENCE,
        },
    }


def save_fit_results(payload: dict[str, object]) -> None:
    """Persist fit results to JSON."""
    FIT_RESULTS_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def render_results_markdown(payload: dict[str, object]) -> str:
    """Render the README results block from the JSON payload."""
    dataset = payload["dataset"]
    validation = payload["mass_validation"]
    z_fit = payload["z_fit"]
    references = payload["references"]

    return (
        "### 1. Load, Clean, And Validate The Dataset\n\n"
        f"The pipeline loads `{dataset['total_rows']:,}` events from `dielectron.csv`. "
        f"After cleaning, `{dataset['analysis_rows']:,}` rows remain available for the analysis, "
        f"and `{dataset['missing_provided_mass_rows']:,}` rows are missing only the provided `M` column.\n\n"
        "The first checkpoint is to verify that the invariant mass reconstructed from the raw four-vectors "
        "matches the provided mass column. This confirms that the analysis is using the underlying physics "
        "quantities correctly rather than trusting the CSV blindly.\n\n"
        f"- Max |dM| between recomputed and provided mass: `{validation['max_abs_deviation']:.4f} GeV`\n"
        f"- RMS(dM): `{validation['rms_deviation']:.4f} GeV`\n\n"
        "**Validation figure placeholder**  \n"
        "[Insert figure here: `figures/computed_vs_provided_mass.png`]\n\n"
        "### 2. Reconstruct The Full Dielectron Mass Spectrum\n\n"
        "With the kinematics validated, the next step is to histogram the recomputed dielectron mass across "
        "the full analysis range. On log-scaled axes, the spectrum reveals the expected resonance structure, "
        "from the low-mass charmonium and bottomonium states up to the Z boson.\n\n"
        "**Full spectrum figure placeholder**  \n"
        "[Insert figure here: `figures/mass_spectrum_full.png`]\n\n"
        "### 3. Check The Charge Signature\n\n"
        "A basic physics sanity check is to separate opposite-sign and same-sign electron pairs. Real "
        "dielectron resonances should appear primarily in opposite-sign pairs.\n\n"
        f"- Opposite-sign pairs: `{dataset['opposite_sign_rows']:,}`\n"
        f"- Same-sign pairs: `{dataset['same_sign_rows']:,}`\n\n"
        "**Charge-split control figure placeholder**  \n"
        "[Insert figure here: `figures/opposite_vs_same_sign.png`]\n\n"
        "### 4. Zoom Into The Low-Mass Resonance Region\n\n"
        "After the global spectrum is established, the analysis zooms into the `2-12 GeV` window to show "
        "the J/psi, psi(2S), and Upsilon resonances more clearly. This view complements the full spectrum "
        "by making the narrow low-mass structure easy to inspect.\n\n"
        "**Low-mass resonance figure placeholder**  \n"
        "[Insert figure here: `figures/jpsi_upsilon_region.png`]\n\n"
        "### 5. Fit The Z Peak\n\n"
        "The final statistical deliverable is a fit to the opposite-sign Z region using a Voigt profile plus "
        "linear background. The fit uses per-bin Poisson uncertainties, excludes empty bins from chi-square, "
        "and reports both the fitted peak position and width terms.\n\n"
        f"- Z mass: `{z_fit['mass']:.4f} +/- {z_fit['mass_uncertainty']:.4f} GeV` "
        f"(reference `{references['z_mass_reference']:.4f} GeV`)\n"
        f"- Natural width (Lorentzian FWHM): "
        f"`{z_fit['natural_width']:.4f} +/- {z_fit['natural_width_uncertainty']:.4f} GeV` "
        f"(reference `{references['z_natural_width_reference']:.4f} GeV`)\n"
        f"- Detector resolution (Gaussian sigma): "
        f"`{z_fit['detector_resolution_sigma']:.4f} +/- "
        f"{z_fit['detector_resolution_sigma_uncertainty']:.4f} GeV`\n"
        f"- Goodness of fit: `chi2/ndf = {z_fit['chi2']:.2f} / {z_fit['ndf']} = {z_fit['chi2_ndf']:.3f}`\n"
        f"- Non-empty bins used in fit: `{z_fit['fitted_non_empty_bin_count']}`\n\n"
        "**Z-peak fit figure placeholder**  \n"
        "[Insert figure here: `figures/z_peak_fit.png`]\n\n"
        "### 6. Inspect The Single-Electron Kinematics\n\n"
        "As a final cross-check, the pipeline also summarizes the reconstructed single-electron kinematics "
        "through the `pt`, `eta`, and `phi` distributions.\n\n"
        "**Electron kinematics figure placeholder**  \n"
        "[Insert figure here: `figures/kinematics.png`]\n"
    )


def update_readme_results(payload: dict[str, object]) -> None:
    """Replace the README results placeholder with the latest fit summary."""
    readme_text = README_PATH.read_text(encoding="utf-8")
    if README_RESULTS_START not in readme_text or README_RESULTS_END not in readme_text:
        raise ValueError("README results markers are missing.")

    before, remainder = readme_text.split(README_RESULTS_START, maxsplit=1)
    _, after = remainder.split(README_RESULTS_END, maxsplit=1)
    results_block = render_results_markdown(payload)
    updated = (
        f"{before}{README_RESULTS_START}\n"
        f"{results_block}\n"
        f"{README_RESULTS_END}{after}"
    )
    README_PATH.write_text(updated, encoding="utf-8")


def print_summary(payload: dict[str, object]) -> None:
    """Print the analysis summary required by the CLI contract."""
    dataset = payload["dataset"]
    z_fit = payload["z_fit"]
    print(f"Rows used in analysis: {dataset['analysis_rows']:,} / {dataset['total_rows']:,}")
    print(f"Rows missing provided M: {dataset['missing_provided_mass_rows']:,}")
    print(
        "Z mass: "
        f"{z_fit['mass']:.4f} +/- {z_fit['mass_uncertainty']:.4f} GeV "
        f"(reference {Z_MASS_REFERENCE:.4f} GeV)"
    )
    print(
        "Natural width (Lorentzian FWHM): "
        f"{z_fit['natural_width']:.4f} +/- {z_fit['natural_width_uncertainty']:.4f} GeV "
        f"(reference {Z_NATURAL_WIDTH_REFERENCE:.4f} GeV)"
    )
    print(
        "Detector resolution (Gaussian sigma): "
        f"{z_fit['detector_resolution_sigma']:.4f} +/- "
        f"{z_fit['detector_resolution_sigma_uncertainty']:.4f} GeV"
    )
    print(
        f"chi2 / ndf: {z_fit['chi2']:.2f} / {z_fit['ndf']} = {z_fit['chi2_ndf']:.3f}"
    )


def main() -> None:
    """Execute the full analysis pipeline."""
    args = parse_args()
    if not args.data.exists():
        raise FileNotFoundError(f"Dataset not found: {args.data}")

    ensure_output_directories()
    frame, dataset_summary = load_dielectron_data(args.data)
    frame["mass_computed"] = compute_invariant_mass(frame)
    validation = validate_mass_column(frame["mass_computed"].to_numpy(), frame["M"])
    masses = split_masses_by_charge(frame)
    z_fit = fit_z_peak(
        masses=masses.opposite_sign_masses,
        fit_range=Z_FIT_RANGE,
        histogram_bins=Z_FIT_BINS,
    )

    save_mass_validation_plot(validation, FIGURE_PATHS["computed_vs_provided_mass"])
    save_mass_spectrum_full(masses.all_masses, FIGURE_PATHS["mass_spectrum_full"])
    save_low_mass_zoom(masses.opposite_sign_masses, FIGURE_PATHS["jpsi_upsilon_region"])
    save_charge_comparison_plot(
        masses.opposite_sign_masses,
        masses.same_sign_masses,
        FIGURE_PATHS["opposite_vs_same_sign"],
    )
    save_kinematics_plot(frame, FIGURE_PATHS["kinematics"])
    save_z_fit_plot(z_fit, FIGURE_PATHS["z_peak_fit"])

    payload = build_results_payload(
        dataset_summary=dataset_summary.to_dict(),
        validation_summary=validation.to_dict(),
        z_fit_summary=z_fit.to_dict(),
    )
    save_fit_results(payload)
    update_readme_results(payload)
    print_summary(payload)


if __name__ == "__main__":
    main()
