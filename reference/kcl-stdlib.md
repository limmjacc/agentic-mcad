# KCL standard library glossary

Signatures come from `rust/kcl-lib/std/*.kcl` at repo tag `v1.5.8` (identical to `main` on 2026-12-05 for the files checked). `@name` is the unlabeled first argument (it can come from a pipe). `name?` is optional. Every other argument is passed by keyword: `extrude(r, length = 5mm)`.

Flags: **[dep]** deprecated since KCL 2.0 (still runs in 3.0 with a warning). **[exp]** experimental; needs `@settings(experimentalFeatures = allow)`.

Common types: `Point2d` = `[x, y]`, `Point3d` = `[x, y, z]`, `Axis2d` (`X`, `Y`), `Axis3d` (`X`, `Y`, `Z`), `Plane` (`XY`, `XZ`, `YZ`, `-XY`, ... or an object `{ origin, xAxis, yAxis }`), `Segment` (a sketch block segment), `TagDecl` (`$name`), `TaggedFace`, `TaggedEdge`, `Edge`.

## Constants

| Name | Meaning |
|---|---|
| `XY`, `XZ`, `YZ` | standard planes (prefix `-` to flip the normal) |
| `X`, `Y`, `Z` | axes |
| `ORIGIN` | `[0mm, 0mm]`, for sketch block constraints |
| `START`, `END` | start and end cap faces of an extrusion |
| `NEW`, `MERGE` | `extrude(method = ...)`: new solid or merge into the face's solid |
| `SOLID`, `SURFACE` | `bodyType` values |
| `CCW`, `CW` | direction for `region` and `arc` |
| `PI`, `E`, `TAU` | math constants (need unit ascription, see language doc) |
| `ZERO`, `QUARTER_TURN`, `HALF_TURN`, `THREE_QUARTER_TURN` | 0, 90, 180, 270 deg |

## 1. Starting a sketch

### `sketch(on = ...) { ... }` (language construct, 2.0+)
Opens a constrained sketch block on a plane or face. See `kcl-language.md`.
```kcl
profile = sketch(on = XY) {
  c = circle(start = [var 10mm, var 0mm], center = [var 0mm, var 0mm])
  coincident([c.center, ORIGIN])
  radius(c) == 10mm
}
```

### `region(point?: Point2d | Segment, segments?: [Segment; 1+], intersectionIndex?: number(Count), direction?: string = "ccw", sketch?: any): Sketch`
Picks a closed area from a sketch block so it can be extruded, revolved, swept or lofted.
```kcl
r = region(segments = [profile.c])
r2 = region(segments = [plate.top, plate.right], direction = CW)
r3 = region(point = [5mm, 5mm], sketch = profile)   // point inside the area
```

### `startSketchOn(@planeOrSolid: Solid | Plane, face?: TaggedFace | Segment, normalToFace?: TaggedFace | Segment, alignAxis?: Axis2d, normalOffset?: number(Length)): Plane | Face` [dep]
Starts a pipeline sketch on a plane or a face of a solid.
```kcl
s = startSketchOn(XY)
s2 = startSketchOn(body, face = END)
```

### `startProfile(@startProfileOn: Plane | Face, at: Point2d, tag?: TagDecl): Sketch` [dep]
Puts the pen down at a point.
```kcl
startSketchOn(XZ) |> startProfile(at = [0, 0])
```

### `offsetPlane(@plane: Plane, offset: number(Length)): Plane`
A plane parallel to another, moved along its normal.
```kcl
upper = offsetPlane(XY, offset = 20mm)
loftTop = sketch(on = upper) { ... }
```

### `planeOf(@solid: Solid, face: TaggedFace | Segment): Plane`
The plane a face lies on. Sketching on it creates a separate solid.

### `faceOf(@solid: Solid, face: TaggedFace | Segment): Face`
A face of a solid. Sketching on it and extruding merges into that solid.
```kcl
neck = sketch(on = faceOf(bottleBody, face = END)) { ... }
```

## 2. Sketch block geometry and constraints (`std::solver`, no prefix inside a block)

Geometry:

| Signature | Meaning |
|---|---|
| `point(at: Point2d): Segment` | a sketch point |
| `line(start: Point2d, end: Point2d, construction?: bool): Segment` | straight segment |
| `arc(start: Point2d, end: Point2d, center: Point2d, direction?: string, construction?: bool): Segment` | circular arc, CCW start to end by default |
| `circle(start: Point2d, center: Point2d, construction?: bool): Segment` | full circle through `start` |
| `controlPointSpline(points: [Point2d; 3+], construction?: bool): Segment` [exp] | spline |

```kcl
top = line(start = [var -10mm, var 5mm], end = [var 10mm, var 5mm])
rightArc = arc(start = [var 10mm, var -5mm], end = [var 10mm, var 5mm], center = [var 10mm, var 0mm])
guide = line(start = [var 0mm, var 0mm], end = [var 5mm, var 0mm], construction = true)
```

Constraints (statements; dimensional ones are compared with `==`):

| Signature | Meaning |
|---|---|
| `coincident(@points: [Segment \| Point2d; 2+])` | points coincide, or a point lies on a segment |
| `horizontal(@input: Segment \| [Segment \| Point2d; 2+])` | line or points horizontal |
| `vertical(@input: ...)` | line or points vertical |
| `parallel(@input: [Segment; 2+])` | parallel lines |
| `perpendicular(@input: [Segment; 2+])` | perpendicular lines |
| `equalLength(@lines: [Segment; 2+])` | same length |
| `equalRadius(@input: [Segment; 2+])` | same radius |
| `tangent(@input: [Segment; 2])` | tangent segments |
| `midpoint(@input: Segment, point: Segment \| Point2d)` | point at segment midpoint |
| `symmetric(@input: [Segment; 2], axis: Segment)` | mirror symmetric across a line |
| `distance(@points: [Segment \| Point2d; 2], labelPosition?) == d` | distance |
| `horizontalDistance(@points: [...; 2], labelPosition?) == d` | signed X distance |
| `verticalDistance(@points: [...; 2], labelPosition?) == d` | signed Y distance |
| `radius(@points: Segment, labelPosition?) == r` | arc or circle radius |
| `diameter(@points: Segment, labelPosition?) == d` | arc or circle diameter |
| `angleDimension(lines: [Segment; 2], sector: number(Count), inverse?: bool, labelPosition?) == a` | angle between lines |
| `angle(@input: [Segment; 2], labelPosition?)` [dep] | older angle constraint |
| `fixed(...)` | fixes a point (see docs page `std-solver-fixed`) |

```kcl
coincident([line1.end, line2.start])
horizontalDistance([line1.start, line1.end]) == width
radius(hole1) == 3mm
```

## 3. Pipeline path segments [all dep]

All take `@sketch: Sketch` first and return `Sketch`. Add `tag = $name` to name the segment.

| Signature | Meaning |
|---|---|
| `line(@sketch, endAbsolute?: Point2d, end?: Point2d, tag?)` | straight line, relative `end` or absolute `endAbsolute` |
| `xLine(@sketch, length?, endAbsolute?, tag?)` | horizontal line |
| `yLine(@sketch, length?, endAbsolute?, tag?)` | vertical line |
| `angledLine(@sketch, angle: number(Angle), length?, lengthX?, lengthY?, endAbsoluteX?, endAbsoluteY?, tag?)` | line at an angle |
| `angledLineThatIntersects(@sketch, angle, intersectTag: TaggedEdge, offset? = 0mm, tag?)` | angled line ending on another segment |
| `arc(@sketch, angleStart?, angleEnd?, radius?, diameter?, interiorAbsolute?, endAbsolute?, tag?)` | arc by angles, or by three points |
| `tangentialArc(@sketch, endAbsolute?, end?, radius?, diameter?, angle?, tag?)` | arc tangent to previous segment |
| `bezierCurve(@sketch, control1?, control2?, end?, control1Absolute?, control2Absolute?, endAbsolute?, tag?)` | cubic Bezier |
| `involuteCircular(@sketch, angle, startRadius?, endRadius?, startDiameter?, endDiameter?, reverse? = false, tag?)` | involute curve (gears) |
| `conic`, `parabolic`, `hyperbolic`, `elliptic` [exp] | conic sections |

```kcl
startSketchOn(XY)
  |> startProfile(at = [0, 0])
  |> xLine(length = 20)
  |> tangentialArc(end = [0, 10])
  |> angledLine(angle = 180deg, length = 20)
  |> close()
```

### Closing

`close(@sketch: Sketch, tag?: TagDecl): Sketch` [dep] draws a line back to the profile start. Sketch blocks do not need it; close the loop with `coincident`.

### Querying a pipeline sketch

`segEnd`, `segEndX`, `segEndY`, `segStart`, `segStartX`, `segStartY`, `segLen`, `segAng`, `tangentToEnd` all take `@tag: TaggedEdge`. `lastSegX(@sketch)`, `lastSegY(@sketch)`, `profileStart(@profile)`, `profileStartX`, `profileStartY` read the current sketch.
```kcl
|> line(end = [10, 0], tag = $base)
|> line(end = [0, segLen(base)])
```

## 4. 2D shapes (pipeline, [dep])

| Signature | Meaning |
|---|---|
| `circle(@sketchOrSurface: Sketch \| Plane \| Face, center?: Point2d, radius?: number(Length), diameter?: number(Length), tag?): Sketch` | circle |
| `circleThreePoint(@sketchOrSurface, p1, p2, p3, tag?): Sketch` | circle through 3 points |
| `rectangle(@sketchOrSurface, width, height, center?: Point2d, corner?: Point2d): Sketch` | rectangle by center or corner |
| `polygon(@sketchOrSurface, radius, numSides: number(Count), center?, inscribed? = true): Sketch` | regular polygon |
| `ellipse(@sketchOrSurface, minorRadius, center?, majorRadius?, majorAxis?, tag?): Sketch` [exp] | ellipse |
| `subtract2d(@sketch: Sketch, tool: [Sketch; 1+]): Sketch` | cut holes in a 2D profile |

```kcl
plate = startSketchOn(XY)
  |> rectangle(width = 40, height = 20, center = [0, 0])
  |> subtract2d(tool = [circle(startSketchOn(XY), center = [0, 0], radius = 3)])
hex = startSketchOn(XY) |> polygon(radius = 5, numSides = 6, center = [0, 0])
```

In a sketch block, draw the shape with `line`/`arc`/`circle` plus constraints instead.

## 5. Making solids from sketches

### `extrude(@sketches, length?, to?, symmetric?: bool, direction?, bidirectionalLength?, tagStart?: TagDecl, tagEnd?: TagDecl, draftAngle? [exp], twistAngle?, twistAngleStep?, twistCenter?, method?: string, hideSeams?: bool, bodyType?: string = "solid"): [Solid; 1+]`
Pushes a profile into a solid. `method = NEW` stops a face sketch from merging. `symmetric = true` extrudes both ways.
```kcl
body = extrude(r, length = 10mm, tagEnd = $top)
boss = extrude(faceRegion, length = 4mm, method = NEW)
```

### `revolve(@sketches: [Sketch | Segment; 1+], axis: Axis2d | Edge | Segment, angle?: number(Angle), tolerance?, symmetric?: bool, bidirectionalAngle?, tagStart?, tagEnd?, bodyType?): [Solid; 1+]`
Spins a profile around an axis in its sketch plane. Default angle is 360deg.
```kcl
golfTee = revolve(teeRegion, axis = Y, angle = 360deg)
```

### `sweep(@sketches: [Sketch | Face | TaggedFace | Segment; 1+], path: Sketch | Helix | [Segment; 1+], sectional?: bool, tolerance?, translateProfileToPath?: bool = false, orientProfilePerpendicular?: bool, tagStart?, tagEnd?, bodyType?): [Solid; 1+]`
Drags a profile along a path. `relativeTo` exists only before 3.0.
```kcl
tube = sweep(region(segments = [profileSketch.ring]), path = [pathSketch.path], translateProfileToPath = true)
```

### `loft(@sketches: [Sketch | [Segment; 1+]; 2+], vDegree? = 2, bezApproximateRational? = false, baseCurveIndex?, tolerance?, tagStart?, tagEnd?, bodyType?): Solid`
Blends between two or more profiles on different planes.
```kcl
lofted = loft([bottomRegion, topRegion])
```

### `helix(revolutions: number(_), angleStart: number(Angle), ccw?: bool, radius?, axis?: Axis3d | Edge | Segment, length?, cylinder?: Solid): Helix`
A helical path for `sweep` (threads, springs).
```kcl
h = helix(revolutions = 5, angleStart = 0deg, radius = 5mm, axis = Z, length = 20mm)
```

## 6. Solid operations

### `shell(@solids: [Solid; 1+], thickness: number(Length), faces: [TaggedFace; 1+]): [Solid]`
Hollows a solid, removing the listed faces to leave an opening.
```kcl
box = extrude(r, length = 70mm) |> shell(faces = [END], thickness = 3mm)
```

### `hollow(@solid: Solid, thickness: number(Length)): Solid`
Hollows with no opening (closed inner void).

### `fillet(@solid: Solid, radius: number(Length), tags?: [Edge; 1+], edges?: [any], tolerance?, tag?: TagDecl, tangentChain?: bool): Solid`
Rounds edges. `tangentChain` is 3.0 only and defaults to true. `legacyMethod` and `version` are removed in 3.0.
```kcl
rounded = fillet(body, radius = 2mm, edges = [{ sideFaces = [r.tags.line1, r.tags.line2] }])
rounded2 = fillet(body, radius = 1mm, tags = [getOppositeEdge(seg)])
```

### `chamfer(@solid: Solid, length: number(Length), tags?: [Edge; 1+], edges?: [any], secondLength?, angle?, tag?, tangentChain?: bool): Solid`
Bevels edges.
```kcl
chamfered = chamfer(body, length = 1mm, edges = [{ sideFaces = [r.tags.right, topCap] }])
```

### Holes (`std::hole`, prefix `hole::`)

`hole::hole(@solid: Solid, face: TaggedFace, holeBottom, holeBody, holeType, cutAt: [number(Length); 2])` cuts one hole into a face at 2D coordinates in that face's frame.

Parts:

| Part | Constructors |
|---|---|
| `holeBottom` | `hole::flat()`, `hole::drill(pointAngle: number(Angle))` |
| `holeBody` | `hole::blind(depth: number(Length), diameter: number(Length))` |
| `holeType` | `hole::simple()`, `hole::counterbore(diameter, depth)`, `hole::countersink(diameter, angle, headClearance? = 0)` |

Variants: `hole::holes(..., cutsAt: [[x, y], ...])`, `hole::holesLinear(..., cutAt, instances: number(_), distance, axis: Axis2d | Point2d)`, `hole::holeAt(@solids: [Solid; 1+], plane: Plane, holeBottom, holeBody, holeType)`.
```kcl
plate2 = hole::hole(
  plateBody,
  face = topFace,
  cutAt = [0, 2.5],
  holeBottom = hole::flat(),
  holeBody = hole::blind(depth = plateThickness, diameter = 0.25),
  holeType = hole::countersink(angle = 90deg, diameter = 0.5),
)
```

### Other body operations

| Signature | Meaning |
|---|---|
| `split(@targets: [Solid; 1+], merge?: bool, keepTools?: bool, tools?: [Solid])` | split faces of targets along tool faces |
| `deleteFace(@body: Solid, faces?: [TaggedFace; 1+], faceIndices?: [number(Count); 1+]): Solid` | remove a face (makes a surface body) |
| `blend(@edges: [BoundedEdge \| TaggedEdge; 2]): Solid` | blend two surfaces |
| `getBoundedEdge(@solid, edge, lowerBound?, upperBound?): BoundedEdge` | clipped edge for `blend` |
| `joinSurfaces(@selection: [Solid; 1+], tolerance?): Solid` | join surface bodies |
| `flipSurface(@surface: [Solid; 1+])` | flip surface orientation |
| `isSolid(@val)`, `isSurface(@val)` | body kind checks |

## 7. Booleans

| Signature | Meaning |
|---|---|
| `union(@solids: [Solid; 2+], tolerance?): [Solid; 1+]` | join. Shorthand `a + b` or `a \| b` |
| `subtract(@solids: [Solid; 1+], tools: [Solid], tolerance?): [Solid]` | cut tools out. Shorthand `a - b` |
| `intersect(@solids: [Solid; 2+], tolerance?): [Solid; 1+]` | keep shared volume. Shorthand `a & b` |

```kcl
joined = union([partA, partB])
drilled = subtract(plate, tools = [pin])
```

Coplanar booleans (bodies sharing a face plane) are a known engine limitation. Make tools overshoot.

## 8. Transforms

| Signature | Meaning |
|---|---|
| `translate(@objects, x? = 0, y? = 0, z? = 0, global? = false, xyz?: [number(Length); 3])` | move |
| `rotate(@objects, roll?, pitch?, yaw?, axis?: Axis3d \| Point3d, angle?, global? = false)` | rotate by roll/pitch/yaw or axis+angle |
| `scale(@objects, x? = 1, y? = 1, z? = 1, global? = false, factor?)` | scale |
| `mirror2d(@sketches: [Sketch; 1+], axis: Axis2d \| Edge \| Segment): Sketch` | mirror a sketch |
| `mirror3d(@bodies: [Solid; 1+], across: Edge \| Plane \| Axis3d \| Segment)` | mirrored copy of a body |
| `clone(@geometries: [Sketch \| Solid \| ImportedGeometry; 1+])` | exact copy |
| `hide(@objects)` | hide solids, planes, sketches, helices, imports |
| `delete(@objects)` | remove from the scene |

`@objects` is `[Solid; 1+] | [Sketch; 1+] | [Helix; 1+] | ImportedGeometry`.
```kcl
pillar2 = clone(pillar) |> translate(x = 50mm, global = true)
tilted = rotate(part, axis = Z, angle = 30deg)
```

## 9. Patterns

| Signature | Meaning |
|---|---|
| `patternLinear3d(@solids, instances: number(Count), distance: number(Length), axis: Axis3d \| Point3d, useOriginal? = false)` | copies in a line |
| `patternCircular3d(@solids, instances, axis: Axis3d \| Point3d, center?: Point3d, arcDegrees? = 360deg, rotateDuplicates? = true, useOriginal? = false)` | copies around an axis |
| `patternTransform(@solids, instances, transform: fn(number(Count)): {}, useOriginal? = false)` | copies with a custom transform per index |
| `patternLinear2d(@sketches, instances, distance, axis: Axis2d \| Point2d, useOriginal?)` | 2D linear (3.0: pass a `region`) |
| `patternCircular2d(@sketches, instances, center?, arcDegrees? = 360deg, rotateDuplicates? = true, useOriginal?)` | 2D circular |
| `patternTransform2d(@sketches, instances, transform, useOriginal?)` | 2D custom |

`instances` includes the original. `@solids` may also be `ImportedGeometry`.
```kcl
slats = patternLinear3d(seatSlat, instances = 3, distance = 11mm, axis = [0, 1, 0])
balls = patternCircular3d(ball, instances = 10, axis = Z, center = [0, 0, 0])
fn shift(@i) { return { translate = [i * 10, 0, 0] } }
row = patternTransform(cube, instances = 4, transform = shift)
```

## 10. Edge and face helpers

| Signature | Meaning |
|---|---|
| `getOppositeEdge(@edge: TaggedEdge): Edge` | edge across the extruded wall from a tagged segment |
| `getNextAdjacentEdge(@edge: TaggedEdge): Edge` | next vertical edge |
| `getPreviousAdjacentEdge(@edge: TaggedEdge): Edge` | previous vertical edge |
| `getCommonEdge(faces: [TaggedFace; 2]): Edge` | edge shared by two faces |
| `edgeId(@body: Solid, index?: number(Count), closestTo?: Point3d): Edge` | edge by index or nearest point |
| `faceId(@body: Solid, index: number(Count)): TaggedFace` | face by index |
| `planeOf`, `faceOf` | see section 1 |

Edge-reference objects (`{ sideFaces = [...], endFaces?, index? }`) are the preferred way to name edges for `fillet`, `chamfer`, `revolve`, `helix`, `mirror3d`. In 3.0, look up edges with the `get*Edge` helpers before any fillet or chamfer consumes them.

## 11. Appearance

### `appearance(@solids: [Solid; 1+] | ImportedGeometry | Plane, color: string, backfaceColor?, metalness?: number(Count), roughness?: number(Count), opacity?: number(Count))`
Sets display color and material (0 to 100). Does not work on sketches.
```kcl
bottle = appearance(bottleShell, color = "#0078c2", metalness = 50, roughness = 50)
```

`appearance::hexString(@rgb: [number(_); 3]): string` builds `"#rrggbb"` from `[r, g, b]`.

## 12. Math (`std::math`, no prefix)

| Signature | Meaning |
|---|---|
| `sin(@num: number(Angle))`, `cos`, `tan` | trig (give angle units) |
| `asin(@num: number(Count)): number(rad)`, `acos`, `atan` | inverse trig |
| `atan2(y: number(Length), x: number(Length)): number(rad)` | four-quadrant arctangent |
| `sqrt(@input)`, `abs`, `round`, `floor`, `ceil` | basics |
| `min(@input: [number; 1+])`, `max(...)` | take an array |
| `pow(@input, exp: number(Count))` | power (or use `^`) |
| `rem(@num, divisor)` | remainder |
| `log(@input, base)`, `log2`, `log10`, `ln` | logarithms |
| `polar(angle: number(rad), length: number(Length)): Point2d` | polar to `[x, y]` |
| `legLen(hypotenuse, leg)`, `legAngX(hypotenuse, leg)`, `legAngY(hypotenuse, leg)` | right triangle helpers |

```kcl
h = sqrt(a ^ 2 + b ^ 2)
p = polar(angle = 30deg, length = 10mm)
biggest = max([1, 5, 3])
```

## 13. Units (`units::`)

`units::toMillimeters`, `toCentimeters`, `toMeters`, `toInches`, `toFeet`, `toYards` take `@num: number(Length)`. `units::toRadians`, `units::toDegrees` take `@num: number(Angle)`.
```kcl
mm = units::toMillimeters(0.25in)
```

## 14. Vectors (`vector::`)

`vector::add(@u, v)`, `sub`, `mul`, `div` (element-wise), `dot(@u, v)`, `cross(@u: Point3d, v: Point3d)`, `magnitude(@v)`, `normalize(@v)`.

## 15. Arrays (no prefix)

`map(@array, f)`, `reduce(@array, initial, f: fn(any, accum: any))`, `push(@array, item)`, `pop(@array)`, `concat(@array, items)`, `slice(@array, start?, end?)`, `flatten(@array)`, `count(@array)`.

## 16. Checks

`assert(@actual: number, isGreaterThan?, isLessThan?, isGreaterThanOrEqual?, isLessThanOrEqual?, isEqualTo?, isNotEqualTo?, tolerance?, error?)`, `assertIs(@actual: bool, error?)`, `fail(@msg: string)`.

## 17. Other modules (not detailed here)

- `gear::spur`, `gear::helical`, `gear::herringbone`, `gear::ring` [exp].
- `gdt::*` geometric tolerancing annotations (`gdt::datum`, `gdt::flatness`, `gdt::position`, ...).
- `drawing::standardSheet`, `drawing::customSheet`.
- `view::named`, `view::directed`, `view::oriented` (named views, 3.0).
- `string::*` string helpers. `exit` [exp] in `std::runtime`.

Full per-function pages: `https://zoo.dev/docs/kcl-std/functions/std-<module>-<name>`, for example `std-solid-shell`.
