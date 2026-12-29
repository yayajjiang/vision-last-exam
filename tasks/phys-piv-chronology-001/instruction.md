# High-Speed 10 kHz PIV Tracer-Particle Chronology Reconstruction

You are given **14 consecutive high-speed laser-sheet Particle Image Velocimetry (PIV) frames** (`512x720` 8-bit grayscale PNGs) recorded at `10 kHz` (`0.1 ms` per frame; field of view width `~13.5 mm`) of a real laboratory laminar jet seeded with dense microscopic tracer particles exhibiting Kelvin-Helmholtz shear instabilities:

- **Anchored initial frames:**
  - `/workspace/frames/F00.png` (`t = 0.0 ms`, frame 0)
  - `/workspace/frames/F01.png` (`t = 0.1 ms`, frame 1 — fixes the physical flow direction and inter-frame advection rate)
- **Shuffled subsequent frames (12 consecutive frames, `t = 0.2 ms` through `1.3 ms`):**
  - `/workspace/frames/U01.png` through `/workspace/frames/U12.png`, randomly permuted in unknown chronological order.

## Task

Recover the **exact chronological order** of the 12 shuffled frames (`"U01"` through `"U12"`) from `t = 0.2 ms` (immediately following `F01.png`) through `t = 1.3 ms`.

## Output Format

Write a single JSON array of 12 strings to `/workspace/answer.json`, listing the frame IDs in chronological order from earliest (`t = 0.2 ms`) to latest (`t = 1.3 ms`).

Example format (synthetic placeholder order only):

```json
["U07", "U04", "U11", "U01", "U12", "U02", "U09", "U06", "U08", "U03", "U10", "U05"]
```

## Grading Rule

Strict binary grading (`reward = 1` or `0`):
- `/workspace/answer.json` must be valid strict JSON (no `NaN`/`Infinity`, root must be a JSON array of exactly 12 strings).
- The array must be a permutation of `"U01"`..`"U12"` (no duplicates, no missing or extra IDs).
- `reward = 1` if and only if all 12 chronological positions match the ground-truth 10 kHz camera sequence exactly; otherwise `reward = 0`.
