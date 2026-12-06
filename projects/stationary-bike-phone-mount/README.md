# Stationary Bike Phone Mount

A clip-on phone tray for the U-shaped centre loop of a stationary bike. It lies flat in the plane of the loop, snaps onto the two straight legs, and has a lip at the low end so the phone cannot slide toward the rider. Sized for an iPhone 15 Pro Max in a slim case.

![Iso render](renders/phone-tray-iso.png)

## Files

| Path | What it is |
|---|---|
| `main.kcl` | The tray model. All dimensions are named parameters at the top. |
| `clip-test.kcl` | A 10 mm slice of one clip for checking fit before a full print. Its clip numbers must match `main.kcl`. |
| `exports/phone-tray.stl` | Current tray export (mm). |
| `exports/clip-test.stl` | Current clip slice export (mm). |
| `renders/` | Snapshots from the zoo CLI. |
| `photos/` | Measurement sketches and photos of the bike (JPEG, location data removed). |
| `project.toml`, `thumbnail.png` | Managed by Design Studio. |

## Bike measurements

All measured by hand with calipers and a ruler (verified by the user unless noted).

| Feature | Value |
|---|---|
| Straight leg diameter | 25 mm (the bends narrow to about 23 mm) |
| Inside gap at the welds | 140 mm |
| Inside gap where the bend starts | 137 mm |
| Straight leg length before the bend | 67 mm |
| Weld build-up at the base | 2 to 3 mm, rounded |
| Clamp plate | 5 mm bent steel, 60 mm wide, 4 bolts, 38.7 mm from each leg |
| Loop tilt | rises away from the rider, roughly 20 to 30 degrees (estimated from IMG_1262) |

The model assumes the legs taper evenly between the two gap measurements and places each clip on the leg centreline at the clip's midpoint (about 82 mm from centre).

## Phone

iPhone 15 Pro Max, 159.9 x 76.7 x 8.25 mm, plus a slim Spigen case. Modelled as 163 x 79 x 11 mm.

## Clip fit tests

| Version | Clearance | Result |
|---|---|---|
| v1 | 0.6 mm | Good fit, slight play |
| v2 | 0.3 mm | Snug, not too tight, grips well. Adopted. |

Other clip values: 3.5 mm wall, 21.5 mm opening, 30 mm long.

## Printing

- Material: black PETG, about 92 cm3 (roughly 115 g).
- Orientation: stand it on the lip end. Every feature is then a vertical extrusion, so no supports are needed and the clips flex within the layers.
- Add a 5 to 8 mm brim. The part is about 156 mm tall on a narrow footprint.
- Print the clip slice the same way (upright on its 10 mm face). It cannot lie flat because the clip arc sits higher than the tray strip.

## Regenerating exports

```sh
zoo kcl export --output-format stl main.kcl exports && mv exports/output.stl exports/phone-tray.stl
zoo kcl export --output-format stl clip-test.kcl exports && mv exports/output.stl exports/clip-test.stl
zoo kcl snapshot main.kcl renders/phone-tray-iso.png --angle iso
```

## Modelling notes

- The Zoo engine refuses to union solids whose faces are coplanar and touching. The tray starts 2 mm inside the lip and the lip sits 0.5 mm above the tray bottom to avoid this.
- Hex cutouts point along Y (the print direction) so none of them needs bridging.

## Print history

| Version | Result |
|---|---|
| v1 tray (3 mm hex webs, 5 mm rim) | Fit the bike perfectly. The print failed partway because the thin hex webs were too weak. |
| v2 tray (6 mm hex webs, 8 mm rim) | Current export. 36 hexes, about 92 cm3. Printed and fitted: worked flawlessly. |
