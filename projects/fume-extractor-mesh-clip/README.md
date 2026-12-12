# Fume Extractor Mesh Clip

A snap-on mesh guard for the rectangular intake hood of a bench solder fume extractor. It keeps loose wire offcuts, solder blobs and small parts from getting sucked in, while letting fumes through.

![Mesh guard render](renders/mesh-guard-iso.png)

## How it fits

The hood mouth has a rolled rim that flares out. Just behind the rim, the outer wall steps in by about 2 mm. The guard is a flat plate with a short skirt that slides over the rim. At the tip of the skirt, a 1 mm inward bead springs into that recess and holds the guard on.

## Measurements

| Item | Value | Status |
|---|---|---|
| Rim outer length | 152.24 mm | measured (calipers, "ish") |
| Rim outer width | 87.29 mm | measured (calipers, "ish") |
| Rim corner radius | 12.8 mm | measured, approximate (first read 13.5) |
| Step in behind the rim | 2 mm | measured, approximate |
| Rim depth (front of rim to the start of the step) | 3.5 mm | **estimate, needs measuring** |

Photos are in `photos/` (location data removed).

## Design

| Parameter | Value | Why |
|---|---|---|
| Fit clearance | 0.4 mm per side | slides over the rim without forcing |
| Skirt wall | 1.6 mm | 4 perimeters at 0.4 mm, enough to flex for the snap |
| Bead | 1.0 mm deep, 1.2 mm tall | half of the 2 mm recess, so it snaps without fighting |
| Plate | 2 mm | stiff enough across 150 mm with the mesh cut out |
| Mesh | hex holes 5.2 mm across flats, 1.2 mm webs | about 66% open area. Fine enough to stop offcuts and screws, open enough not to choke airflow. 1.2 mm webs print as 3 clean lines at 0.4 mm. |

Overall part: 156.24 x 91.29 x 6.7 mm (checked from the exported STL).

## Printing

- PETG, plate face down, no supports. The bead is a 1 mm overhang and prints fine as a short bridge-free ledge.
- Export: `exports/mesh-guard.stl`.

## Status and next steps

- v1 modelled, not printed yet.
- Measure the rim depth (front edge of the rim to where the wall steps in) and update `rimDepth`.
- Print a test slice of one corner first if the fit is uncertain.
