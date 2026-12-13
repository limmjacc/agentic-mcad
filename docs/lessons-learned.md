# Lessons learned

A running log of what has worked and what has not, across all parts. Add to it as each part goes through the loop. build123d patterns and gotchas also live in [reference/build123d-notes.md](../reference/build123d-notes.md).

## Modelling

**Works**
- Keep every dimension as a named parameter at the top of `part.py`, grouped by measurements, fit, and design.
- Build flat parts as 2D faces with all their holes, then extrude. Subtracting hundreds of hexes from a 2D face is fast; doing it in 3D is slow.
- Build snap features from slabs: a plain skirt ring up to the catch, then a lofted 45 deg slope, then a straight land.
- Cut patterns (hex mesh) by generating centres on a staggered grid and filtering them with a `fits` function that respects rounded corners and keep-out zones.
- Trace logos in image pixels and convert with a small `px(x, y)` function. Solve arc centres and radii so each arc meets the next segment tangentially, then check by overlaying the outline on the image before modelling.
- Draw a letter as one closed outline of lines and arcs, not a union of stems, discs and arches.
- Anything seen from the front face of a part printed face-down must be mirrored in X in the model.

**Doesn't work**
- A wire of lines and arcs where an arc misses its neighbour's end point by a few thousandths (from a rounded radius): "Edges are disconnected". Pin arcs to the exact end points.
- A custom plane with the wrong `z_dir`: local y comes out as -Z and the profile is upside down. Check the mapping (local y = z_dir x x_dir).

## Fit and printing

- Print a slice of any critical fit before the whole part.
- For snap beads, use about half the available undercut depth so it holds without needing force.
- Mesh clip v1: 0.4 mm side clearance, 0.2 mm depth clearance and a 1.2 mm bead into a 2.5 mm recess fitted first time and held securely.
- Flat inward ledges (snap beads) string when printed as overhangs, even at 1.2 mm. Give the underside a 45 deg slope instead (mesh clip v2; whether it still holds as well is not tested yet).
- 0.3 to 0.6 mm clearance per side has been right for PETG slip fits so far.

## Mesh and airflow

- Hex holes about 5 mm across flats with 1.2 mm webs give about 66% open area. That stops small parts while keeping airflow. Open area is roughly (hole / (hole + web)) squared, so thin webs matter more than hole size.
- Keep webs at least 3 extrusion lines (1.2 mm at a 0.4 mm nozzle). Thinner webs print ragged.
- Logo stencils through a mesh plate: closed shapes (like a frame ring) need tabs, or the centre falls out. 2 mm tabs at mid-sides work.

## Workflow

- Check critical profiles numerically (`slice_profile`) rather than trusting a render alone.
- Look at every render. The face image (`render_face`) is the clearest view of meshes and stencils.
- When porting or refactoring, prove the new version matches the old: same size, near-equal volume, and every old mesh vertex on the new surface (`surface_deviation`).
- HEIC photos are git-ignored. Commit JPEG copies re-saved without metadata, so no location data gets in.

## History: the Zoo Design Studio era

Both parts were first modelled in KCL with Zoo Design Studio and its CLI, then moved to build123d on 2026-12-12. Why:

- The Zoo API is metered. When the credits ran out, every run, render and export failed mid-design.
- The engine refused booleans where faces or edges coincided ("cannot handle this 3D union/subtraction yet"), so models needed 0.2 to 0.5 mm overlap workarounds. build123d handles these cases.
- `zoo kcl bounding-box` overstated part size (187 x 110 mm for a 156 x 91 mm part).
- The port was verified against Zoo's own exports: identical sizes and every Zoo vertex within 0.0001 mm of the build123d surface (see [pipeline.md](pipeline.md)).
