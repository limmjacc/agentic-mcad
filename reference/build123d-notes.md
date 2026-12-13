# build123d notes

The patterns and gotchas used in this repo, checked against build123d 0.14. The full docs are at https://build123d.readthedocs.io.

## Style

Parts here use the algebra style: build shapes as values and combine them with operators. It reads like a recipe and is easy to diff.

```python
from build123d import Box, Circle, Plane, Pos, RectangleRounded, extrude

plate = RectangleRounded(150, 90, 12)        # 2D face on XY, centred
plate = plate - Pos(20, 0) * Circle(5)        # 2D boolean
part = extrude(plate, amount=2)               # 3D solid, z 0 to 2
part += Pos(0, 0, 2) * Box(10, 10, 5)         # union
```

| Operator | Meaning |
|---|---|
| `a + b`, `a - b`, `a & b` | union, subtract, intersect (2D or 3D) |
| `Pos(x, y, z) * shape` | move |
| `Rot(x, y, z) * shape` | rotate (degrees) |
| `Plane.XY.offset(z) * face` | place a 2D face on a plane |
| `shape.mirror(Plane.YZ)` | mirror in X |

## Recipes

**Rounded rectangle:** `RectangleRounded(width, height, radius)`. Width and height are full sizes, not half sizes.

**Polygon from points:** `Polygon(*points, align=None)`. Without `align=None` it re-centres the points.

**Closed outline of lines and arcs:**

```python
edges = [Line(a, b), ThreePointArc(b, mid, c), Line(c, a)]
face = make_face(Wire(edges, sequenced=True))
```

Every edge must start exactly where the last one ended. Arcs defined by centre and radius can miss by a few thousandths when the radius is rounded, and the wire then fails with "Edges are disconnected". Pin arcs to the exact end points (`ThreePointArc(start, mid, end)`).

**Arc by centre and angles:** `CenterArc(center, radius, start_angle, arc_size)`, angles in degrees, counterclockwise. `edge @ 0` and `edge @ 1` give its start and end points.

**Profile on a vertical plane:** make the face on XY, then place it with a custom plane.

```python
# Local x to world X, local y to world Z. Extrusion runs along z_dir (-Y).
plane = Plane(origin=(x, y_end, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
solid = extrude(plane * face, amount=length)
```

Check the mapping: local y is z_dir crossed with x_dir. With `z_dir=(0, 1, 0)` local y points to -Z, which flips the profile upside down.

**45 deg inside chamfer (a snap bead):** loft between two outlines, then subtract.

```python
slope = loft([Plane.XY.offset(z) * inner, Plane.XY.offset(z + d) * inner_minus_d])
ring = extrude(Plane.XY.offset(z) * outer, amount=d) - slope
```

**Many holes:** subtract them from the 2D face before extruding. It is much faster than subtracting hundreds of 3D solids.

## Exporting

`export_stl(part, path, tolerance=0.005, angular_tolerance=0.05)` and `export_step(part, path)`. `tools/cadpy/export.py` wraps both and prints a summary.

## Gotchas

- Python 3.12. The kernel package has no wheels for 3.13 and newer yet.
- `bounding_box().size` and `volume` are exact (from the B-rep), so trust them over mesh measurements.
- Unlike the Zoo engine, booleans with coincident faces work, so there is no need for overlap workarounds.
