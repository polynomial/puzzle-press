#!/usr/bin/env python3
"""Slice each STL or plain 3MF locally using Bambu Studio's bundled A1 profiles."""

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

from verify import read_3mf, studio_project

BUILD = Path(__file__).resolve().parents[1] / "build" / "slicing"
APP = Path("/Applications/BambuStudio.app/Contents")
MACHINE = "Bambu Lab A1 0.4 nozzle"
PROCESS = "0.20mm Standard @BBL A1"
FILAMENT = "Generic PLA @BBL A1"
OPTIONS = {
    "curr_bed_type": "Textured PEI Plate",
    "enable_support": "0",
    "brim_type": "no_brim",
    "brim_width": "0",
}


def profile(folder, name):
    """Resolve the preset chain. Studio's CLI expects self-contained settings."""
    data = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
    parent = data.pop("inherits", None)
    return profile(folder, parent) | data if parent else data


def prepare(folder, profiles):
    for kind, name, overrides in [
        ("machine", MACHINE, {"printer_settings_id": MACHINE}),
        ("process", PROCESS, dict(print_settings_id=PROCESS, **OPTIONS)),
        ("filament", FILAMENT, {"filament_settings_id": [FILAMENT]}),
    ]:
        preset = profile(profiles / kind, name) | overrides
        (folder / f"{kind}.json").write_text(json.dumps(preset), encoding="utf-8")


def verify(folder, count):
    settings = json.loads((folder / "effective.json").read_text(encoding="utf-8"))
    expected = dict(
        printer_settings_id=MACHINE,
        nozzle_diameter=["0.4"],
        print_settings_id=PROCESS,
        layer_height="0.2",
        filament_settings_id=[FILAMENT],
        **OPTIONS,
    )
    for key, value in expected.items():
        if settings.get(key) != value:
            raise ValueError(f"expected {key}={value}, got {settings.get(key)}")

    report = folder / "result.json"
    if report.is_file():
        result = json.loads(report.read_text(encoding="utf-8"))
        if int(result.get("return_code", 0)):
            raise ValueError(result.get("error_string") or "Studio reported a slice error")
        for plate in result.get("sliced_plates", []):
            if plate.get("warning_message"):
                print(f"Studio warning: {plate['warning_message']}", file=sys.stderr)

    plates = list(folder.glob("*.gcode"))
    if len(plates) != 1:
        raise ValueError(f"expected one sliced plate, found {len(plates)}")
    with plates[0].open(encoding="utf-8", errors="replace") as stream:
        header = stream.read(4096)
        if count:
            ids = {
                line.split(":")[-1].strip() for line in stream if line.startswith("; OBJECT_ID:")
            }
            if len(ids) != count:
                raise ValueError(f"expected {count} sliced objects, found {len(ids)}")
    layers = re.search(r"total layer number:\s*(\d+)", header, re.IGNORECASE)
    if not layers or int(layers[1]) == 0:
        raise ValueError("no printed layers reported in the G-code header")
    metrics = re.findall(
        r"(?:total estimated time|total filament weight \[g\])"
        r"\s*[:=]\s*[^;\r\n]+",
        header,
        re.IGNORECASE,
    )
    return ", ".join([f"{layers[1]} layers", *metrics])


def slice_plate(path, studio, profiles, export=False):
    source = path.resolve(strict=True)
    if source.suffix.lower() not in {".stl", ".3mf"} or not source.is_file():
        raise ValueError("expected an STL or plain 3MF file")
    # A fresh working directory prevents stale output from passing a failed slice.
    with tempfile.TemporaryDirectory(dir=BUILD) as work:
        folder = Path(work)
        native = studio_project(source)
        count = 0
        if source.suffix.lower() == ".3mf":
            count = len(list(read_3mf(source)))
        if not native:
            prepare(folder, profiles)
        command = [
            studio,
            "--outputdir",
            str(folder),
            "--arrange",
            "0",
            "--orient",
            "0",
            "--export-settings",
            "effective.json",
            "--slice",
            "0",
            source,
        ]
        env = dict(
            os.environ,
            HOME=work,
            CFFIXED_USER_HOME=work,
            TMPDIR=work + os.sep,
            XDG_CONFIG_HOME=work,
            XDG_CACHE_HOME=work,
            XDG_DATA_HOME=work,
        )
        presets = [
            "--load-settings",
            "machine.json;process.json",
            "--load-filaments",
            "filament.json",
        ]
        if export:
            if native or not count:
                raise ValueError("export requires a plain 3MF input")
            filename = f"{source.stem}-a1.3mf"
            target = source.parent / "a1" / filename
            subprocess.run(
                [
                    studio,
                    "--outputdir",
                    str(folder),
                    "--arrange",
                    "0",
                    "--orient",
                    "0",
                    *presets,
                    "--export-3mf",
                    filename,
                    source,
                ],
                check=True,
                cwd=folder,
                env=env,
                timeout=180,
            )
            # Verify the saved project using only its embedded settings.
            if list(read_3mf(folder / filename)) != list(read_3mf(source)):
                raise ValueError("project changed the input plate")
            command[-1] = folder / filename
        elif not native:
            command[1:1] = presets
        result = subprocess.run(
            command,
            check=False,
            cwd=work,
            env=env,
            timeout=180,
            text=True,
            errors="replace",
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        try:
            result.check_returncode()
            metrics = verify(folder, count)
            if export:
                target.parent.mkdir(exist_ok=True)
                (folder / filename).replace(target)
            return metrics
        except (ValueError, OSError, subprocess.CalledProcessError):
            print(result.stdout[-2000:], file=sys.stderr)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--studio", type=Path, default=APP / "MacOS/BambuStudio")
    parser.add_argument("--profiles", type=Path, default=APP / "Resources/profiles/BBL")
    parser.add_argument("--export", action="store_true", help="save and re-slice A1 projects")
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    BUILD.mkdir(parents=True, exist_ok=True)
    print(
        f"{MACHINE} | {PROCESS} | {FILAMENT} | {OPTIONS['curr_bed_type']} | no support or brim",
        flush=True,
    )
    failed = False
    for path in args.files:
        try:
            print(
                f"{path} OK  {slice_plate(path, args.studio.resolve(), args.profiles.resolve(), args.export)}"
            )
        except subprocess.CalledProcessError as error:
            if error.returncode < 0:
                reason = signal.Signals(-error.returncode).name
                print(
                    f"{path} FAILED  Bambu Studio crashed ({reason}). Stopping the batch. "
                    "See docs/slicing.md for the manual check.",
                    file=sys.stderr,
                )
                return 1
            print(f"{path} FAILED  Studio exited with code {error.returncode}", file=sys.stderr)
            failed = True
        except (ValueError, OSError, subprocess.SubprocessError) as error:
            print(f"{path} FAILED  {error}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
