![Puzzle Press • Four printable puzzles, five challenges](docs/art/cover.svg)

# Puzzle Press

**[Open the phone catalog](https://www.huugs.com/puzzle-press/) · [Get the whole set](https://github.com/polynomial/puzzle-press/releases/download/v0.2.0/puzzle-press-01.zip) · [How to print](docs/slicing.md)**

Seven pieces make a heart. Empty the tray, stand a few pieces on edge, and those same seven pieces make a cube. That’s **Duet**, the first of four mechanical puzzles you can print on a Bambu Lab A1.

Each puzzle fits on its own plate. One spool, no AMS, no supports. Switchback also needs elastic. The illustrations use color to distinguish pieces.

> **Solved in Blood · Sliced in Bambu Studio · Awaiting a physical print**
>
> Start with [Fit Key · A1 project](https://github.com/polynomial/puzzle-press/releases/download/v0.2.0/fit-key-a1.3mf). Two short bars check the clearance used by Loom in about 14 minutes and 6 g of PLA. [Check the joint](docs/play.md#fit-key).

## Choose your first puzzle

| A1 project | Challenge | Studio estimate |
| --- | --- | --- |
| [**01 · Duet**](https://github.com/polynomial/puzzle-press/releases/download/v0.2.0/duet-a1.3mf) | Fill a heart, then build a cube | 1 h 29 · 50 g |
| [**02 · Loom**](https://github.com/polynomial/puzzle-press/releases/download/v0.2.0/loom-a1.3mf) | Match nine joints across six bars | 1 h 07 · 34 g |
| [**03 · Sidetrack**](https://github.com/polynomial/puzzle-press/releases/download/v0.2.0/sidetrack-a1.3mf) | Slide the striped block to freedom | 1 h 53 · 68 g |
| [**04 · Switchback**](https://github.com/polynomial/puzzle-press/releases/download/v0.2.0/switchback-a1.3mf) | Fold 27 beads into a cube | 1 h 50 · 45 g |

[Play without spoilers](docs/play.md) · [Reveal solutions](docs/solutions.md) · [Browse individual STLs and plain 3MFs](prints/) · [Slice results](docs/slice-check.txt)

## From your phone

<img align="right" src="docs/art/phone.png" width="116" alt="QR code for the phone catalog">

1. Scan the code or bookmark the [catalog](https://www.huugs.com/puzzle-press/). Download a **-a1.3mf** file and share it with your computer.
2. Open as a project in Bambu Studio. Confirm **A1, 0.4 mm nozzle, textured PEI, Generic PLA, 0.20 mm Standard**. Leave supports and brim off. Slice and preview before printing.
3. For a cloud print, look for **Print Again** in Handy’s print history. GitHub downloads need Studio for their first slice. [One-step Handy printing](https://blog.bambulab.com/makerworld-one-step-printing/) uses a MakerWorld profile. This set has no MakerWorld listings yet.

## How it works

The entire toolchain for designing and checking puzzles is written in [Blood](https://github.com/anomalyco/blood). There are two package dependencies, [ZIP](https://github.com/anomalyco/blood/tree/v0.0.26/pkg/zip) and [XML](https://github.com/anomalyco/blood/tree/v0.0.26/pkg/xml), both in Blood.

1. [Designs](src/designs.blood) supply the same outlines, cuts and lanes to the [placement generator](src/patterns.blood) and the [solid models](src/solids.blood).
2. Four searches solve [Duet](src/duet.blood), [Loom](src/loom.blood), [Sidetrack](src/sidetrack.blood) and [Switchback](src/switchback.blood). [Replay](src/replay.blood) checks each solution in physical coordinates. It checks a dropping order for the cube and every intermediate square for a slide. Other solutions may exist.
3. The [mesh builder](src/mesh.blood) checks edge pairs, connectivity, signed volume, plate margins and separation. The [exporter](src/export.blood) and [reader](src/readback.blood) compare triangles and winding across STL, plain 3MF and native A1 projects.
4. The [illustrations](src/art.blood), [solution cards](src/cards.blood) and [phone guide](src/catalog.blood) come from the same run. The step viewer works offline after downloading and unzipping the set.
5. The [Studio helper](src/studio.blood) runs the actual Bambu Studio slicer locally and checks the resulting settings, layer count and 3MF object count. Bed adhesion, fit and elastic tension still need a physical print.

## Make a variation

Start with Nix on Apple Silicon macOS with Xcode Command Line Tools or x86-64 Linux. The flake retrieves the pinned Blood 0.0.26 binary and verifies its SHA-256 digest. Run the compiler checks, tests, full solve, replay, export and native project comparison from the repository root.

```sh
nix develop -c blood pkg fetch
nix develop -c blood run --release -- check
```

Edit [the designs](src/designs.blood) or [the dimensions](src/solids.blood). Use `generate` to rebuild the plain plates and guide while the previous Studio projects are still on disk. Then [regenerate the A1 projects and recheck](docs/slicing.md#rebuild-projects-locally).

```sh
nix develop -c blood run --release -- generate
```

Inspect the solver inputs and answers in `build/`, the plates in [prints](prints/) and the guides in [docs](docs/). Edit [the catalog template](templates/catalog.html) for page copy. The build generates [the live page](docs/index.html).

## Where to go next

[Explore twelve puzzle families](docs/field-guide.md) from star burrs and interlocking spheres to linked hearts. Each entry pairs a reference with a new design direction, a solver question and a print concern.

These models were drawn here from familiar puzzle mechanics. No third-party mesh was imported. The drawings and patterns are original implementations, with no claim that the underlying ideas are unprecedented.
