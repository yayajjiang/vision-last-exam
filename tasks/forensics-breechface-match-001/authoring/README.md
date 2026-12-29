# Authoring Notes: `forensics-breechface-match-001`

## Provenance & Construction
- **Source:** [CSAFE-ISU/cartridgeCaseScans](https://github.com/CSAFE-ISU/cartridgeCaseScans) (`CC-BY-4.0`), derived from the NIST Ballistics Toolmark Research Database (NBTRD, Zheng et al., 2020) Fadul et al. (2011) study of 10 consecutively manufactured Ruger 9mm pistol slides scanned with a NanoFocus usurf optical confocal microscope (`6.25 um/px`).
- **Sanitization & randomization:** All 20 pre-processed breech-face `.x3p` surface matrices (`Fadul 1-1` through `Fadul 10-2`) are independently permuted into `R01..R10` (firing `-1`) and `Q01..Q10` (firing `-2`), rotated by independent uniform random angles in `[0, 360)` deg, shifted by independent uniform random center offsets in `[-12, +12]` px on queries, linearly quantized over `[-6.0, +6.0]` um into `600x600` 8-bit grayscale PNGs (`0` = masked/no-data, `1..255` = valid surface height), and stripped of all XML/EXIF metadata.

## Closed Solvability Proof (`verify_solvability.py`)
Running `python3 authoring/verify_solvability.py` on the final 20 PNGs under `environment/assets/` computes masked rotational normalized cross-correlation (FFT-accelerated, `2x` downsampled, `4 deg` angular grid, `>= 35%` overlap constraint) across all `10 x 10` pairs and solves the maximum-weight bipartite matching via the Hungarian algorithm:

- **Exact recovery:** `10 / 10` (`reward = 1`)
- **Complete separation:** Minimum true-match CCF = `0.523` (`Q01 -> R03`), maximum non-match CCF across all 90 non-matching pairs = `0.351`, minimum per-query top-1 margin = `+0.173` (range `+0.173` to `+0.512`).

| Query | GT Ref | True CCF | Best Non-Match CCF | Margin |
| :--- | :---: | ---: | ---: | ---: |
| `Q01` | `R03` | 0.523 | 0.350 | +0.173 |
| `Q02` | `R02` | 0.619 | 0.338 | +0.281 |
| `Q03` | `R09` | 0.648 | 0.320 | +0.328 |
| `Q04` | `R05` | 0.753 | 0.293 | +0.460 |
| `Q05` | `R01` | 0.802 | 0.291 | +0.512 |
| `Q06` | `R07` | 0.689 | 0.328 | +0.361 |
| `Q07` | `R08` | 0.711 | 0.351 | +0.360 |
| `Q08` | `R04` | 0.594 | 0.331 | +0.263 |
| `Q09` | `R10` | 0.813 | 0.332 | +0.482 |
| `Q10` | `R06` | 0.667 | 0.324 | +0.344 |

## Anti-Shortcut Audits
- **Random-guess baseline:** `1 / 10! = 2.76e-7` (`<< 5%`).
- **Blind text-only baseline:** `0 / 10` (`reward = 0`); synthetic prompt example shares `0 / 10` pairs with GT.
- **Mask-only baseline:** Matching solely by valid-mask pixel area recovers `2 / 10` (`reward = 0`); matching solely by rotational mask-silhouette IoU recovers `4 / 10` (`reward = 0`), confirming that macro-scale aperture geometry alone cannot solve the task.
