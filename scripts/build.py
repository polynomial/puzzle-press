"""Recreate the collection from geometry and solver sources."""

import json
from pathlib import Path

import art
import cards
from mesh import PRINTS, write_plate
from models import PLATES
from patterns import solve
from replay import check_cord, check_duet, check_loom, check_route
from verify import verify


def main():
    if not __debug__:
        raise RuntimeError("Validation requires assertions enabled")
    w = solve()
    check_duet(w)
    check_loom(w["loom"])
    check_cord(w["snake"])
    _, moves = check_route(w["slides"])
    print("Sidetrack", " · ".join(moves))
    for slug, generate in PLATES.items():
        parts = generate()
        write_plate(slug, parts)
        for ext in ["stl", "3mf"]:
            verify(PRINTS / f"{slug}.{ext}", parts)
    Path("build/answers.json").write_text(json.dumps(w, indent=2) + "\n")
    art.main(w["loom"])
    cards.main(w)


if __name__ == "__main__":
    main()
