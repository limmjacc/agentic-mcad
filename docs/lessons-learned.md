# Lessons learned

A running log of what has worked and what has not, across all parts. Add to it as each part goes through the loop. KCL language gotchas also live in [workflow.md](workflow.md#kcl-gotchas-found-so-far).

## Modelling

**Works**
- Keep every dimension as a named parameter at the top of `main.kcl`, grouped by measurements, fit, and design.
- A small helper function that returns a rounded-rectangle solid (fixed coordinates, no constraint solver) is quick and reliable for plates, pockets and skirts.
- Build snap features by subtracting stepped pockets from one solid. For the mesh clip, a full-size pocket plus a slightly smaller opening at the skirt tip makes the bead with no union at all.
- Cut patterns (hex mesh) by generating centres with `reduce`, filtering them with a `fits` function that respects rounded corners, then `map` to cutter solids and one `subtract`.
- `loft` between two rounded-rectangle regions works well for 45 deg chamfers on inside walls.

- Trace logos in image pixels and convert with a small `P(px, py)` function. Solve arc centres and radii so each arc meets the next segment tangentially, then check by overlaying the outline on the image (matplotlib) before modelling.
- Draw a letter as one closed outline (lines and arcs) instead of unioning stems, discs and arches. Overlapping pieces broke later subtracts.
- Anything seen from the front face of a part printed face-down must be mirrored in X in the model.

**Doesn't work**
- Unioning a ring that shares a face with a pocket wall: "The Zoo engine cannot handle this 3D union yet". Avoid the union, or overlap the bodies.
- Subtracting several cutters fails ("cannot handle this 3D subtraction yet") when they meet exactly along an edge, such as a loft whose end outline matches a pocket's outline. Make each cutter run 0.2 to 0.3 mm past the others so they overlap instead of touching.
- `zoo kcl bounding-box` reported a box much bigger than the part (187 x 110 mm for a 156 x 91 mm part), probably because it counts hidden sketches or tool bodies. Check the real size from the exported STL instead.

## Fit and printing

- Print a slice of any critical fit before the whole part.
- For snap beads, use about half the available undercut depth so it holds without needing force.
- Mesh clip v1: 0.4 mm side clearance, 0.2 mm depth clearance and a 1.2 mm bead into a 2.5 mm recess fitted first time and held securely.
- Flat inward ledges (snap beads) string when printed as overhangs, even at 1.2 mm. Give the underside a 45 deg slope instead (mesh clip v2; whether it still holds as well is not tested yet).
- 0.3 to 0.6 mm clearance per side has been right for PETG slip fits so far.

## Mesh and airflow

- Logo stencils through a mesh plate: closed shapes (like a frame ring) need tabs, or the centre falls out. 2 mm tabs at mid-sides work.

- Hex holes about 5 mm across flats with 1.2 mm webs give about 66% open area. That stops small parts while keeping airflow. Open area is roughly (hole / (hole + web)) squared, so thin webs matter more than hole size.
- Keep webs at least 3 extrusion lines (1.2 mm at a 0.4 mm nozzle). Thinner webs print ragged.

## Workflow

- The Zoo API is metered. When credits run out, every run, snapshot and export fails. The Python pipeline (`tools/cadpy`) rebuilds 2.5D parts locally, and its STL and face render came out crisp enough to print from directly.
- Doing the booleans in 2D (manifold3d CrossSection) and only then extruding avoids every coincident-face error the engine raised in 3D.

- Check critical profiles by slicing the exported STL (a short numpy script) rather than trusting the render alone.
- Look at every render. The CLI snapshot is the quickest check that the geometry is what was intended.
- HEIC photos are git-ignored. Commit JPEG copies re-saved without metadata, so no location data gets in.
