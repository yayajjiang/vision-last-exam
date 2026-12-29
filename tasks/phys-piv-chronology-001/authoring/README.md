# Authoring Notes: `phys-piv-chronology-001`

## Provenance & Construction
- **Source:** Collaborative Framework for PIV Uncertainty Quantification Experimental Database (Neal, Sciacchitano, Smith & Scarano, 2014, http://piv.de/uncertainty/), distributed via [DingShizhe/PTV-Dataset](https://github.com/DingShizhe/PTV-Dataset) (`laminar_jet_with_tracer_particles_for_piv.mp4`, 10 kHz high-speed laser-sheet imaging, `~13.5 mm` field width).
- **Sanitization & randomization:** 14 consecutive grayscale frames (`frames 400..413`) are extracted with zero overlays, borders, or metadata. Frames `0` and `1` are anchored as `F00.png` and `F01.png`; the subsequent 12 consecutive frames (`t = 0.2 ms .. 1.3 ms`) are randomly permuted into `U01.png`..`U12.png`. Total asset size is `3.42 MiB`.

## Closed Solvability Proof (`verify_solvability.py`)
Running `python3 authoring/verify_solvability.py` on the final 14 PNGs under `environment/assets/frames/`:
- Computes 2D FFT normalized cross-correlation on the central jet-core window (`[200:520, 150:360]`) between `F00` and `F01`, measuring the physical advection vector `dx = +17 px/frame`, `dy = 0 px/frame` (`cc = 0.492`).
- Iteratively chains the highest-correlation unvisited frame whose displacement aligns with forward advection (`dx > 0`, `|dx - dx0| <= 10 px`).
- **Result:** `12 / 12` exact chronological recovery (`reward = 1`), with every lag-1 transition achieving `cc = 0.467..0.499` at `dx = +16..+17 px`, clearly separated from all non-adjacent frames.

## Anti-Shortcut Audits
- **Random-guess baseline:** `1 / 12! = 2.09e-9` (`<< 5%`).
- **Blind text-only baseline:** `0 / 12` (`reward = 0`); synthetic prompt example matches `0 / 12` positions.
- **Mean-brightness baseline:** Sorting `U01..U12` by mean pixel intensity yields `reward = 0`.
