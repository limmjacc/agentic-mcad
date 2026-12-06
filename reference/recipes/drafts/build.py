import sys
D=sys.argv[1]; out=sys.argv[2]
def k(n): return "```kcl\n"+open(f"{D}/{n}").read().rstrip()+"\n```\n"
doc=f"""# KCL design recipes

Recipes for Zoo Design Studio 1.5.8, written for `@settings(defaultLengthUnit = mm, kclVersion = 3.0)` (what a new 1.5.8 project starts with). Each one is adapted from an official sample in `public/kcl-samples` at tag `v1.5.8`, which mostly declare `kclVersion = 2.0`. Every recipe below was run on 2026-12-05 with `zoo kcl lint` and executed with `zoo kcl bounding-box` and `zoo kcl snapshot` (zoo CLI 0.2.214), and the renders were checked by eye.

All recipes use sketch blocks plus `region()`. The older pipeline style (`startSketchOn |> startProfile |> line |> close |> extrude`) still runs under 3.0, but it is deprecated and the official samples no longer use it. There is a pipeline example at the end.

## Shared workflow

1. Declare parameters at the top as plain numbers (they take `defaultLengthUnit`).
2. Draw a `sketch(on = PLANE) {{ ... }}` with `var` initial guesses near the intended size.
3. Close the loop with `coincident`, set orientation with `horizontal` and `vertical`, then drive the size with `... == parameter` constraints. Anchor to `ORIGIN` once.
4. `region(segments = [s.a, s.b])` with two adjacent segments of the loop (or one circle).
5. `extrude`, `revolve`, etc. Tag caps with `tagEnd = $name` if you need them later.
6. `hide(sketch)` to clean up the view.

## 1. Parametric box or enclosure with shell

Adapted from `enclosure/main.kcl`. The sample rounds the vertical corners with `fillet` and then shells. Under 3.0 that exact sequence fails (see gotchas), so here the corner arcs are drawn in the sketch and the shell follows the extrude.

{k('01-box.kcl')}
Notes:

- `shell(faces = [openTop], ...)` removes the tagged face and leaves walls of `thickness`. `faces = [END]` also works.
- Measured with the CLI, the shelled box is 42.5 mm tall for `height = 40` and `wallThickness = 2.5`. This suggests the shell puts the floor thickness outside the original solid. Check the real dimensions in Design Studio before you rely on them.
- For a lid, the sample sketches on `faceOf(lidPlate, face = END)` to add a lip. See recipe 7.

## 2. Filleted L-bracket

Edges are named with edge-reference objects: the two faces that meet along the edge. A region's segment names become its wall face tags (`lRegion.tags.innerLeg`). Same technique as `mounting-plate/main.kcl` and `enclosure/main.kcl`.

{k('02-bracket.kcl')}
Notes:

- `symmetric = true` centres the extrusion on the sketch plane. `length` is the total width (measured: 30 mm for `length = 30`).
- A sketch on `XZ` extrudes along -Y. Use `symmetric = true` so you do not need to work out the sign.
- The inside radius plus the thickness equals the outside radius, which keeps the wall a constant thickness through the bend.

## 3. Holes: sketched through holes and the `hole::` module

Adapted from `mounting-plate/main.kcl` (a circle inside the outline) and `countersunk-plate/main.kcl` (`hole::hole`).

{k('03-holes.kcl')}
Notes:

- `cutAt` is a 2D position in the frame of the face you are cutting, not world XY. On a top cap of an XY sketch they happen to line up.
- `hole::hole` returns a new solid, so chain the calls. Use `hole::holes(..., cutsAt = [[x1, y1], [x2, y2]])` or `hole::holesLinear` for several holes.
- Parts: `holeBottom` = `hole::flat()` or `hole::drill(pointAngle = 118deg)`. `holeBody` = `hole::blind(depth, diameter)`. `holeType` = `hole::simple()`, `hole::counterbore(diameter, depth)`, `hole::countersink(diameter, angle)`.
- For a plain through hole, a circle inside the sketch outline is simplest.

## 4. Cantilever snap-fit hook

There is no snap-fit sample. This one is built only from the sketch, region, extrude and union techniques in the samples above. The beam is a side profile on XZ, with a lead-in ramp on top and a flat catch face underneath, and it is extruded symmetrically across Y.

{k('04-snap.kcl')}
Notes:

- Flex comes from `beamLength`, `beamThickness` and the material. The deflection the hook needs is about `hookDepth`. The strain numbers you get from that are estimates, so test a print before you trust them.
- You can round the root (the inside corner between the beam and the block) with `fillet(edges = [{{ sideFaces = [...] }}])` after the union, using face tags from both regions. Check that the edge reference resolves on the unioned body.
- `union([a, b])` takes an array. Shorthand: `hook + root`.

## 5. Revolved part

Adapted from `golf-tee/main.kcl`: a half profile on `YZ`, revolved about `Y`. Under 3.0 the angle needs a unit (`360deg`). The sample writes a bare `360`, which only worked through the old default angle unit.

{k('05-revolve.kcl')}
Notes:

- The profile must lie entirely on one side of the axis. If it does not, the engine reports `sketch profile must lie entirely on one side of the revolution axis`.
- The axis is in sketch coordinates (`X` or `Y`), or a segment such as `axis = teeProfile.axisEdge`.
- Leave out `angle` for a full 360deg.

## 6. Patterns

Patterned from `ball-bearing/main.kcl` (`patternCircular3d`) and `bench/main.kcl` (`patternLinear3d`).

{k('06-patterns.kcl')}
Notes:

- `instances` counts the original, so 6 means the original plus 5 copies.
- A pattern returns an array. Join it to the base with `union(concat([disc], items = pins))`.
- `axis` takes a named axis (`X`, `Z`) or a vector (`[0, 1, -0.05]` in the bench sample).
- For a custom spacing use `patternTransform(body, instances = n, transform = fn(@i) {{ return {{ translate = [i * 10, 0, 0] }} }})`.
- For identical copies placed by hand, use `clone(x) |> translate(x = ..., global = true)` (the enclosure sample does this for its corner pillars).

## 7. Sketching on a face

Adapted from `docs/kcl-lang/sketch-on-face.md` and `bottle/main.kcl`.

{k('07-face.kcl')}
Notes:

- `sketch(on = faceOf(body, face = tag))` followed by `extrude` merges into `body` by default. Add `method = NEW` to get a separate solid.
- `sketch(on = planeOf(body, face = tag))` always creates a separate solid. Use this when you want a tool body for `subtract`.
- A face can be a cap tag (`topCap`, `END`) or a wall from a region (`baseRegion.tags.line1`).
- On a face, the sketch's 2D axes follow that face's frame, not world XY. Check positions in the render.

## Pipeline style (deprecated, still runs in 3.0)

From the `startSketchOn` and `getOppositeEdge` doc pages. It ran with no errors under 3.0. `zoo kcl lint` warns `[Z0006] Prefer edges or edge specifiers over deprecated edge stdlib calls`.

{k('t/pipe.kcl')}
## Gotchas and common errors

| Symptom | Cause and fix |
|---|---|
| File behaves like old KCL, odd warnings | The file has no `kclVersion`, so it runs as 1.0. Add `@settings(defaultLengthUnit = mm, kclVersion = 3.0)` as the first line. |
| `Mixing KCL versions in a single program is not allowed` | Under 3.0, every imported file must declare the same `kclVersion` or none at all. |
| `Solid3dShellFace ... Detected cylindrical face but none of its edges are an arc` / `Invalid brep after shell operation` | A 3.0 behaviour change. `fillet` now runs right away, so extrude, then fillet the vertical corners, then shell fails (it ran fine under 2.0, where fillets were deferred). Put the corner radii in the sketch as tangent arcs (recipe 1), or shell first and fillet afterwards. `tangentChain = false` did not help. |
| Edge lookup error after a fillet or chamfer | In 3.0 fillets consume edges at once. Call `getOppositeEdge(...)` and the like before the fillet, and store the result in a variable. |
| Fillet spreads around a whole loop | In 3.0 `tangentChain` defaults to true. Pass `tangentChain = false`. |
| `value already defined: Cannot redefine 'w'` | Bindings are immutable. Pick a new name. |
| `Use of sketch var without initial value is experimental` | You wrote `var w` or `var (a + b)`. A `var` must be followed by a literal such as `var 10mm`. Drive the size with a constraint instead: `distance([...]) == w`. |
| `sketch profile must lie entirely on one side of the revolution axis` | The revolve profile crosses the axis. Move it, or pick another axis. |
| Bare angle like `90` misbehaves | `defaultAngleUnit` is gone in 3.0. Write `90deg`. |
| Wrong area extruded, or region error | `region(segments = [...])` traces counterclockwise from the first segment. Pass two adjacent segments of the loop you want, and add `direction = CW` if it picks the wrong side (the mounting-plate sample does this). |
| `requires one or more Solid ... found ImportedGeometry` | STEP or OBJ imports cannot be filleted, shelled or used in booleans. Rebuild the shape in KCL. |
| Boolean fails or leaves slivers | Coplanar booleans are not supported. Make cutting tools overshoot the faces they cut. |
| `10in * 25.4` gives `254in` | Arithmetic keeps units. Use `units::toMillimeters(10in)`. |
| Sketch not editable by clicking | Sketches inside a custom `fn` cannot be edited point-and-click. Keep them at the top level. |
| Unexpected merge when sketching on a face | `faceOf` plus `extrude` merges. Use `method = NEW` or `planeOf`. |
| `zoo kcl bounding-box` numbers look too big | The CLI bounding box is loose around curved faces (for example 181 mm for a 175 mm filleted box). Only trust it on flat faces. |
"""
open(out,'w').write(doc)
