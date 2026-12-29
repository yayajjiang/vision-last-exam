# Raw Confocal Breech-Face Striation Matching Under Partial Occlusion

You are given **20 raw, unleveled 16-bit optical confocal microscopy surface-topography scans** of fired 9mm cartridge case primer breech faces from **10 consecutively manufactured Ruger pistol slides** (two independent test firings per slide):

- **Reference scans (10 slides):** `/workspace/ref/R01.png` through `/workspace/ref/R10.png` (full breech-face annulus, one cartridge case per slide).
- **Query scans (10 slides):** `/workspace/query/Q01.png` through `/workspace/query/Q10.png` (a second independent test firing from each of the same 10 slides, shuffled in unknown order, and partially occluded to a random `210°` angular sector simulating incomplete crime-scene impressions).

## Scan Encoding & Metrology Context

- Every image is a `660x660` **16-bit grayscale PNG** (`6.25 µm/pixel` lateral sampling; read with full 16-bit precision, e.g. `np.asarray(Image.open(...))` as `uint16`/`int32`).
- Pixel value `0` denotes masked / invalid background pixels (outside the breech-face annulus, inside the firing-pin aperture, or occluded outside the query sector).
- Valid pixels (`1` through `65535`) linearly encode **raw unleveled** confocal surface height across each scan's `0.5–99.5` percentile range (`~110–130 µm` full span).
- Because scans are **unleveled**, macroscopic primer-cup curvature and microscope stage tilt (`~100 µm`) are roughly `20–30x` larger than the individual breech-face machining striations (`~2–5 µm`). Both reference and query scans also have arbitrary planar rotations (`0°` to `360°`) and slight center shifts (`±12 px`), and consecutively manufactured slides share similar subclass geometry.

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
