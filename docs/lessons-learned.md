# Lessons learned

A running log of what has worked and what has not, across all parts. Add to it as each part goes through the loop. KCL language gotchas also live in [workflow.md](workflow.md#kcl-gotchas-found-so-far).

## Modelling

**Works**
- Keep every dimension as a named parameter at the top of `main.kcl`, grouped by measurements, fit, and design.
- A small helper function that returns a rounded-rectangle solid (fixed coordinates, no constraint solver) is quick and reliable for plates, pockets and skirts.
- Build snap features by subtracting stepped pockets from one solid. For the mesh clip, a full-size pocket plus a slightly smaller opening at the skirt tip makes the bead with no union at all.
- Cut patterns (hex mesh) by generating centres with `reduce`, filtering them with a `fits` function that respects rounded corners, then `map` to cutter solids and one `subtract`.

**Doesn't work**
- Unioning a ring that shares a face with a pocket wall: "The Zoo engine cannot handle this 3D union yet". Avoid the union, or overlap the bodies.
- `zoo kcl bounding-box` reported a box much bigger than the part (187 x 110 mm for a 156 x 91 mm part), probably because it counts hidden sketches or tool bodies. Check the real size from the exported STL instead.

## Fit and printing

- Print a slice of any critical fit before the whole part.
- For snap beads, use about half the available undercut depth so it holds without needing force.
- 0.3 to 0.6 mm clearance per side has been right for PETG slip fits so far.

## Mesh and airflow

- Hex holes about 5 mm across flats with 1.2 mm webs give about 66% open area. That stops small parts while keeping airflow. Open area is roughly (hole / (hole + web)) squared, so thin webs matter more than hole size.
- Keep webs at least 3 extrusion lines (1.2 mm at a 0.4 mm nozzle). Thinner webs print ragged.

## Workflow

- Look at every render. The CLI snapshot is the quickest check that the geometry is what was intended.
- HEIC photos are git-ignored. Commit JPEG copies re-saved without metadata, so no location data gets in.
