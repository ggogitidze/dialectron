# CMS Dielectron Resonance Analysis

End-to-end high-energy-physics data analysis in Python using CMS Open Data to reconstruct the dielectron invariant-mass spectrum and fit the Z-boson peak.

## Overview

This project rebuilds one of the classic collider-physics signatures directly from electron four-vectors. By recomputing the invariant mass of electron pairs event by event, the analysis reveals visible resonance peaks at the J/psi, psi(2S), the Upsilon family, and the Z boson.

The workflow is designed as a reproducible portfolio project rather than a one-off notebook. It loads the raw CSV, cleans the data, validates the invariant-mass reconstruction against the provided mass column, produces publication-style figures, and fits the Z peak with a Voigt profile plus linear background.

## Physics Motivation

In proton-proton collisions, unstable particles can decay into an electron-positron pair. If the decay products are reconstructed correctly, their invariant-mass distribution forms narrow peaks at the parent-particle masses.

This makes the dielectron spectrum a compact way to demonstrate:

- four-vector kinematics
- resonance reconstruction from detector-level data
- charge-based physics sanity checks
- statistical fitting of a standard candle used in detector calibration

## Dataset

- CERN Open Data record 304: https://opendata.cern.ch/record/304
  `TODO: paste exact DOI from the record-304 'Cite as' box`
- Kaggle mirror: https://www.kaggle.com/datasets/fedesoriano/cern-electron-collision-data
- File used by the pipeline: `data/dielectron.csv`
- Data license: CC0
- Code license: MIT

> This dataset is an education and outreach subset from CMS and is not suitable for a full physics analysis. CERN and CMS do not endorse derivative works built from these data.

Additional download instructions and column definitions are documented in [DATA.md](DATA.md).

## Project Objectives

1. Recompute the dielectron invariant mass from the raw electron four-vectors.
2. Validate the reconstruction against the provided `M` column.
3. Visualize the full resonance spectrum and key low-mass features.
4. Show that physical resonances appear primarily in opposite-sign electron pairs.
5. Fit the Z peak and compare the fitted mass and natural width against reference values.

## Tools And Libraries

- Python 3.10+
- NumPy
- pandas
- SciPy
- Matplotlib
- seaborn

## Analysis Workflow

### 1. Data Cleaning And Validation

- Strip whitespace from column names to handle the raw `px1 ` header quirk.
- Keep rows missing only the provided `M` column for the main analysis.
- Drop rows missing required four-vector or charge inputs.
- Recompute invariant mass from `(E, px, py, pz)` and compare it with the provided mass column.

### 2. Spectrum Reconstruction

- Build a full dielectron mass spectrum from roughly `2` to `110 GeV`.
- Use log scaling to make both the low-mass resonances and the Z peak visible in the same view.
- Produce a dedicated low-mass zoom for the J/psi, psi(2S), and Upsilon region.

### 3. Physics Sanity Check

- Split events into opposite-sign and same-sign electron pairs using `Q1 * Q2`.
- Show that real resonance structure is concentrated in opposite-sign pairs.

### 4. Z-Peak Fit

- Select the Z window and histogram the opposite-sign events.
- Fit the binned counts with a Voigt profile plus linear background.
- Use per-bin Poisson uncertainties `sqrt(N)` with `absolute_sigma=True`.
- Exclude empty bins from both the fit and the chi-square calculation.

## Chronological Analysis Walkthrough

<!-- RESULTS_START -->
### 1. Load, Clean, And Validate The Dataset

The pipeline loads `100,000` events from `dielectron.csv`. After cleaning, `100,000` rows remain available for the analysis, and `85` rows are missing only the provided `M` column.

The first checkpoint is to verify that the invariant mass reconstructed from the raw four-vectors matches the provided mass column. This confirms that the analysis is using the underlying physics quantities correctly rather than trusting the CSV blindly.

- Max |dM| between recomputed and provided mass: `0.1033 GeV`
- RMS(dM): `0.0024 GeV`

<img width="1468" height="1449" alt="computed_vs_provided_mass" src="https://github.com/user-attachments/assets/05cbf05a-0550-4411-a927-99c9359424b6" />



### 2. Reconstruct The Full Dielectron Mass Spectrum

With the kinematics validated, the next step is to histogram the recomputed dielectron mass across the full analysis range. On log-scaled axes, the spectrum reveals the expected resonance structure, from the low-mass charmonium and bottomonium states up to the Z boson.

<img width="1749" height="999" alt="mass_spectrum_full" src="https://github.com/user-attachments/assets/4dc34d1c-b8c7-47ff-9109-c9c5d99faa5a" />


### 3. Check The Charge Signature

A basic physics sanity check is to separate opposite-sign and same-sign electron pairs. Real dielectron resonances should appear primarily in opposite-sign pairs.

- Opposite-sign pairs: `57,053`
- Same-sign pairs: `42,947`

<img width="1749" height="1298" alt="opposite_vs_same_sign" src="https://github.com/user-attachments/assets/2b4e1cf7-20eb-42d7-8d90-f5baad934582" />



### 4. Zoom Into The Low-Mass Resonance Region

After the global spectrum is established, the analysis zooms into the `2-12 GeV` window to show the J/psi, psi(2S), and Upsilon resonances more clearly. This view complements the full spectrum by making the narrow low-mass structure easy to inspect.

<img width="1551" height="936" alt="jpsi_upsilon_region" src="https://github.com/user-attachments/assets/f577c7bd-42ee-405d-a4e9-578e11b2b0c5" />



### 5. Fit The Z Peak

The final statistical deliverable is a fit to the opposite-sign Z region using a Voigt profile plus linear background. The fit uses per-bin Poisson uncertainties, excludes empty bins from chi-square, and reports both the fitted peak position and width terms.

- Z mass: `90.7047 +/- 0.0640 GeV` (reference `91.1880 GeV`)
- Natural width (Lorentzian FWHM): `2.3230 +/- 0.6067 GeV` (reference `2.4952 GeV`)
- Detector resolution (Gaussian sigma): `2.5539 +/- 0.2067 GeV`
- Goodness of fit: `chi2/ndf = 174.84 / 94 = 1.860`
- Non-empty bins used in fit: `100`

<img width="1599" height="1298" alt="z_peak_fit" src="https://github.com/user-attachments/assets/44ae12ef-430d-4692-a7f5-eeb2faf97e50" />



### 6. Inspect The Single-Electron Kinematics

As a final cross-check, the pipeline also summarizes the reconstructed single-electron kinematics through the `pt`, `eta`, and `phi` distributions.

<img width="2649" height="699" alt="kinematics" src="https://github.com/user-attachments/assets/f50feb63-55d9-4e8e-ae30-4b491d538f48" />



<!-- RESULTS_END -->

## Repository Structure

```text
.
|- data/
|- figures/
|- outputs/
|- src/
|- tests/
|- DATA.md
|- LICENSE
|- README.md
`- requirements.txt
```

## How To Run

```bash
pip install -r requirements.txt
python -m src.main --data data/dielectron.csv
```

## Output Artifacts

- `figures/mass_spectrum_full.png`
- `figures/z_peak_fit.png`
- `figures/jpsi_upsilon_region.png`
- `figures/computed_vs_provided_mass.png`
- `figures/opposite_vs_same_sign.png`
- `figures/kinematics.png`
- `outputs/fit_results.json`

## References

- CERN Open Data record 304: https://opendata.cern.ch/record/304
- Particle Data Group: https://pdg.lbl.gov

## License

Code in this repository is released under the MIT License. The dataset remains CC0 as published by CERN Open Data.
