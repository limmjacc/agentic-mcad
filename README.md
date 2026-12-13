# agentic-mcad

A collection of 3D-printable parts designed in code with an agentic workflow. Each part lives in its own folder under `projects/`.

Every part is a Python script using [build123d](https://github.com/gumyr/build123d), an open-source CAD library on the OpenCascade kernel. Everything runs locally: no CAD app, no account, no cloud API. An agent writes and edits the model, builds it, checks it (size, volume, cross-sections, renders) against real measurements, and exports print files. A human measures, prints, test-fits and reports back. Each loop is recorded in the project's README.

![Phone tray render](projects/stationary-bike-phone-mount/renders/phone-tray-iso.png)

## Projects

| Project | What it is | Status |
|---|---|---|
| [stationary-bike-phone-mount](projects/stationary-bike-phone-mount) | Clip-on PETG phone tray for the U-shaped loop of a stationary bike, with a honeycomb face | Done. v2 printed and in daily use. |
| [fume-extractor-mesh-clip](projects/fume-extractor-mesh-clip) | Snap-on hex mesh guard for a solder fume extractor's intake hood, with a logo stencil in the middle | v1 fit confirmed. v3 (logo) not printed yet. |

## Quick start

```sh
python3.12 -m venv .venv
.venv/bin/pip install -r tools/requirements.txt
.venv/bin/python projects/fume-extractor-mesh-clip/part.py
```

Each `part.py` writes STL and STEP files to its `exports/` folder and PNG renders to `renders/`. Use Python 3.12: build123d's kernel has no wheels for newer Pythons yet.

## Repository layout

```
agentic-mcad/
  README.md                  this file
  docs/
    workflow.md              the design loop, commands and conventions
    pipeline.md              how parts are built, exported and checked
    lessons-learned.md       what has worked and what has not, across parts
  reference/
    build123d-notes.md       the build123d patterns and gotchas used here
  tools/
    cadpy/                   shared helpers: export, compare, previews, 2.5D geometry
    requirements.txt
  projects/
    <project-name>/          one folder per part
      part.py                the model, all dimensions as named parameters
      README.md              measurements, decisions, print notes, test results
      exports/               STL (for the slicer) and STEP (for any CAD tool)
      renders/               PNG previews
      photos/                reference photos (location data removed)
```

## Starting a new part

1. Copy an existing project folder into `projects/<new-name>/`.
2. Put the measurements in the project README first, marked as measured or estimated.
3. Write `part.py` with every dimension as a named parameter at the top and a `build()` function. Name the model frame in the docstring.
4. Read [docs/lessons-learned.md](docs/lessons-learned.md) first, and add to it when the part is done.
5. Print a small test slice of any critical fit before printing the whole part.
