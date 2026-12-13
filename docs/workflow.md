# Workflow

How parts in this repo get designed, checked and printed.

## The loop

1. **Measure.** Photograph the thing the part attaches to and measure it with calipers. Record every number in the project README and say whether it was measured or estimated.
2. **Model.** Write `part.py` with every dimension as a named parameter, so a fit change is a one-line edit. Derive positions from measurements rather than typing coordinates.
3. **Build and check.** Run the script. Read the printed size and volume, look at the renders, and slice any critical profile (snap beads, chamfers) to check it numerically. See [pipeline.md](pipeline.md).
4. **Test-fit cheaply.** For any snap, clip or press fit, export a thin slice of just that feature and print it first. Change clearance in small steps (for example 0.6 mm, then 0.3 mm) and record each result.
5. **Print and report.** Print the full part, test-fit it, and record what happened, including failures, in the project's test log.
6. **Iterate.** Change parameters, not geometry by hand, and rebuild.

## Commands

From the repo root:

```sh
# Build a part: exports STL + STEP and renders
.venv/bin/python projects/<project>/part.py

# Compare two STLs (size, volume, volume of the difference)
.venv/bin/python -c "import sys; sys.path.insert(0, 'tools'); from cadpy.export import compare; print(compare('a.stl', 'b.stl'))"
```

## Working with a coding agent

The repo is set up so an agent can do the whole modelling loop on its own:

- Everything is plain Python files and command-line runs, with no GUI and no network.
- Each `part.py` prints size, volume and solid count, which the agent can check against the measurements.
- Renders and face images are PNGs the agent can look at.
- `slice_profile`, `compare` and `surface_deviation` in `tools/cadpy` give numbers rather than pictures, for fits that matter.
- The human's job is measuring, photos, printing and reporting the fit.

## Conventions

- Units are millimetres.
- Name the model frame in the docstring at the top of `part.py` (which axis is which, which face prints on the bed).
- Keep renders and exports in sync with the committed `part.py`: rebuild before committing.
- Commit STEP alongside STL, so any part can be opened in other CAD tools.
- Photos are converted to JPEG with location and camera metadata removed before committing.

## Printing notes

- Prefer orientations where every feature is a vertical extrusion, so no supports are needed and flexing parts flex within layers.
- Tall, narrow parts need a brim (5 to 8 mm).
- Thin webs fail mid-print. On the phone tray, 3 mm honeycomb webs failed; 6 mm webs with an 8 mm rim printed cleanly.
- Flat inward ledges string. Give overhanging snap beads a 45 deg underside.
