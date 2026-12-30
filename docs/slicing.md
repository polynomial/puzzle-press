# From a download to the A1

## On a phone

Save [the catalog](https://puzzles.huugs.org/) to your home screen. Open a puzzle and tap **Download A1 project**. If your browser shows a preview, use its download or share menu. Save the file to Files or Downloads and share it with a computer running Bambu Studio.

For a repeat, a cloud print may be available in **Bambu Handy → Me → Print History → Print Again** on the same account. Check the bed, filament and job before confirming. [Users describe the reprint control here](https://github.com/bambulab/BambuStudio/issues/5889).

[Bambu’s one-step printing guide](https://blog.bambulab.com/makerworld-one-step-printing/) describes the separate MakerWorld route. It uses a published print profile and cloud slicing. These GitHub downloads have no matching MakerWorld listings. Plan on Studio for the first print. See also the [Handy discussion about local files](https://forum.bambulab.com/t/open-stl-or-3mf-files-directly-in-the-app/92605).

## At the printer

1. Open a file ending in **-a1.3mf** as a project in [Bambu Studio](https://bambulab.com/en/download/studio). Choose the plain 3MF to keep your own presets, or import the full-plate STL in millimeters.
2. Match the actual printer, nozzle, plate and spool. The projects use the [A1](https://cdn1.bambulab.com/documentation/quick-start-a75adcb1d5d5e/Quick%20Start%20Guide%20for%20A1.pdf#page=22), 0.4 mm nozzle, Textured PEI, Generic PLA and 0.20 mm Standard. Keep 100% scale, supplied orientation, supports off and no brim.
3. Choose **Slice plate → Preview**. Inspect the first layer for separated parts, check openings and look for warnings. For Switchback check the roofs of the side ports. Confirm the plate is clear, then choose **Print plate** when ready.
4. Start with Fit Key and let it cool. [Check the fit and play](play.md).

## What was checked

[Bambu Studio 02.09.02.65](https://github.com/bambulab/BambuStudio/releases/tag/v02.09.02.65) on Apple Silicon produced one plate of temporary G-code for each of the [135 files](slice-check.txt). The native projects were reopened with their own embedded presets. The CLI in macOS Studio 02.02.00.85 crashed during plate setup on this machine. The newer version completed the same task.

The checker confirms the effective preset values, nonzero layers and the object count for each 3MF. G-code and local configuration stay out of Git. Slicer estimates can change with software, spool, calibration and printer settings. No physical fit, print, cord movement or Handy reprint is verified yet.

## Rebuild projects locally

Run these commands from the repository root. The first command rebuilds the solids and the player guide. The final check reads the new log to give each page its print estimates. Only the two `slice` commands require Bambu Studio. The helper uses `/Applications/BambuStudio.app` by default. For a different installation pass both `--studio` with its executable and `--profiles` with the matching `Contents/Resources/profiles/BBL` directory.

```sh
nix develop -c blood run --release -- generate
nix develop -c blood run --release -- slice --export prints/*.3mf
nix develop -c blood run --release -- render
nix develop -c blood build press.main --release -o build/press
nix develop -c build/press slice prints/*.3mf prints/*.stl prints/a1/*.3mf > build/slice-check.txt &&
  mv build/slice-check.txt docs/slice-check.txt
nix develop -c blood run --release -- check
```

For each plain 3MF, `--export` saves a Studio project, reopens it, compares the geometry and slices it with embedded settings before replacing that project in `prints/a1/`. Each slice has an isolated working directory under `build/slicing/` and sends no print job. Studio writes dates and object IDs into native projects, so the checker compares geometry and effective settings. The plain files rebuild deterministically.
