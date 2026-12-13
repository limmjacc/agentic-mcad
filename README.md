# agentic-mcad

A collection of 3D-printable parts designed in code with an agentic workflow. Each part lives in its own folder under `projects/`.

Every part here is written in [KCL](https://zoo.dev/docs/kcl-lang), the code-CAD language behind [Zoo Design Studio](https://zoo.dev/design-studio). Flat, extruded parts can also be built, exported and checked locally in Python with `tools/cadpy` (see [docs/python-pipeline.md](docs/python-pipeline.md)). An agent writes and edits the model, renders it, checks the result against real measurements, and exports print files. A human measures, prints, test-fits and reports back. Each loop is recorded in the project's README.

![Phone tray render](projects/stationary-bike-phone-mount/renders/phone-tray-iso.png)

## Projects

| Project | What it is | Status |
|---|---|---|
| [stationary-bike-phone-mount](projects/stationary-bike-phone-mount) | Clip-on PETG phone tray for the U-shaped loop of a stationary bike, with a honeycomb face | Done. v2 printed and in daily use. |
| [fume-extractor-mesh-clip](projects/fume-extractor-mesh-clip) | Snap-on hex mesh guard for a solder fume extractor's intake hood, with a logo stencil in the middle | v1 fit confirmed. v3 (logo) built with the Python pipeline, not printed yet. |

## Repository layout

```
agentic-mcad/
  README.md                  this file
  docs/
    workflow.md              the design loop, tooling and conventions
    lessons-learned.md       what has worked and what has not, across parts
    python-pipeline.md       building, exporting and checking parts with tools/cadpy
  reference/                 KCL language notes, stdlib glossary, tested recipes
    recipes/                 runnable examples; drafts/ holds working files
  tools/
    cadpy/                   Python helpers: 2.5D geometry, STL export, previews
    requirements.txt
  projects/
    <project-name>/          one folder per part
      main.kcl               the model, all dimensions as named parameters
      <extra>.kcl            test pieces or variants (for example a clip slice)
      build.py               optional Python build with cadpy (same parameters)
      README.md              measurements, decisions, print notes, test results
      exports/               STL files for printing
      renders/               CLI snapshots
      photos/                reference photos (location data removed)
      project.toml           managed by Design Studio
      thumbnail.png          managed by Design Studio
```

To open the projects in Design Studio, set its project directory to `projects/`. Design Studio lists every folder there that contains a `main.kcl`.

## Toolchain

- Zoo Design Studio 1.5.8 (KCL 3.0)
- `zoo` CLI 0.2.214 from Homebrew: `brew install kittycad/kittycad/kittycad`, then `zoo auth login` once. Execution, snapshots and exports run through the Zoo API.

- Python 3 with `tools/requirements.txt` (manifold3d, numpy, pillow, matplotlib) for the local pipeline.

See [docs/workflow.md](docs/workflow.md) for the commands and the loop.

## Starting a new part

1. Copy an existing project folder's layout into `projects/<new-name>/`.
2. Put the measurements in the project README first, marked as measured or estimated.
3. Start `main.kcl` with `@settings(defaultLengthUnit = mm, kclVersion = 3.0)` and keep every dimension as a named parameter at the top.
4. Read docs/lessons-learned.md, and add to it when the part is done.
5. Print a small test slice of any critical fit before printing the whole part.
