# Fume Extractor Mesh Clip

A snap-on mesh guard for the rectangular intake hood of a bench solder fume extractor. It keeps loose wire offcuts, solder blobs and small parts from getting sucked in, while letting fumes through.

![Mesh guard, front face](renders/mesh-guard-front.png)

## How it fits

The hood mouth has a rolled rim that flares out. Just behind the rim, the outer wall steps in by about 2.5 mm. The guard is a flat plate with a short skirt that slides over the rim. At the tip of the skirt, a 1.2 mm inward bead springs into that recess and holds the guard on.

## Measurements

| Item | Value | Status |
|---|---|---|
| Rim outer length | 152.24 mm | measured (calipers, "ish") |
| Rim outer width | 87.29 mm | measured (calipers, "ish") |
| Rim corner radius | 12.8 mm | measured, approximate (first read 13.5) |
| Rim thickness (how far the wall steps in behind the rim) | 2.5 mm | measured (calipers, horizontal) |
| Rim height (front face to where the wall steps in) | 2.0 mm | measured (calipers, vertical) |

Photos are in `photos/` (location data removed).

## Design

| Parameter | Value | Why |
|---|---|---|
| Fit clearance | 0.4 mm per side | slides over the rim without forcing |
| Skirt wall | 1.6 mm | 4 perimeters at 0.4 mm, enough to flex for the snap |
| Bead | 1.2 mm deep, 0.2 mm behind the rim, 45 deg catch face, 0.4 mm land | about half of the 2.5 mm recess. The 45 deg underside prints without support (v1 had a flat ledge that strung). |
| Plate | 2 mm | stiff enough across 150 mm with the mesh cut out |
| Mesh | hex holes 5.2 mm across flats, 1.2 mm webs | about 66% open area. Fine enough to stop offcuts and screws, open enough not to choke airflow. 1.2 mm webs print as 3 clean lines at 0.4 mm. |

Overall part: 156.24 x 91.29 x 5.8 mm (checked from the exported STL).

## Emblem

A 30 mm logo badge sits in the middle of the mesh. The frame, the n and the dot are cut right through the plate as a stencil, so the badge still passes air. Four 2 mm tabs bridge the frame so the centre island stays attached. The n is traced from a 900 px logo image (points in pixels, converted in `main.kcl`), including the left stem rising above the arch and the notch where the arch leaves it. The logo is mirrored in the model because the front face prints on the bed.

## Python build

`build.py` builds the same part with the repo's Python pipeline (`tools/cadpy`, see [docs/python-pipeline.md](../../docs/python-pipeline.md)), writes `exports/mesh-guard.stl` and renders `renders/mesh-guard-front.png`. `main.kcl` is still the source of truth; keep the parameters in `build.py` in sync. The only difference is that the 45 deg bead slope is built from 0.1 mm steps.

```
.venv/bin/python projects/fume-extractor-mesh-clip/build.py
```

## Printing

- PETG, plate face down, no supports. The bead's underside is a 45 deg slope, so it needs no support.
- Export: `exports/mesh-guard.stl`.

## Status and next steps

## Test log

| Version | Result |
|---|---|
| v1 | Fit spot on: slid over the rim, snapped on and held securely. The flat 1.2 mm bead ledge strung where it overhangs and needed trimming. |
| v2 | Bead underside changed to a 45 deg slope; fit dimensions unchanged. |
| v3 | Logo stencil with tabs in the centre of the mesh. STL from `build.py`; the KCL version has not been run through the Zoo engine yet (no API credits). Not printed yet. |
