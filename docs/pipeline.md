# Pipeline

How a part goes from `part.py` to a print file, and how it gets checked. Everything runs locally.

## Setup

From the repo root:

```sh
python3.12 -m venv .venv
.venv/bin/pip install -r tools/requirements.txt
```

`.venv/` is git-ignored. Use Python 3.12: build123d depends on the OpenCascade kernel (`cadquery-ocp`), which has no wheels for newer Pythons yet.

## Tools

| Tool | Role |
|---|---|
| [build123d](https://build123d.readthedocs.io) | The CAD library. Sketches, extrusions, lofts, sweeps, revolves, fillets, booleans, on a real B-rep kernel. Exports STEP and STL. |
| `tools/cadpy` | This repo's helpers: export with a summary line, mesh comparison, renders and numeric checks. |
| [manifold3d](https://github.com/elalish/manifold) | Fast mesh booleans. Used by `cadpy` for comparing meshes, and by `cadpy.geometry` for quick 2.5D experiments. |

## Anatomy of a part script

```python
# parameters: measurements, fit, design (named, at the top)
rimLength = 152.24
fitClearance = 0.4
...

def build():
    # 2D profiles, then extrude / loft / sweep, then booleans
    return part

if __name__ == "__main__":
    stl = export_part(build(), os.path.join(HERE, "exports", "mesh-guard"))
    render_view(stl, os.path.join(HERE, "renders", "mesh-guard-iso.png"))
```

`export_part` writes `.stl` and `.step` and prints one line: size, volume and solid count. A solid count above 1 usually means a feature failed to join.

See `projects/fume-extractor-mesh-clip/part.py` for a full example: a skirt with a 45 deg snap bead (a loft), a hex mesh with a keep-out zone, and a traced logo stencil with tabs.

## Checks

| Check | Function | Use it for |
|---|---|---|
| Size and volume | printed by `export_part` | Bed fit and material. |
| Shaded render | `render_view(stl, png, view)` | Overall shape. Views: iso, front, top, bottom, right. |
| Face image | `render_face(stl, png)` | A crisp 2D view of the face that prints on the bed (mirrored, as you will see it). Best for meshes, stencils and logos. |
| Cross-section | `slice_profile(stl, x)` | Numbers for a wall profile, for example where a snap bead starts and how far it reaches. |
| Trace overlay | `overlay_trace(image, outlines, png)` | A traced logo outline drawn in red over the source image, before modelling it. |
| Compare | `compare(stl_a, stl_b)` | Two versions of a part: sizes, volumes and the volume of material that differs. |
| Surface deviation | `surface_deviation(part, stl)` | How far an STL's vertices sit from a build123d part's exact surface. About zero means the same geometry. |

## Tracing a logo

1. Work in the image's own pixels. Read off key points: stem edges, the tops and bottoms of curves, where curves meet straight edges.
2. Solve each arc's centre and radius so it meets the next segment tangentially (for example: tangent to a stem edge, passing through a peak and a junction point).
3. Check with `overlay_trace` and adjust until the red line sits on the edge all the way round.
4. Build the outline as one closed wire of lines and arcs. Pin each arc to the exact end points of its neighbours, or the wire will not close.
5. Mirror in X if the logo is read from a face that prints on the bed.

## Verification against the old Zoo models

Both parts were first modelled in KCL in Zoo Design Studio, then ported here. The ports were checked against the STLs Zoo exported:

| Part | Size | Volume | Surface deviation |
|---|---|---|---|
| Phone tray | identical to 0.001 mm | 0.02% apart | every Zoo vertex within 0.0001 mm of the build123d surface |
| Clip test | identical | 0.03% apart | within 0.0001 mm |
| Mesh guard v2 | identical | 0.14% apart | within 0.0001 mm, except the 0.3 mm groove that was a workaround for a Zoo engine bug. The port builds the intended bead without it. |

The small volume differences are tessellation: Zoo's meshes use fewer, larger triangles on curves.
