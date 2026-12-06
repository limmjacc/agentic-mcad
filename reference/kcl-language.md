# KCL language reference

Checked against Zoo Design Studio 1.5.8 (repo tag `v1.5.8`, docs in `docs/kcl-lang/`). See `README.md` for sources.

## Read this first: three language versions

KCL now has numbered language versions, chosen with `@settings(kclVersion = ...)` at the top of the file you run:

| Version | Status in 1.5.8 | Notes |
|---|---|---|
| `1.0` | Default when no version is given | Original pipeline sketch style (`startSketchOn`, `startProfile`, `line(end=...)`, `close()`). |
| `2.0` | Previous version; most official samples use it | Adds sketch blocks `sketch(on = ...) { ... }` with constraints. Pipeline sketch functions are deprecated (warning, still work). |
| `3.0` | Current; Design Studio 1.5.8 writes `@settings(kclVersion = 3.0)` into new files | Changes listed below. Pipeline sketch functions still work but warn. |

Important consequences:

- A file with no `kclVersion` runs as `1.0`. Always declare the version.
- The version of the file you execute governs every file it imports. In 3.0, an imported file that declares a different version is an error.
- The pipeline style (`startSketchOn(XY) |> startProfile(at = ...) |> line(end = ...) |> close() |> extrude(length = ...)`) is deprecated since 2.0. It still runs in 3.0 with warnings. New code should use sketch blocks plus `region()`. Both styles are documented here because most older examples and the std function pages still use the pipeline style.

What changed in 3.0 (from `docs/kcl-lang/migrating-to-kcl-3.md`):

- `use` and `enum` are reserved words. `template`, `lazy`, `component` cannot be the first name after `import`.
- `return` exits the function immediately.
- Each `if` branch has its own scope; variables declared in a branch are not visible after it.
- `fillet` and `chamfer` run in order with other operations. Look up edges (for example with `getOppositeEdge`) before the fillet consumes them.
- `fillet` and `chamfer` follow tangent chains by default. Pass `tangentChain = false` for the old behaviour.
- `sweep` lost `relativeTo`. The profile stays where it is unless you pass `translateProfileToPath = true`.
- `legacyMethod` is removed from `fillet`, `chamfer`, `union`, `intersect`, `subtract`, `split`.
- `patternLinear2d` needs a `region(...)`, not a sketch block's sketch.
- `defaultAngleUnit` is removed. Write units on angles: `90deg`, `0.5rad`.

## Comments

```kcl
// line comment
/* block
   comment */
```

Sample files start with a header comment: title line, description line, then `// Categories: ...`.

## Settings attribute

Must be the first non-comment item in the file:

```kcl
@settings(kclVersion = 3.0, defaultLengthUnit = mm)
```

Accepted properties in 3.0:

- `defaultLengthUnit`: `mm`, `cm`, `m`, `in`, `ft`, `yd`. Applies to bare number literals in this file.
- `experimentalFeatures`: `allow`, `warn`, or `deny` (default). Needed for functions marked Experimental (for example `ellipse`, `gear::*`).
- `kclVersion`: `1.0`, `2.0`, `3.0`.

File settings override `project.toml` and user settings. `@no_std` is another named attribute that stops the standard library being imported implicitly.

## Variables and immutability

```kcl
width = 40mm
myBool = false
label = "bracket"
```

- No `let` or `const` keyword. Every binding is a constant and cannot be reassigned or redeclared in the same scope.
- To "change" something, bind a new name: `body2 = translate(body1, x = 5mm)`.
- `export width = 10mm` makes a value importable from another file.

## Numbers and units

- Suffixes: `mm`, `cm`, `m`, `in`, `ft`, `yd`, `deg`, `rad`, and `_` for unitless (counts, ratios), for example `3_`.
- A bare literal like `42` takes the file's `defaultLengthUnit`, but KCL treats it as "could be length, angle, or count". Prefer explicit units for angles always (required in 3.0 because `defaultAngleUnit` is gone).
- Units convert automatically when calling functions: a parameter typed `number(mm)` accepts `2in`.
- Arithmetic does not convert: `10in * 25.4` is `254in`, not `254mm`. Use `units::toMillimeters(10in)` instead.
- Type ascription tells KCL the unit of a computed value without converting it: `(x * y): mm`. `PI` always needs this, for example `radius = (circumference / (2 * PI)): mm`.
- No area or volume units. Convert everything to one unit before multiplying lengths together.
- Numeric types: `number`, `number(mm)` (shorthand `mm`), `number(Length)`, `number(Angle)`, `number(Count)` (same as `number(_)`).
- Constants: `PI`, `E`, `TAU` (in `std::math`), and `ZERO`, `QUARTER_TURN`, `HALF_TURN`, `THREE_QUARTER_TURN`.

## Operators

| Operator | Meaning |
|---|---|
| `+ - * /` | arithmetic (`+` also joins strings) |
| `%` | remainder (inside a pipeline, a lone `%` means the piped value, see below) |
| `^` | power, `x ^ 2` |
| `&`, `\|`, `!` | logical and, or, not |
| `== != < > <= >=` | comparisons (`==` and `!=` also work on strings, case sensitive) |
| unary `-` | negate a number, or flip a plane or axis: `-XY` is XY with its normal along -Z |

Solid shorthand: `a + b` or `a | b` is `union`, `a - b` is `subtract`, `a & b` is `intersect`.

## Strings and booleans

`"double"` or `'single'` quoted strings. `true` / `false`. String helpers live in `string::` (`string::uppercase`, `string::trim`, `string::toString`, ...).

## Arrays and ranges

```kcl
pts = [[0mm, 0mm], [10mm, 0mm]]
first = pts[0]
[0..3]      // [0, 1, 2, 3]   inclusive
[3..<10]    // [3, 4, ..., 9]  end exclusive
```

- Types: `[T]`, fixed length `[T; 3]`, non-empty `[T; 1+]`.
- Functions: `map`, `reduce`, `push`, `pop`, `concat`, `slice`, `flatten`, `count` (see `kcl-stdlib.md`). There are no loops; use `map`/`reduce` or the pattern functions.

```kcl
squares = map([1..4], f = fn(@i) { return i * i })
total = reduce([1, 2, 3], initial = 0, f = fn(@i, accum) { return accum + i })
```

## Objects

```kcl
myObj = { a = 0, b = "thing" }
x = myObj.a
myPlane = {
  origin = [0, 0, 20],
  xAxis = [1, 0, 0],
  yAxis = [0, 1, 0],
}
```

Fields use `=`, not `:`. A custom plane is just an object with `origin`, `xAxis`, `yAxis` (the enclosure sample sketches on one: `sketch(on = lidPlane)`).

## Functions

```kcl
fn add(left, right) {
  return left + right
}
total = add(left = 1, right = 2)     // all arguments are keyword (labeled)

fn increment(@x) {                  // @ = unlabeled; only the first parameter
  return x + 1
}
two = increment(1)

fn addDelta(@x, delta) {
  return x + delta
}
three = addDelta(1, delta = 2)
```

- Keyword arguments everywhere. Only the first parameter may be unlabeled, marked with `@`.
- Optional parameters use `?` and may have defaults: `fn f(@x, scale?: number = 1) { ... }`.
- Typed parameters and returns: `fn clearance(@d: number(mm)): number(mm) { return d * 1.1 }`.
- Anonymous functions: `fn(@i) { return i * 2 }` (used with `map`, `patternTransform`).
- `export fn` makes it importable.
- In 3.0, the first `return` that runs ends the function.
- Design Studio's point-and-click tools cannot edit sketches inside a custom function. Keep sketches top level if you want to click-edit them; use `clone` or pattern functions for identical copies.

## Pipelines, `|>` and `%`

`x |> f(%)` means `f(x)`. The left side goes into `%` on the right.

```kcl
x = i
  |> f(%)
  |> g(%)
```

If the function's first parameter is unlabeled (`@`), you can omit `%`; it defaults to the piped value. So these are equal:

```kcl
solid |> appearance(%, color = "#ff0000")
solid |> appearance(color = "#ff0000")
```

Use `%` explicitly when the piped value is not the first argument, for example `|> union([%, otherPart])`.

## Sketch blocks (2.0 and 3.0, recommended)

```kcl
@settings(kclVersion = 3.0)

width = 40mm
height = 24mm

profile = sketch(on = XY) {
  bottom = line(start = [var 0mm, var 0mm], end = [var 40mm, var 0mm])
  right = line(start = [var 40mm, var 0mm], end = [var 40mm, var 24mm])
  top = line(start = [var 40mm, var 24mm], end = [var 0mm, var 24mm])
  left = line(start = [var 0mm, var 24mm], end = [var 0mm, var 0mm])

  coincident([bottom.end, right.start])
  coincident([right.end, top.start])
  coincident([top.end, left.start])
  coincident([left.end, bottom.start])
  horizontal(bottom)
  horizontal(top)
  vertical(right)
  vertical(left)
  horizontalDistance([bottom.start, bottom.end]) == width
  verticalDistance([bottom.start, left.start]) == height
  coincident([bottom.start, ORIGIN])
}

block = region(segments = [profile.bottom, profile.right])
body = extrude(block, length = 5mm)
```

Rules:

- `sketch(on = XY | XZ | YZ | -XZ | customPlane | faceOf(body, face = ...) | planeOf(...)) { ... }`.
- Inside the block the `solver::` functions are in scope without prefix: `point`, `line`, `arc`, `circle`, `controlPointSpline`, and constraints `coincident`, `distance`, `horizontalDistance`, `verticalDistance`, `radius`, `diameter`, `horizontal`, `vertical`, `parallel`, `perpendicular`, `equalLength`, `equalRadius`, `tangent`, `midpoint`, `symmetric`, `angleDimension`.
- `var 5mm` is an initial guess the solver may move. It must be a literal number. Identifiers and expressions go in constraints instead: `horizontalDistance([a.start, a.end]) == width`.
- Dimensional constraints are written as `constraint(...) == value`.
- Segments have `.start`, `.end`, and circles and arcs have `.center`. `ORIGIN` is `[0mm, 0mm]`.
- `construction = true` makes a guide line that is not part of any profile.
- Arcs go counterclockwise from start to end; add `direction = CW` to reverse.
- Turn a closed loop into something extrudable with `region(...)`: pass one closed segment (`segments = [s.circle1]`) or two adjacent segments of a loop (`segments = [s.line1, s.line2]`). Use `direction = CW` if the default trace picks the wrong loop (the mounting-plate and countersunk-plate samples do this). A circle drawn inside an outer loop becomes a hole in that region.
- Segment names become face tags on the region: `block.tags.right` is the side wall extruded from the `right` line.
- `hide(profile)` hides the sketch after use (samples do this).

## Pipeline sketches (1.0 style, deprecated since 2.0)

```kcl
bracket = startSketchOn(XY)
  |> startProfile(at = [0mm, 0mm])
  |> line(end = [30mm, 0mm])
  |> line(end = [0mm, 20mm], tag = $rightSide)
  |> line(end = [-30mm, 0mm])
  |> close()
  |> extrude(length = 5mm)
```

- `line(end = ...)` is relative; `line(endAbsolute = ...)` is absolute.
- `startSketchOn(body, face = END)` sketches on a face (adds to that solid).
- Closed shapes that do not need `startProfile`: `circle(center, radius)`, `rectangle(width, height, center or corner)`, `polygon(radius, numSides, center)`, all taking the plane as first argument: `startSketchOn(XY) |> circle(center = [0, 0], radius = 5)`.
- Cut a hole in a 2D profile with `subtract2d(tool = [circle(...)])`.

## Tags

- Declare with `$name` in a `tag`, `tagStart`, or `tagEnd` argument: `extrude(r, length = 5mm, tagEnd = $capEnd)`.
- Use without the `$`: `shell(body, faces = [capEnd], thickness = 2mm)`.
- Sketch block segments do not need tags. Refer to them by name: `sketch001.line4` for the segment, `region001.tags.line4` for the wall face of a solid made from that region.
- `START` and `END` are the start and end cap faces of an extrusion. They work but are ambiguous; prefer `tagStart`/`tagEnd`.
- Named faces are reachable on the body: `extrude001.faces.capEnd001`. Prefer this over bare tags because tags declared in functions can leak and be re-bound.
- Tag types: `TagDecl` (a `$` declaration), `TaggedFace`, `TaggedEdge`.

## Edge references (3.0 style)

`fillet`, `chamfer`, `revolve`, `helix`, `mirror3d` accept edge-reference objects in `edges = [...]`. An edge is named by the two faces that meet along it:

```kcl
fillet(body, radius = 2mm, edges = [{ sideFaces = [region001.tags.bottom, endCap] }])
```

Add `endFaces = [...]` if the edge was split, and `index = n` only if it is still ambiguous. Older code uses `tags = [getOppositeEdge(tag), getCommonEdge(faces = [a, b]), ...]`, which still works.

## if / else

`if` is an expression and returns a value:

```kcl
plateThickness = if useMetric {
  5mm
} else if heavy {
  8mm
} else {
  0.25in
}
```

In 3.0, variables declared inside a branch stay in that branch.

## Assertions and errors

```kcl
assert(boltDiameter, isGreaterThan = 0mm, error = "bolt diameter must be positive")
assertIs(width > 0mm, error = "width")
fail("unsupported size")
```

## Enums (3.0 only)

```kcl
@settings(kclVersion = 3.0)
type Fit { | Loose | Normal | Press }
f = Fit::Normal
```

Each variant starts with `|`, including the first. Declare at top level only.

## Modules, imports and exports

```kcl
// util.kcl
@settings(kclVersion = 3.0)
export fn increment(@x) {
  return x + 1
}
export wheelDiameter = 20mm
```

```kcl
// main.kcl
@settings(kclVersion = 3.0)
import increment, wheelDiameter from "util.kcl"
import increment as inc from "util.kcl"
import "cube.kcl"              // whole module as variable `cube`
import "cube.kcl" as block     // whole module, renamed
import "parts/main.kcl" as parts
x = parts::someExport          // access a name through a module
```

- Imports only at top level, never inside a function or `if`.
- No circular imports. Put shared parameters in a file that imports nothing.
- From a subdirectory you may only import its `main.kcl`. Re-export with `export import size from "public.kcl"`.
- A whole-module import evaluates to the module's last expression, which must be a single object.
- Filenames with `-` or a leading `_` need `as name`.
- Importing a file twice renders it once. Use `clone(x)` for extra instances.
- Modules run in parallel; splitting slow parts into separate files speeds up execution.

## Foreign CAD imports

```kcl
import "tests/inputs/cube.step"
cube |> translate(x = 10)

@(lengthUnit = ft, coords = opengl)
import "tests/inputs/cube.obj"
```

Imported geometry has type `ImportedGeometry`, not `Solid`. You can translate, rotate, scale, pattern, clone and color it, but booleans, fillets and shells reject it.

## Project and settings files

- A project is a folder with `main.kcl` (the entry point) and `project.toml`.
- Settings levels: user (`user.toml`), project (`project.toml`), file (`@settings`). File settings win.
