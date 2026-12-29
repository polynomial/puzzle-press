"""Convert printable outlines into candidate placements for the Blood searches."""

import json
import subprocess
from itertools import permutations, product
from pathlib import Path

from models import CARS, CORD, HEART, HEIGHT, START, TEETH, TILES, dots

FLAT = [(x, y, 0) for x, y in dots(HEART)]
CUBE = [(x, y, z) for z, y, x in product(range(3), repeat=3)]


def placements(pattern, board):
    """Each planar piece may turn over. In the cube any axis can be vertical."""
    cells = {p: 1 << i for i, p in enumerate(board)}
    axes = [(0, 1), (1, 0)] if board == FLAT else permutations(range(3), 2)
    masks = set()
    shape = dots(pattern)
    for a, b in axes:
        for sx, sy in product([-1, 1], repeat=2):
            vectors = []
            for x, y in shape:
                step = [0, 0, 0]
                step[a] = sx * (x - shape[0][0])
                step[b] = sy * (y - shape[0][1])
                vectors.append(step)
            for origin in board:
                mask = 0
                for delta in vectors:
                    key = tuple(o + d for o, d in zip(origin, delta))
                    if key not in cells:
                        break
                    mask |= cells[key]
                else:
                    masks.add(mask)
    return sorted(masks)


def squares(car, pos):
    axis, lane, length = car
    return [(k, lane) if axis == "x" else (lane, k) for k in range(pos, pos + length)]


def lanes():
    return [
        [sum(1 << (6 * y + x) for x, y in squares(car, k)) for k in range(7 - car[2])]
        for car in CARS
    ]


def patterns():
    assert len(FLAT) == len(CUBE) == sum(len(dots(t)) for t in TILES) == 27
    return {
        "heart": [placements(t, FLAT) for t in TILES],
        "cube": [placements(t, CUBE) for t in TILES],
        "bars": TEETH,
        "height": HEIGHT,
        "cord": CORD,
        "tracks": lanes(),
        "start": START,
    }


def solve():
    data = patterns()
    Path("build/patterns.json").write_text(json.dumps(data))
    result = subprocess.run(
        ["build/press"], check=False, stdout=subprocess.PIPE, text=True, timeout=30
    )
    if result.returncode:
        raise RuntimeError(
            f"Blood found no solution or failed ({result.returncode})\n{result.stdout}"
        )
    return json.loads(result.stdout)


if __name__ == "__main__":
    print(solve())
