# Python pipeline (cadpy)

`tools/cadpy` builds, exports and previews parts locally with [manifold3d](https://github.com/elalish/manifold), with no CAD engine or network. It started as a stand-in when the Zoo API ran out of credits, and the output was clean enough to print from directly.

Use it for 2.5D parts: flat profiles extruded between heights, which covers plates, guards, brackets and most clips. Use KCL for anything that needs lofts, sweeps, revolves or fillets on 3D edges.

## Setup

From the repo root:

```sh
python3 -m venv .venv
.venv/bin/pip install -r tools/requirements.txt
```

`.venv/` is git-ignored.

## How a part is built

1. Draw each layer as a 2D profile (`rounded_rect`, `circle`, `polygon`, `hex_grid`) and combine profiles with `+` and `-`. 2D booleans are fast and never hit the coincident-face problems the Zoo engine has.
2. Extrude each profile between two heights with `extrude(profile, z0, z1)` and union the slabs with `+`.
3. For a sloped inside wall (a snap bead's 45 deg underside), use `chamfer_steps`, which stacks 0.1 mm slabs. That is finer than a print layer, so it prints the same as a true slope.
4. `write_stl` writes a binary STL. The result is always a closed, manifold solid.

Keep the parameters in the same names as `main.kcl` so the two stay easy to compare. Each project that has a Python build keeps it in `build.py`, which writes its STL to `exports/` and its preview to `renders/`.

## Checks without an engine

| Check | Function | Use it for |
|---|---|---|
| Real size | `size(stl)` | Bed fit. More reliable than `zoo kcl bounding-box`. |
| Face render | `render_face(stl, png)` | A crisp 2D view of the front face, as seen from the bed side (mirrored). Good for meshes, stencils and logos. |
| Wall profile | `slice_profile(stl, x)` | Numbers for a cross-section, for example where a snap bead starts and how far it reaches. |
| Trace check | `overlay_trace(image, outlines, png)` | Draw a traced logo outline in red over the source image before modelling it. |

## Tracing a logo

1. Work in the image's own pixels. Read off key points: stem edges, the tops and bottoms of curves, where curves meet straight edges.
2. Solve each arc's centre and radius so it meets the next segment tangentially (for example: tangent to a stem edge, passing through a peak and a junction point).
3. Check with `overlay_trace` and adjust until the red line sits on the edge all the way round.
4. Convert with `image_to_model(scale, center, mirror_x=True)` when the logo is read from a face that prints on the bed.
5. Make the letter one closed polygon. Do not union separate stems, discs and arches.

## Example

`projects/fume-extractor-mesh-clip/build.py` is the reference build: a skirt with a snap bead, a hex mesh with a keep-out zone, and a traced logo stencil with tabs.

```sh
.venv/bin/python projects/fume-extractor-mesh-clip/build.py
```
