# Workflow

How parts in this repo get designed, checked and printed.

## The loop

1. **Measure.** Photograph the thing the part attaches to and measure it with calipers. Record every number in the project README and say whether it was measured or estimated.
2. **Model.** Write `main.kcl` with every dimension as a named parameter, so a fit change is a one-line edit. Derive positions from measurements rather than typing coordinates.
3. **Check.** Run the model with the CLI, render it from several angles and look at the renders. Check the volume (material and print time) and the bounding box (bed fit).
4. **Test-fit cheaply.** For any snap, clip or press fit, export a thin slice of just that feature and print it first. Change clearance in small steps (for example 0.6 mm, then 0.3 mm) and record each result.
5. **Print and report.** Print the full part, test-fit it, and record what happened, including failures, in the project's print history table.
6. **Iterate.** Change parameters, not geometry by hand, and re-export.

## CLI commands

Run these from the project folder.

```sh
# Execute and measure
zoo kcl volume --output-unit cm3 main.kcl
zoo kcl bounding-box --output-unit mm main.kcl    # loose on curved parts

# Render (angles: iso, front, top, right-side, four-ways)
zoo kcl snapshot main.kcl renders/<name>-iso.png --angle iso

# Export (writes exports/output.stl; rename it)
zoo kcl export --output-format stl main.kcl exports && mv exports/output.stl exports/<name>.stl

# More detail on an error
zoo kcl -d <command> ...
```

## Python pipeline

For flat, extruded parts, `tools/cadpy` builds the STL locally, renders the front face and slices wall profiles, with no engine or credits needed. See [python-pipeline.md](python-pipeline.md).

```sh
.venv/bin/python projects/<project>/build.py
```

## Conventions

- Units are millimetres. Every model starts with `@settings(defaultLengthUnit = mm, kclVersion = 3.0)`.
- Name the model frame in a comment at the top of `main.kcl` (which axis is which).
- Keep renders and exports in sync with the committed `main.kcl`.
- Photos are converted to JPEG with location and camera metadata removed before committing.

## KCL gotchas found so far

The full list is in [reference/kcl-patterns.md](../reference/kcl-patterns.md). The ones that cost the most time:

- The engine cannot union solids whose faces are coplanar and touching ("cannot handle this 3D union yet"). Overlap or embed them by 0.5 to 2 mm.
- Boolean operators are `&`, `|` and `!`, not `and`, `or` and `not`.
- A `reduce` callback's accumulator parameter must be named `accum`.
- Variables must be defined before they are used.
- Plane mappings: `YZ` maps sketch (u, v) to (y, z); `XZ` maps to (x, z).

## Printing notes

- Prefer orientations where every feature is a vertical extrusion, so no supports are needed and flexing parts flex within layers.
- Tall, narrow parts need a brim (5 to 8 mm).
- Thin webs fail mid-print. On the phone tray, 3 mm honeycomb webs failed; 6 mm webs with an 8 mm rim printed cleanly.
