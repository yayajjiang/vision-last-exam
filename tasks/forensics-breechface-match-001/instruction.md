# Forensic Breech-Face Confocal Striation Matching

You are given **20 optical confocal microscopy surface-topography scans** of fired 9mm cartridge case primer breech faces from **10 consecutively manufactured Ruger pistol slides** (two independent test firings per slide):

- **Reference scans (10 slides):** `/workspace/ref/R01.png` through `/workspace/ref/R10.png` (one cartridge case per slide).
- **Query scans (10 slides):** `/workspace/query/Q01.png` through `/workspace/query/Q10.png` (a second independent test firing from each of the same 10 slides, shuffled in unknown order).

## Scan Encoding

- Every image is a `600x600` 8-bit grayscale PNG (`6.25 µm/pixel` lateral sampling).
- Pixel value `0` denotes masked / invalid background pixels (outside the breech-face annulus or inside the firing-pin aperture).
- Valid breech-face pixels (`1` through `255`) linearly encode leveled, band-pass-filtered surface height `z` over `[-6.0, +6.0] µm` (with `128` near `0 µm`).
- Both reference and query scans have arbitrary planar rotations (`0°` to `360°`) and slight center translations (up to `±12 px`), and do not share a common orientation. Because the 10 slides were consecutively manufactured, macro-scale geometry and subclass machining marks are similar across slides; identification relies on sub-micrometer individual breech-face striations.

## Task

Determine the exact **1-to-1 bijection** matching each query scan (`"Q01"` through `"Q10"`) to the unique reference scan (`"R01"` through `"R10"`) fired from the **same pistol slide**.

## Output Format

Write a single JSON object to `/workspace/answer.json` mapping every query ID `"Q01"`..`"Q10"` to its matched reference ID `"R01"`..`"R10"`.

Example format (synthetic placeholder values only):

```json
{
  "Q01": "R07",
  "Q02": "R04",
  "Q03": "R01",
  "Q04": "R10",
  "Q05": "R06",
  "Q06": "R03",
  "Q07": "R02",
  "Q08": "R09",
  "Q09": "R05",
  "Q10": "R08"
}
```

## Grading Rule

Strict binary grading (`reward = 1` or `0`):
- `/workspace/answer.json` must be valid strict JSON (no duplicate keys, no `NaN`/`Infinity`, no extra or missing keys).
- The object must contain all 10 keys `"Q01"`..`"Q10"`, and the 10 string values must form a bijection onto `"R01"`..`"R10"`.
- `reward = 1` if and only if all 10 query-to-reference slide matches are exact; otherwise `reward = 0`.
