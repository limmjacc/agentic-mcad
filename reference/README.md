# KCL reference for Zoo Design Studio

A local reference for KCL, the code language behind Zoo Design Studio.

- **App version checked:** Zoo Design Studio 1.5.8 (macOS).
- **Source snapshot:** KittyCAD/modeling-app at tag `v1.5.8` (commit `6c949b0`), which was the newest release tag on 2026-12-05. Spot-checked `docs/kcl-lang/settings.md`, `rust/kcl-lib/std/solid.kcl` and `rust/kcl-lib/std/sketch.kcl` against `main` on that date, and they were identical, so the zoo.dev docs and 1.5.8 should agree.
- **Date compiled:** 2026-12-05.

## Files

| File | Contents |
|---|---|
| `kcl-language.md` | Syntax: language versions, comments, settings, variables, units, operators, arrays and ranges, objects, functions, pipelines and `%`, sketch blocks, pipeline sketches, tags, edge references, if/else, enums, imports and modules. |
| `kcl-stdlib.md` | Glossary of the standard library grouped by category, with signatures, a one-line meaning and short examples. |
| `kcl-patterns.md` | Worked recipes (shelled box, filleted bracket, holes, snap-fit hook, revolve, patterns, sketch on face), plus gotchas and common errors. Every recipe has been executed. |
| `recipes/01-07*.kcl` | Runnable source for each recipe in `kcl-patterns.md`. |
| `recipes/drafts/` | Working drafts and test renders from building the recipes. |
| `main.kcl` | A stub Design Studio created when this folder was opened as a project. Not part of the reference. |

## The one thing to know

1.5.8 is a KCL 3.0 release. A new project starts with:

```kcl
@settings(defaultLengthUnit = mm, kclVersion = 3.0)
```

Under 3.0 the recommended way to sketch is a constrained sketch block, `sketch(on = XY) { line(...) coincident(...) ... }`, followed by `region(...)` and then `extrude`. The older pipeline functions (`startSketchOn`, `startProfile`, `line(end = ...)`, `close`, `circle`, `rectangle`, `polygon`) are deprecated but still run. A file with no `kclVersion` runs as 1.0. The other 3.0 changes are listed at the top of `kcl-language.md`.

## Sources

- Language docs: https://zoo.dev/docs/kcl-lang (repo: `docs/kcl-lang/*.md`, especially `migrating-to-kcl-3.md`, `sketches.md`, `numeric.md`, `modules.md`, `types.md`, `edge-references.md`)
- Standard library: https://zoo.dev/docs/kcl-std and per-function pages at `https://zoo.dev/docs/kcl-std/functions/std-<module>-<name>` (repo: `docs/kcl-std/`)
- Signatures: https://github.com/KittyCAD/modeling-app/tree/v1.5.8/rust/kcl-lib/std (`prelude.kcl`, `sketch.kcl`, `solver.kcl`, `solid.kcl`, `transform.kcl`, `hole.kcl`, `math.kcl`, `array.kcl`, `units.kcl`, `vector.kcl`, `appearance.kcl`)
- Samples: https://github.com/KittyCAD/modeling-app/tree/v1.5.8/public/kcl-samples (in particular `box`, `enclosure`, `mounting-plate`, `countersunk-plate`, `bottle`, `golf-tee`, `ball-bearing`, `bench`, `washer`)
- KCL book (tutorial): https://zoo.dev/docs/kcl-book/intro.html

## Opening a .kcl project in Design Studio

A project is a folder that holds a `main.kcl` entry point and a `project.toml` (every sample is laid out like this). To work on one:

1. Open Zoo Design Studio. The home screen lists your projects.
2. Create a new project there, or open an existing project folder. Design Studio runs `main.kcl` and renders the result. Other `.kcl` files in the folder can be imported from it.
3. Edit code in the code pane. The model re-renders as you type. Point-and-click edits are written back into the code.
4. To try a sample, copy its folder (for example `public/kcl-samples/bottle/`) into your projects directory and open it.

I did not check the exact menu names and the default projects directory against the 1.5.8 UI. Confirm them in the app.

## Command line (zoo CLI)

`zoo` 0.2.214 is installed through Homebrew (`/opt/homebrew/bin/zoo`). `format` and `lint` run offline. Anything that executes a model (`snapshot`, `export`, `bounding-box`, `volume`, `mass`, and so on) needs a login, because the geometry engine runs on Zoo's servers. The CLI bundles its own copy of the KCL interpreter, which may not match the app exactly.

```sh
zoo auth login                                   # one time, opens a browser
zoo kcl fmt my-file.kcl                          # print formatted code
zoo kcl fmt -w my-file.kcl                       # format in place
zoo kcl lint my-file.kcl                         # style and deprecation warnings
zoo kcl snapshot my-file.kcl out.png --angle iso # render a PNG
zoo kcl export --output-format=step my-file.kcl out_dir/
zoo kcl bounding-box --output-unit mm my-file.kcl
```

Every command accepts a project folder that contains `main.kcl` in place of a single file, or `-` to read from stdin. The bounding box is loose around curved faces, so use it only as a rough check.
