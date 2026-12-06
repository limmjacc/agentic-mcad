# KCL design recipes

Recipes for Zoo Design Studio 1.5.8, written for `@settings(defaultLengthUnit = mm, kclVersion = 3.0)` (what a new 1.5.8 project starts with). Each one is adapted from an official sample in `public/kcl-samples` at tag `v1.5.8`, which mostly declare `kclVersion = 2.0`. Every recipe below was run on 2026-12-05 with `zoo kcl lint` and executed with `zoo kcl bounding-box` and `zoo kcl snapshot` (zoo CLI 0.2.214), and the renders were checked by eye.

All recipes use sketch blocks plus `region()`. The older pipeline style (`startSketchOn |> startProfile |> line |> close |> extrude`) still runs under 3.0, but it is deprecated and the official samples no longer use it. There is a pipeline example at the end.

## Shared workflow

1. Declare parameters at the top as plain numbers (they take `defaultLengthUnit`).
2. Draw a `sketch(on = PLANE) { ... }` with `var` initial guesses near the intended size.
3. Close the loop with `coincident`, set orientation with `horizontal` and `vertical`, then drive the size with `... == parameter` constraints. Anchor to `ORIGIN` once.
4. `region(segments = [s.a, s.b])` with two adjacent segments of the loop (or one circle).
5. `extrude`, `revolve`, etc. Tag caps with `tagEnd = $name` if you need them later.
6. `hide(sketch)` to clean up the view.

## 1. Parametric box or enclosure with shell

Adapted from `enclosure/main.kcl`. The sample rounds the vertical corners with `fillet` and then shells. Under 3.0 that exact sequence fails (see gotchas), so here the corner arcs are drawn in the sketch and the shell follows the extrude.

```kcl
@settings(defaultLengthUnit = mm, kclVersion = 3.0)

length = 120
width = 80
height = 40
wallThickness = 2.5
cornerRadius = 8

// Rounded rectangle centered on the origin. Corner arcs are drawn in the
// sketch so the shell sees clean cylindrical walls.
outline = sketch(on = XY) {
  bottom = line(start = [var -32mm, var -60mm], end = [var 32mm, var -60mm])
  brArc = arc(start = [var 32mm, var -60mm], end = [var 40mm, var -52mm], center = [var 32mm, var -52mm])
  right = line(start = [var 40mm, var -52mm], end = [var 40mm, var 52mm])
  trArc = arc(start = [var 40mm, var 52mm], end = [var 32mm, var 60mm], center = [var 32mm, var 52mm])
  top = line(start = [var 32mm, var 60mm], end = [var -32mm, var 60mm])
  tlArc = arc(start = [var -32mm, var 60mm], end = [var -40mm, var 52mm], center = [var -32mm, var 52mm])
  left = line(start = [var -40mm, var 52mm], end = [var -40mm, var -52mm])
  blArc = arc(start = [var -40mm, var -52mm], end = [var -32mm, var -60mm], center = [var -32mm, var -52mm])

  coincident([bottom.end, brArc.start])
  coincident([brArc.end, right.start])
  coincident([right.end, trArc.start])
  coincident([trArc.end, top.start])
  coincident([top.end, tlArc.start])
  coincident([tlArc.end, left.start])
  coincident([left.end, blArc.start])
  coincident([blArc.end, bottom.start])
  tangent([bottom, brArc])
  tangent([brArc, right])
  tangent([right, trArc])
  tangent([trArc, top])
  tangent([top, tlArc])
  tangent([tlArc, left])
  tangent([left, blArc])
  tangent([blArc, bottom])
  horizontal(bottom)
  horizontal(top)
  vertical(left)
  vertical(right)
  equalRadius([brArc, trArc, tlArc, blArc])
  radius(brArc) == cornerRadius
  horizontalDistance([left.start, right.start]) == width
  verticalDistance([bottom.start, top.start]) == length
  horizontalDistance([ORIGIN, right.start]) == width / 2
  verticalDistance([ORIGIN, top.start]) == length / 2
}

outlineRegion = region(segments = [outline.bottom, outline.brArc])
hide(outline)

// Solid block, then shell with the top face removed.
box = extrude(outlineRegion, length = height, tagEnd = $openTop)
  |> shell(faces = [openTop], thickness = wallThickness)
```

Notes:

- `shell(faces = [openTop], ...)` removes the tagged face and leaves walls of `thickness`. `faces = [END]` also works.
- Measured with the CLI, the shelled box is 42.5 mm tall for `height = 40` and `wallThickness = 2.5`. This suggests the shell puts the floor thickness outside the original solid. Check the real dimensions in Design Studio before you rely on them.
- For a lid, the sample sketches on `faceOf(lidPlate, face = END)` to add a lip. See recipe 7.

## 2. Filleted L-bracket

Edges are named with edge-reference objects: the two faces that meet along the edge. A region's segment names become its wall face tags (`lRegion.tags.innerLeg`). Same technique as `mounting-plate/main.kcl` and `enclosure/main.kcl`.

```kcl
@settings(defaultLengthUnit = mm, kclVersion = 3.0)

legLength = 40
thickness = 5
bracketWidth = 30
bendRadius = 4

lProfile = sketch(on = XZ) {
  bottom = line(start = [var 0mm, var 0mm], end = [var 40mm, var 0mm])
  tipEnd = line(start = [var 40mm, var 0mm], end = [var 40mm, var 5mm])
  innerFoot = line(start = [var 40mm, var 5mm], end = [var 5mm, var 5mm])
  innerLeg = line(start = [var 5mm, var 5mm], end = [var 5mm, var 40mm])
  topEnd = line(start = [var 5mm, var 40mm], end = [var 0mm, var 40mm])
  back = line(start = [var 0mm, var 40mm], end = [var 0mm, var 0mm])
  coincident([bottom.end, tipEnd.start])
  coincident([tipEnd.end, innerFoot.start])
  coincident([innerFoot.end, innerLeg.start])
  coincident([innerLeg.end, topEnd.start])
  coincident([topEnd.end, back.start])
  coincident([back.end, bottom.start])
  coincident([bottom.start, ORIGIN])
  horizontal(bottom)
  vertical(tipEnd)
  horizontal(innerFoot)
  vertical(innerLeg)
  horizontal(topEnd)
  vertical(back)
  horizontalDistance([bottom.start, bottom.end]) == legLength
  verticalDistance([back.end, back.start]) == legLength
  verticalDistance([tipEnd.start, tipEnd.end]) == thickness
  horizontalDistance([topEnd.end, topEnd.start]) == thickness
}

lRegion = region(segments = [lProfile.bottom, lProfile.tipEnd])
hide(lProfile)
bracket = extrude(lRegion, length = bracketWidth, symmetric = true)
  |> fillet(
       radius = bendRadius,
       edges = [{ sideFaces = [lRegion.tags.innerFoot, lRegion.tags.innerLeg] }],
     )
  |> fillet(
       radius = bendRadius + thickness,
       edges = [{ sideFaces = [lRegion.tags.bottom, lRegion.tags.back] }],
     )
```

Notes:

- `symmetric = true` centres the extrusion on the sketch plane. `length` is the total width (measured: 30 mm for `length = 30`).
- A sketch on `XZ` extrudes along -Y. Use `symmetric = true` so you do not need to work out the sign.
- The inside radius plus the thickness equals the outside radius, which keeps the wall a constant thickness through the bend.

## 3. Holes: sketched through holes and the `hole::` module

Adapted from `mounting-plate/main.kcl` (a circle inside the outline) and `countersunk-plate/main.kcl` (`hole::hole`).

```kcl
@settings(defaultLengthUnit = mm, kclVersion = 3.0)

plateLength = 60
plateWidth = 30
plateThickness = 6
boltDiameter = 5
holeSpacing = 40

plateSketch = sketch(on = XY) {
  bottom = line(start = [var -30mm, var -15mm], end = [var 30mm, var -15mm])
  right = line(start = [var 30mm, var -15mm], end = [var 30mm, var 15mm])
  top = line(start = [var 30mm, var 15mm], end = [var -30mm, var 15mm])
  left = line(start = [var -30mm, var 15mm], end = [var -30mm, var -15mm])
  coincident([bottom.end, right.start])
  coincident([right.end, top.start])
  coincident([top.end, left.start])
  coincident([left.end, bottom.start])
  horizontal(bottom)
  vertical(right)
  horizontal(top)
  vertical(left)
  horizontalDistance([bottom.start, bottom.end]) == plateLength
  verticalDistance([right.start, right.end]) == plateWidth
  horizontalDistance([ORIGIN, bottom.start]) == -plateLength / 2
  verticalDistance([ORIGIN, bottom.start]) == -plateWidth / 2

  // A circle inside the outline becomes a through hole when extruded.
  centerHole = circle(start = [var 4mm, var 0mm], center = [var 0mm, var 0mm])
  coincident([centerHole.center, ORIGIN])
  radius(centerHole) == 4mm
}

plateRegion = region(segments = [plateSketch.bottom, plateSketch.right])
hide(plateSketch)
plateBody = extrude(plateRegion, length = plateThickness, tagEnd = $topFace)

// Countersunk hole, then a counterbored hole, using the hole module.
withCountersink = hole::hole(
  plateBody,
  face = topFace,
  cutAt = [holeSpacing / 2, 0],
  holeBottom = hole::flat(),
  holeBody = hole::blind(depth = plateThickness, diameter = boltDiameter),
  holeType = hole::countersink(angle = 90deg, diameter = boltDiameter * 2),
)
plate = hole::hole(
  withCountersink,
  face = topFace,
  cutAt = [-holeSpacing / 2, 0],
  holeBottom = hole::flat(),
  holeBody = hole::blind(depth = plateThickness, diameter = boltDiameter),
  holeType = hole::counterbore(diameter = 9, depth = 3),
)
```

Notes:

- `cutAt` is a 2D position in the frame of the face you are cutting, not world XY. On a top cap of an XY sketch they happen to line up.
- `hole::hole` returns a new solid, so chain the calls. Use `hole::holes(..., cutsAt = [[x1, y1], [x2, y2]])` or `hole::holesLinear` for several holes.
- Parts: `holeBottom` = `hole::flat()` or `hole::drill(pointAngle = 118deg)`. `holeBody` = `hole::blind(depth, diameter)`. `holeType` = `hole::simple()`, `hole::counterbore(diameter, depth)`, `hole::countersink(diameter, angle)`.
- For a plain through hole, a circle inside the sketch outline is simplest.

## 4. Cantilever snap-fit hook

There is no snap-fit sample. This one is built only from the sketch, region, extrude and union techniques in the samples above. The beam is a side profile on XZ, with a lead-in ramp on top and a flat catch face underneath, and it is extruded symmetrically across Y.

```kcl
@settings(defaultLengthUnit = mm, kclVersion = 3.0)

// Cantilever snap hook, side profile drawn on XZ, extruded across Y.
beamLength = 20
beamThickness = 2
hookDepth = 1.5
hookLength = 4
clipWidth = 8
baseHeight = 4

hookProfile = sketch(on = XZ) {
  base = line(start = [var 0mm, var 0mm], end = [var 2mm, var 0mm])
  outerBeam = line(start = [var 2mm, var 0mm], end = [var 2mm, var 24mm])
  catchFace = line(start = [var 2mm, var 24mm], end = [var 3.5mm, var 24mm])
  leadIn = line(start = [var 3.5mm, var 24mm], end = [var 2mm, var 28mm])
  hookTop = line(start = [var 2mm, var 28mm], end = [var 0mm, var 28mm])
  innerBeam = line(start = [var 0mm, var 28mm], end = [var 0mm, var 0mm])
  coincident([base.end, outerBeam.start])
  coincident([outerBeam.end, catchFace.start])
  coincident([catchFace.end, leadIn.start])
  coincident([leadIn.end, hookTop.start])
  coincident([hookTop.end, innerBeam.start])
  coincident([innerBeam.end, base.start])
  coincident([base.start, ORIGIN])
  horizontal(base)
  vertical(outerBeam)
  horizontal(catchFace)
  horizontal(hookTop)
  vertical(innerBeam)
  horizontalDistance([base.start, base.end]) == beamThickness
  verticalDistance([outerBeam.start, outerBeam.end]) == beamLength + baseHeight
  horizontalDistance([catchFace.start, catchFace.end]) == hookDepth
  verticalDistance([leadIn.start, leadIn.end]) == hookLength
  horizontalDistance([hookTop.end, hookTop.start]) == beamThickness
}

hookRegion = region(segments = [hookProfile.base, hookProfile.outerBeam])
hide(hookProfile)
hook = extrude(hookRegion, length = clipWidth, symmetric = true)

// Root block the beam grows out of, with a fillet at the root to cut stress.
rootSketch = sketch(on = XZ) {
  a = line(start = [var -6mm, var 0mm], end = [var 0mm, var 0mm])
  b = line(start = [var 0mm, var 0mm], end = [var 0mm, var 4mm])
  c = line(start = [var 0mm, var 4mm], end = [var -6mm, var 4mm])
  d = line(start = [var -6mm, var 4mm], end = [var -6mm, var 0mm])
  coincident([a.end, b.start])
  coincident([b.end, c.start])
  coincident([c.end, d.start])
  coincident([d.end, a.start])
  coincident([a.end, ORIGIN])
  horizontal(a)
  vertical(b)
  horizontal(c)
  vertical(d)
  horizontalDistance([a.start, a.end]) == 6mm
  verticalDistance([b.start, b.end]) == baseHeight
}
rootRegion = region(segments = [rootSketch.a, rootSketch.b])
hide(rootSketch)
root = extrude(rootRegion, length = clipWidth, symmetric = true)

clip = union([hook, root])
```

Notes:

- Flex comes from `beamLength`, `beamThickness` and the material. The deflection the hook needs is about `hookDepth`. The strain numbers you get from that are estimates, so test a print before you trust them.
- You can round the root (the inside corner between the beam and the block) with `fillet(edges = [{ sideFaces = [...] }])` after the union, using face tags from both regions. Check that the edge reference resolves on the unioned body.
- `union([a, b])` takes an array. Shorthand: `hook + root`.

## 5. Revolved part

Adapted from `golf-tee/main.kcl`: a half profile on `YZ`, revolved about `Y`. Under 3.0 the angle needs a unit (`360deg`). The sample writes a bare `360`, which only worked through the old default angle unit.

```kcl
@settings(defaultLengthUnit = mm, kclVersion = 3.0)

teeHeight = 70
tipHeight = 10
cupHeight = 14.6
cupDepth = 2
shaftDiameter = 4.5
cupDiameter = 14.6
shaftRadius = shaftDiameter / 2
cupOuterRadius = cupDiameter / 2

teeProfile = sketch(on = YZ) {
  tipEdge = line(start = [var 0mm, var 0mm], end = [var 2.25mm, var 10mm])
  coincident([tipEdge.start, ORIGIN])
  shaftEdge = line(start = [var 2.25mm, var 10mm], end = [var 2.25mm, var 55.4mm])
  coincident([tipEdge.end, shaftEdge.start])
  flareEdge = line(start = [var 2.25mm, var 55.4mm], end = [var 7.3mm, var 70mm])
  coincident([shaftEdge.end, flareEdge.start])
  cupLipArc = arc(start = [var 0mm, var 68mm], end = [var 7.3mm, var 70mm], center = [var 0mm, var 82.32mm])
  coincident([cupLipArc.end, flareEdge.end])
  axisEdge = line(start = [var 0mm, var 68mm], end = [var 0mm, var 0mm])
  coincident([axisEdge.start, cupLipArc.start])
  coincident([axisEdge.end, tipEdge.start])
  cupDepthGuide = line(start = [var 0mm, var 68mm], end = [var 0mm, var 82.32mm], construction = true)
  coincident([cupDepthGuide.start, axisEdge.start])
  coincident([cupDepthGuide.end, cupLipArc.center])
  vertical(axisEdge)
  vertical(shaftEdge)
  vertical(cupDepthGuide)
  verticalDistance([axisEdge.end, cupLipArc.end]) == teeHeight
  verticalDistance([tipEdge.start, tipEdge.end]) == tipHeight
  verticalDistance([flareEdge.start, flareEdge.end]) == cupHeight
  verticalDistance([cupDepthGuide.start, cupLipArc.end]) == cupDepth
  horizontalDistance([axisEdge.end, shaftEdge.start]) == shaftRadius
  horizontalDistance([cupDepthGuide.start, cupLipArc.end]) == cupOuterRadius
}

teeRegion = region(segments = [teeProfile.tipEdge])
hide(teeProfile)
golfTee = revolve(teeRegion, axis = Y, angle = 360deg)
```

Notes:

- The profile must lie entirely on one side of the axis. If it does not, the engine reports `sketch profile must lie entirely on one side of the revolution axis`.
- The axis is in sketch coordinates (`X` or `Y`), or a segment such as `axis = teeProfile.axisEdge`.
- Leave out `angle` for a full 360deg.

## 6. Patterns

Patterned from `ball-bearing/main.kcl` (`patternCircular3d`) and `bench/main.kcl` (`patternLinear3d`).

```kcl
@settings(defaultLengthUnit = mm, kclVersion = 3.0)

discSketch = sketch(on = XY) {
  rim = circle(start = [var 30mm, var 0mm], center = [var 0mm, var 0mm])
  coincident([rim.center, ORIGIN])
  radius(rim) == 30mm
}
disc = extrude(region(segments = [discSketch.rim]), length = 4)
hide(discSketch)

pinSketch = sketch(on = XY) {
  pin = circle(start = [var 24mm, var 0mm], center = [var 22mm, var 0mm])
  horizontalDistance([ORIGIN, pin.center]) == 22mm
  verticalDistance([ORIGIN, pin.center]) == 0mm
  radius(pin) == 2mm
}
pin = extrude(region(segments = [pinSketch.pin]), length = 10)
hide(pinSketch)

// Circular pattern: 6 total, including the original.
pins = patternCircular3d(pin, instances = 6, axis = Z, center = [0, 0, 0])
wheel = union(concat([disc], items = pins))

// Linear pattern of a separate post, 4 copies 15 mm apart along X.
postSketch = sketch(on = XY) {
  p = circle(start = [var 52mm, var 0mm], center = [var 50mm, var 0mm])
  horizontalDistance([ORIGIN, p.center]) == 50mm
  verticalDistance([ORIGIN, p.center]) == 0mm
  radius(p) == 2mm
}
post = extrude(region(segments = [postSketch.p]), length = 8)
hide(postSketch)
posts = patternLinear3d(post, instances = 4, distance = 15, axis = X)
```

Notes:

- `instances` counts the original, so 6 means the original plus 5 copies.
- A pattern returns an array. Join it to the base with `union(concat([disc], items = pins))`.
- `axis` takes a named axis (`X`, `Z`) or a vector (`[0, 1, -0.05]` in the bench sample).
- For a custom spacing use `patternTransform(body, instances = n, transform = fn(@i) { return { translate = [i * 10, 0, 0] } })`.
- For identical copies placed by hand, use `clone(x) |> translate(x = ..., global = true)` (the enclosure sample does this for its corner pillars).

## 7. Sketching on a face

Adapted from `docs/kcl-lang/sketch-on-face.md` and `bottle/main.kcl`.

```kcl
@settings(defaultLengthUnit = mm, kclVersion = 3.0)

baseSketch = sketch(on = XY) {
  line1 = line(start = [var 0mm, var 0mm], end = [var 40mm, var 0mm])
  line2 = line(start = [var 40mm, var 0mm], end = [var 40mm, var 40mm])
  line3 = line(start = [var 40mm, var 40mm], end = [var 0mm, var 40mm])
  line4 = line(start = [var 0mm, var 40mm], end = [var 0mm, var 0mm])
  coincident([line1.end, line2.start])
  coincident([line2.end, line3.start])
  coincident([line3.end, line4.start])
  coincident([line4.end, line1.start])
  coincident([line1.start, ORIGIN])
  horizontal(line1)
  vertical(line2)
  horizontal(line3)
  vertical(line4)
  distance([line1.start, line1.end]) == 40mm
  distance([line2.start, line2.end]) == 40mm
}
baseRegion = region(segments = [baseSketch.line1, baseSketch.line2])
hide(baseSketch)
base = extrude(baseRegion, length = 10, tagEnd = $topCap)

// Boss on the top face: merges into `base` by default.
bossSketch = sketch(on = faceOf(base, face = topCap)) {
  boss = circle(start = [var 28mm, var 20mm], center = [var 20mm, var 20mm])
  radius(boss) == 8mm
}
bossRegion = region(segments = [bossSketch.boss])
hide(bossSketch)
withBoss = extrude(bossRegion, length = 6)

// Sketch on a side wall (the face made by line1) and cut a pocket with a separate tool.
pocketSketch = sketch(on = planeOf(base, face = baseRegion.tags.line1)) {
  slot = circle(start = [var 3mm, var 5mm], center = [var 0mm, var 5mm])
  radius(slot) == 3mm
}
pocketTool = extrude(region(segments = [pocketSketch.slot]), length = 40, symmetric = true)
hide(pocketSketch)
part = subtract(withBoss, tools = [pocketTool])
```

Notes:

- `sketch(on = faceOf(body, face = tag))` followed by `extrude` merges into `body` by default. Add `method = NEW` to get a separate solid.
- `sketch(on = planeOf(body, face = tag))` always creates a separate solid. Use this when you want a tool body for `subtract`.
- A face can be a cap tag (`topCap`, `END`) or a wall from a region (`baseRegion.tags.line1`).
- On a face, the sketch's 2D axes follow that face's frame, not world XY. Check positions in the render.

## Pipeline style (deprecated, still runs in 3.0)

From the `startSketchOn` and `getOppositeEdge` doc pages. It ran with no errors under 3.0. `zoo kcl lint` warns `[Z0006] Prefer edges or edge specifiers over deprecated edge stdlib calls`.

```kcl
@settings(defaultLengthUnit = mm, kclVersion = 3.0)
body = startSketchOn(XY)
  |> startProfile(at = [0, 0])
  |> line(end = [30, 0], tag = $seg)
  |> line(end = [0, 20])
  |> line(end = [-30, 0])
  |> close()
  |> extrude(length = 5)
  |> fillet(radius = 1, tags = [getOppositeEdge(seg)])
```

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
