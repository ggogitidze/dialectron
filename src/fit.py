"""Z-peak fitting utilities."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import curve_fit
from scipy.special import voigt_profile

from src.config import Z_FIT_BINS, Z_FIT_RANGE


@dataclass(frozen=True)
class BinnedFitInputs:
    """Histogrammed inputs for the weighted Z-peak fit."""

    bin_edges: np.ndarray
    bin_centers: np.ndarray
    counts: np.ndarray
    bin_errors: np.ndarray
    fit_mask: np.ndarray
    fit_centers: np.ndarray
    fit_counts: np.ndarray
    fit_errors: np.ndarray
    bin_width: float

    @property
    def fitted_bin_count(self) -> int:
        """Return the number of non-empty bins used in the fit."""
        return int(self.fit_mask.sum())


@dataclass(frozen=True)
class ZFitResult:
    """Fit parameters, uncertainties, and plotting arrays for the Z region."""

    fit_range: tuple[float, float]
    histogram_bins: int
    event_count: int
    fitted_non_empty_bin_count: int
    mass: float
    mass_uncertainty: float
    natural_width: float
    natural_width_uncertainty: float
    detector_resolution_sigma: float
    detector_resolution_sigma_uncertainty: float
    chi2: float
    ndf: int
    chi2_ndf: float
    amplitude: float
    background_intercept: float
    background_slope: float
    bin_centers: np.ndarray
    counts: np.ndarray
    fit_centers: np.ndarray
    fit_counts: np.ndarray
    fit_errors: np.ndarray
    fit_model_counts: np.ndarray
    fit_pulls: np.ndarray
    fit_grid: np.ndarray
    fit_grid_model: np.ndarray
    fit_grid_background: np.ndarray

    def to_dict(self) -> dict[str, float | int | list[float]]:
        """Return a JSON-serializable view of the fit summary."""
        return {
            "fit_range": [float(self.fit_range[0]), float(self.fit_range[1])],
            "histogram_bins": self.histogram_bins,
            "event_count": self.event_count,
            "fitted_non_empty_bin_count": self.fitted_non_empty_bin_count,
            "mass": self.mass,
            "mass_uncertainty": self.mass_uncertainty,
            "natural_width": self.natural_width,
            "natural_width_uncertainty": self.natural_width_uncertainty,
            "detector_resolution_sigma": self.detector_resolution_sigma,
            "detector_resolution_sigma_uncertainty": self.detector_resolution_sigma_uncertainty,
            "chi2": self.chi2,
            "ndf": self.ndf,
            "chi2_ndf": self.chi2_ndf,
        }


def voigt_plus_linear_background(
    x: np.ndarray,
    amplitude: float,
    mean: float,
    sigma: float,
    gamma: float,
    background_intercept: float,
    background_slope: float,
    bin_width: float,
) -> np.ndarray:
    """Voigt signal plus linear background in histogram-count units."""
    signal = amplitude * voigt_profile(x - mean, sigma, gamma) * bin_width
    background = background_intercept + background_slope * x
    return signal + background


def build_binned_fit_inputs(
    masses: np.ndarray,
    fit_range: tuple[float, float] = Z_FIT_RANGE,
    histogram_bins: int = Z_FIT_BINS,
) -> BinnedFitInputs:
    """Histogram the Z window and keep only non-empty bins for the fit."""
    in_range = masses[(masses >= fit_range[0]) & (masses <= fit_range[1])]
    counts, bin_edges = np.histogram(in_range, bins=histogram_bins, range=fit_range)
    counts = counts.astype(float)
    bin_centers = 0.5 * (bin_edges[:-1] + bin_edges[1:])
    bin_errors = np.sqrt(counts)
    fit_mask = counts > 0.0
    return BinnedFitInputs(
        bin_edges=bin_edges,
        bin_centers=bin_centers,
        counts=counts,
        bin_errors=bin_errors,
        fit_mask=fit_mask,
        fit_centers=bin_centers[fit_mask],
        fit_counts=counts[fit_mask],
        fit_errors=bin_errors[fit_mask],
        bin_width=float(bin_edges[1] - bin_edges[0]),
    )


def compute_weighted_chi2(
    observed: np.ndarray,
    expected: np.ndarray,
    bin_errors: np.ndarray,
    n_parameters: int,
) -> tuple[float, int, float]:
    """Compute chi-square statistics on non-empty weighted bins."""
    chi2 = float(np.sum(((observed - expected) / bin_errors) ** 2))
    ndf = int(observed.size - n_parameters)
    if ndf <= 0:
        raise ValueError("Non-positive number of degrees of freedom in chi-square.")
    return chi2, ndf, chi2 / ndf


def fit_z_peak(
    masses: np.ndarray,
    fit_range: tuple[float, float] = Z_FIT_RANGE,
    histogram_bins: int = Z_FIT_BINS,
) -> ZFitResult:
    """Fit the Z-peak with a Voigt profile plus linear background."""
    histogram = build_binned_fit_inputs(
        masses=masses,
        fit_range=fit_range,
        histogram_bins=histogram_bins,
    )
    if histogram.fitted_bin_count <= 6:
        raise ValueError("Not enough non-empty bins to perform the Z fit.")

    def model(
        x: np.ndarray,
        amplitude: float,
        mean: float,
        sigma: float,
        gamma: float,
        intercept: float,
        slope: float,
    ) -> np.ndarray:
        return voigt_plus_linear_background(
            x=x,
            amplitude=amplitude,
            mean=mean,
            sigma=sigma,
            gamma=gamma,
            background_intercept=intercept,
            background_slope=slope,
            bin_width=histogram.bin_width,
        )

    initial_parameters = [
        float(histogram.fit_counts.sum() * 0.65),
        91.0,
        2.0,
        1.2,
        float(np.percentile(histogram.fit_counts, 15)),
        -0.25,
    ]
    lower_bounds = [0.0, 88.0, 0.05, 0.05, 0.0, -10.0]
    upper_bounds = [np.inf, 94.0, 6.0, 6.0, np.inf, 10.0]

    popt, pcov = curve_fit(
        model,
        histogram.fit_centers,
        histogram.fit_counts,
        p0=initial_parameters,
        sigma=histogram.fit_errors,
        absolute_sigma=True,
        bounds=(lower_bounds, upper_bounds),
        maxfev=100_000,
    )
    parameter_uncertainties = np.sqrt(np.diag(pcov))

    fit_model_counts = model(histogram.fit_centers, *popt)
    chi2, ndf, chi2_ndf = compute_weighted_chi2(
        observed=histogram.fit_counts,
        expected=fit_model_counts,
        bin_errors=histogram.fit_errors,
        n_parameters=len(popt),
    )

    fit_grid = np.linspace(fit_range[0], fit_range[1], 800)
    fit_grid_model = model(fit_grid, *popt)
    fit_grid_background = popt[4] + popt[5] * fit_grid
    fit_pulls = (histogram.fit_counts - fit_model_counts) / histogram.fit_errors

    return ZFitResult(
        fit_range=fit_range,
        histogram_bins=histogram_bins,
        event_count=int(histogram.counts.sum()),
        fitted_non_empty_bin_count=histogram.fitted_bin_count,
        mass=float(popt[1]),
        mass_uncertainty=float(parameter_uncertainties[1]),
        natural_width=float(2.0 * popt[3]),
        natural_width_uncertainty=float(2.0 * parameter_uncertainties[3]),
        detector_resolution_sigma=float(popt[2]),
        detector_resolution_sigma_uncertainty=float(parameter_uncertainties[2]),
        chi2=chi2,
        ndf=ndf,
        chi2_ndf=chi2_ndf,
        amplitude=float(popt[0]),
        background_intercept=float(popt[4]),
        background_slope=float(popt[5]),
        bin_centers=histogram.bin_centers,
        counts=histogram.counts,
        fit_centers=histogram.fit_centers,
        fit_counts=histogram.fit_counts,
        fit_errors=histogram.fit_errors,
        fit_model_counts=fit_model_counts,
        fit_pulls=fit_pulls,
        fit_grid=fit_grid,
        fit_grid_model=fit_grid_model,
        fit_grid_background=fit_grid_background,
    )
