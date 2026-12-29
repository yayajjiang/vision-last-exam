# Authoring Notes: `forensics-breechface-match-001` (V2: Raw Unleveled + Partial-Arc)

## Provenance & Construction
- **Source:** [CSAFE-ISU/cartridgeCaseScans](https://github.com/CSAFE-ISU/cartridgeCaseScans) (`CC-BY-4.0`), derived from the NIST Ballistics Toolmark Research Database (NBTRD, Zheng et al., 2020) Fadul et al. (2011) study of 10 consecutively manufactured Ruger 9mm pistol slides scanned with a NanoFocus usurf optical confocal microscope (`3.125 um/px` native).
- **V2 Raw Metrology & Occlusion Design:** Uses the **raw unleveled** `fadulMasked` surface matrices (`Fadul 1-1` through `Fadul 10-2`), downsampled 2x to `6.25 um/px` on a `660x660` canvas, linearly quantized across each scan's `0.5–99.5` percentile height span (`~110–130 um` of macroscopic primer-cup curvature and stage tilt, `20–30x` larger than the `2–5 um` individual striations) into **16-bit grayscale PNGs** (`0` = masked). Reference (`R01..R10`) and query (`Q01..Q10`) IDs are independently permuted, rotated by uniform random angles in `[0, 360)` deg, shifted by `[-12, +12]` px on queries, and every query is occluded to a random `210 deg` partial-arc sector simulating incomplete crime-scene impressions. Total asset size: `5.32 MiB`.

## Closed Solvability Proof (`verify_solvability.py`)
Running `python3 authoring/verify_solvability.py` on the final 20 16-bit PNGs under `environment/assets/`:
1. Fits and subtracts a 2D quadratic surface (`1, x, y, x^2, xy, y^2`) over valid pixels (`z > 0`) to remove macroscopic stage tilt and primer-cup curvature, then clips confocal dropout outliers at `+/- 4 MAD`.
2. Applies normalized-convolution Gaussian bandpass filtering (`sigma_low = 1.0`, `sigma_bg = 6.0` at 3x downsample) with 3-pixel boundary erosion to isolate individual breech-face striations.
3. Computes masked rotational FFT cross-correlation across all `10 x 10` pairs (`4 deg` step, `>= 50%` overlap) and solves maximum-weight bipartite matching via the Hungarian algorithm.

- **Exact recovery:** `10 / 10` (`reward = 1`), with **10 / 10 strict per-query top-1 matches** (margins `+0.031` to `+0.139`).

| Query | GT Ref | True CCF | Best Non-Match CCF | Margin |
| :--- | :---: | ---: | ---: | ---: |
| `Q01` | `R03` | 0.928 | 0.801 | +0.127 |
| `Q02` | `R02` | 0.905 | 0.844 | +0.060 |
| `Q03` | `R09` | 0.930 | 0.842 | +0.088 |
| `Q04` | `R05` | 0.883 | 0.745 | +0.139 |
| `Q05` | `R01` | 0.915 | 0.864 | +0.051 |
| `Q06` | `R07` | 0.952 | 0.894 | +0.059 |
| `Q07` | `R08` | 0.884 | 0.849 | +0.034 |
| `Q08` | `R04` | 0.910 | 0.872 | +0.038 |
| `Q09` | `R10` | 0.941 | 0.869 | +0.072 |
| `Q10` | `R06` | 0.882 | 0.850 | +0.031 |

## Anti-Shortcut Audits
- **Random-guess baseline:** `1 / 10! = 2.76e-7` (`<< 5%`).
- **Blind text-only baseline:** `0 / 10` (`reward = 0`); synthetic prompt example shares `0 / 10` pairs with GT.
- **Naive unleveled `rfft2` baseline (without 2D quadratic leveling & bandpass):** `2 / 10` (`reward = 0`), confirming macroscopic bowl tilt completely defeats direct image correlation.
- **Mask-silhouette shortcut:** Eliminated by independent `210 deg` partial-sector query occlusion.
