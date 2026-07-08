# Data

Download `dielectron.csv` from one of these sources and place it at `data/dielectron.csv`:

- CERN Open Data record 304: https://opendata.cern.ch/record/304
  `TODO: paste exact DOI from the record-304 'Cite as' box`
- Kaggle mirror: https://www.kaggle.com/datasets/fedesoriano/cern-electron-collision-data

The file is not committed to the repository. The analysis code expects the dataset at:

```text
data/dielectron.csv
```

This dataset is a CC0-licensed education and outreach subset from CMS. It is explicitly not suitable for a full physics analysis, and neither CERN nor CMS endorses derivative works produced from it.

## Columns

| Column | Meaning |
| --- | --- |
| `Run` | Run number |
| `Event` | Event number |
| `E1`, `E2` | Electron total energy in GeV |
| `px1`, `py1`, `pz1`, `px2`, `py2`, `pz2` | Momentum components in GeV |
| `pt1`, `pt2` | Transverse momentum in GeV |
| `eta1`, `eta2` | Pseudorapidity |
| `phi1`, `phi2` | Azimuthal angle in radians |
| `Q1`, `Q2` | Electron charge (`-1` or `+1`) |
| `M` | Provided dielectron invariant mass in GeV |

## Notes

- The raw CSV header for the first x-momentum column may appear as `px1 ` with a trailing space. The loader strips whitespace from all column names.
- Rows missing only the provided `M` value are retained for the main analysis and excluded only from the mass-validation comparison.
- Rows missing any required four-vector or charge input are dropped before plotting and fitting.

