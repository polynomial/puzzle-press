"""Check the returned answers in physical coordinates, without another search."""

from itertools import pairwise

from models import CARS, CORD, HEIGHT, START, TEETH, TILES, dots
from patterns import CUBE, FLAT, squares


def letter(i):
    return chr(65 + i)


def board(masks, coords):
    cells = {}
    assert len(masks) == len(TILES)
    for i, (mask, tile) in enumerate(zip(masks, TILES)):
        pts = [p for bit, p in enumerate(coords) if mask & (1 << bit)]
        assert len(pts) == len(dots(tile)) == mask.bit_count()
        # Compare the two non-constant axes to the printed shape up to D4.
        axes = [a for a in range(3) if len({p[a] for p in pts}) > 1]
        assert 1 <= len(axes) <= 2
        a = axes[0]
        b = axes[1] if len(axes) == 2 else (a + 1) % 3
        pairs = [(p[a], p[b]) for p in pts]
        assert signature(pairs) == signature(dots(tile))
        for p in pts:
            assert p not in cells
            cells[p] = letter(i)
    assert set(cells) == set(coords)
    return cells


def signature(points):
    images = []
    for _ in range(4):
        for s in (-1, 1):
            x0 = min(s * x for x, y in points)
            y0 = min(y for x, y in points)
            images.append(sorted((s * x - x0, y - y0) for x, y in points))
        points = [(y, -x) for x, y in points]
    return min(images)


def check_duet(w):
    heart = board(w["heart"], FLAT)
    cube = board(w["cube"], CUBE)
    assert sorted(w["order"]) == list(range(len(TILES)))
    placed = set()
    for i in w["order"]:
        current = {p for p, label in cube.items() if label == letter(i)}
        for x, y, z in current:
            assert all((x, y, h) not in placed for h in range(z, 3))
            assert z == 0 or (x, y, z - 1) in placed | current
        placed.update(current)
    return heart, cube


def check_loom(codes):
    assert sorted(c // 2 for c in codes) == list(range(6))
    rows = [TEETH[c // 2][:: -1 if c % 2 else 1] for c in codes]
    for i in range(3):
        for j in range(3):
            assert rows[i][j] + rows[j + 3][i] == HEIGHT
    return rows


def check_cord(path):
    assert len(path) == len(CORD) == 27 and sorted(path) == list(range(27))
    pts = [CUBE[i] for i in path]
    steps = [tuple(b - a for a, b in zip(p, q)) for p, q in pairwise(pts)]
    assert all(sum(map(abs, d)) == 1 for d in steps)
    assert tuple(a - b for a, b in zip(pts[0], steps[0])) not in CUBE
    assert tuple(a + b for a, b in zip(pts[-1], steps[-1])) not in CUBE
    assert "K" + "".join("S" if a == b else "L" for a, b in pairwise(steps)) + "K" == CORD
    return {p: str(i + 1) for i, p in enumerate(pts)}


def tracks(state):
    result = {}
    for i, (car, k) in enumerate(zip(CARS, state)):
        for point in squares(car, k):
            assert point not in result and all(0 <= v < 6 for v in point)
            result[point] = letter(i)
    return result


def check_route(path):
    states = [[(n >> (3 * i)) & 7 for i in range(len(CARS))] for n in path]
    assert states[0] == START and states[-1][0] == 4 and len(states) > 1
    moves = []
    for s, t in pairwise(states):
        changed = [j for j in range(len(s)) if s[j] != t[j]]
        assert len(changed) == 1
        i = changed[0]
        step = 1 if t[i] > s[i] else -1
        for k in range(s[i], t[i] + step, step):
            tracks(s[:i] + [k] + s[i + 1 :])
        direction = ("←→" if CARS[i][0] == "x" else "↑↓")[int(step > 0)]
        moves.append(f"{letter(i)} {direction} {abs(t[i] - s[i])}")
    return states, moves
