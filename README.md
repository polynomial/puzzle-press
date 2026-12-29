![Puzzle Press • Four printable puzzles, five challenges](docs/art/cover.svg)

# Puzzle Press

**[Open the phone catalog](https://www.huugs.com/puzzle-press/) · [Get the whole set](https://github.com/polynomial/puzzle-press/releases/download/v0.1.0/puzzle-press-01.zip) · [How to print](docs/slicing.md)**

Seven pieces make a heart. Empty the tray, stand a few pieces on edge, and those same seven pieces make a cube. That’s **Duet**, the first of four mechanical puzzles you can print on a Bambu Lab A1.

Each puzzle fits on its own plate. One spool, no AMS, no supports. Switchback also needs elastic. The illustrations use color to distinguish pieces.

> **Solved in Blood · Sliced in Bambu Studio · Awaiting a physical print**
>
> Start with [Fit Key · A1 project](https://github.com/polynomial/puzzle-press/releases/download/v0.1.0/fit-key-a1.3mf). Two short bars check the clearance used by Loom in about 14 minutes and 6 g of PLA. [Check the joint](docs/play.md#fit-key).

## Choose your first puzzle

| A1 project | Challenge | Studio estimate |
| --- | --- | --- |
| [**01 · Duet**](https://github.com/polynomial/puzzle-press/releases/download/v0.1.0/duet-a1.3mf) | Fill a heart, then build a cube | 1 h 29 · 50 g |
| [**02 · Loom**](https://github.com/polynomial/puzzle-press/releases/download/v0.1.0/loom-a1.3mf) | Match nine joints across six bars | 1 h 07 · 34 g |
| [**03 · Sidetrack**](https://github.com/polynomial/puzzle-press/releases/download/v0.1.0/sidetrack-a1.3mf) | Slide the striped block to freedom | 1 h 53 · 68 g |
| [**04 · Switchback**](https://github.com/polynomial/puzzle-press/releases/download/v0.1.0/switchback-a1.3mf) | Fold 27 beads into a cube | 1 h 50 · 45 g |

[Play without spoilers](docs/play.md) · [Reveal solutions](docs/solutions.md) · [Browse individual STLs and plain 3MFs](prints/) · [Slice results](docs/slice-check.txt)

## From your phone

<img align="right" src="docs/art/phone.png" width="116" alt="QR code for the phone catalog">

1. Scan the code or bookmark the [catalog](https://www.huugs.com/puzzle-press/). Download a **-a1.3mf** file and share it with your computer.
2. Open as a project in Bambu Studio. Confirm **A1, 0.4 mm nozzle, textured PEI, Generic PLA, 0.20 mm Standard**. Leave supports and brim off. Slice and preview before printing.
3. For a cloud print, look for **Print Again** in Handy’s print history. GitHub downloads need Studio for their first slice. [One-step Handy printing](https://blog.bambulab.com/makerworld-one-step-printing/) uses a MakerWorld profile. This set has no MakerWorld listings yet.

## How a puzzle earns a place here

- [The patterns](scripts/models.py) define the pieces and clearances. Python enumerates legal placements and writes the input for [Blood](https://github.com/anomalyco/blood).
- [The solver](src/) searches for exact covers and a drop-in stacking order, matches notch profiles, finds a shortest slide route and folds a chain on a 3D grid. It returns actual moves or placements. No claim of unique solutions.
- [Replay](scripts/replay.py) checks each answer before export. The [mesh builder](scripts/mesh.py) checks edge pairs, connected surfaces, signed volume, plate margins and separation. [File checks](scripts/verify.py) read the triangles back from all three formats.
- [Offline slicing](docs/slicing.md) uses real A1 presets. The remaining step is to print, handle and solve each set, recording any binding, sagging or loose joints. A valid end position alone cannot prove that the elastic turns freely.

## Make a variation

With Nix installed, run the checks from the checkout. The first run retrieves the pinned Blood 0.0.26 binary with its SHA-256 digest. Apple Silicon macOS needs Xcode Command Line Tools. The flake also targets x86-64 Linux.

```sh
nix develop -c scripts/check
```

Edit [the patterns](scripts/models.py), then [regenerate the A1 projects](docs/slicing.md#rebuild-projects-locally). The build rejects unsolved patterns. Check the regenerated answers and drawings before publishing a change. Build output stays under `build/`.

## Where to go next

[Explore twelve puzzle families](docs/field-guide.md) from star burrs and interlocking spheres to linked hearts. Each entry pairs a reference with a new design direction, a solver question and a print concern.

These models were drawn here from familiar puzzle mechanics. No third-party mesh was imported. The drawings and patterns are original implementations, with no claim that the underlying ideas are unprecedented.
