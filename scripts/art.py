"""Small vector illustrations of the puzzles, projected from an orthogonal grid."""

from itertools import product
from pathlib import Path

from mesh import box
from models import CARS, HEART, HEIGHT, LENGTH, PITCH, PLAY, START, TEETH, WIDTH, dots

DEST = Path("docs/art")
INK = "#10283B"
CREAM = "#FFF4DD"
MANGO = "#FFBF43"
MINT = "#55D6B3"
RED = "#FF654D"
AZURE = "#7FB7FF"
PURPLE = "#BA9BFF"
SWATCHES = [
    RED,
    MANGO,
    MINT,
    AZURE,
    PURPLE,
    "#FF9074",
    "#83E5CC",
    "#71A3E6",
    "#FFC761",
    "#81D7EB",
    "#DFADFF",
]


def paint(color, strength):
    return "#" + "".join(f"{round(int(color[i : i + 2], 16) * strength):02x}" for i in (1, 3, 5))


def projection(p):
    x, y, z = p
    return x + 0.62 * y, x * 0.38 - y * 0.63 - z


def draw(boxes, frame):
    # Painter's order on a shared grid, dropping buried faces before projection.
    axes = [sorted({b[k] for b, c in boxes for k in (i, i + 3)}) for i in range(3)]
    cells = {}
    for b, color in boxes:
        for idx in product(*(range(a.index(b[i]), a.index(b[i + 3])) for i, a in enumerate(axes))):
            if color:
                cells[idx] = color
            else:
                cells.pop(idx, None)
    quads = []
    for idx in sorted(cells, key=lambda v: v[0] - v[1] + v[2]):
        for k, sign in enumerate([1, -1, 1]):
            neighbor = list(idx)
            neighbor[k] += sign
            if tuple(neighbor) in cells:
                continue
            face = []
            for u, v in [(0, 0), (1, 0), (1, 1), (0, 1)]:
                key = list(idx)
                key[k] += max(sign, 0)
                key[(k + 1) % 3] += u
                key[(k + 2) % 3] += v
                face.append(projection([a[i] for a, i in zip(axes, key)]))
            quads.append((face, paint(cells[idx], (0.56, 0.77, 1)[k])))
    xs, ys = zip(*(p for face, c in quads for p in face))
    x0, y0, w, h = frame
    scale = min(w / (max(xs) - min(xs)), h / (max(ys) - min(ys)))
    dx = x0 + w / 2 - scale * (min(xs) + max(xs)) / 2
    dy = y0 + h / 2 - scale * (min(ys) + max(ys)) / 2
    # Adjacent faces share a tiny overdraw to hide antialiasing seams.
    chunks = []
    for face, c in quads:
        points = " ".join(f"{x * scale + dx:.2f},{y * scale + dy:.2f}" for x, y in face)
        chunks.append(
            f'<polygon points="{points}" fill="{c}" stroke="{c}" stroke-width=".68" stroke-linejoin="round"/>'
        )
    return "".join(chunks)


def heart():
    return [
        (box(x, 5 - y, 0, 0.974, 0.974, 1), RED if y < 3 else "#FF7961") for x, y in dots(HEART)
    ]


def loom(codes):
    pieces = []
    # Two beams are lifted out of the weave to show the cuts.
    for i, (c, code) in enumerate(zip([MANGO, RED, MANGO, MINT, AZURE, MINT], codes)):
        row = TEETH[code // 2][:: -1 if code % 2 else 1]
        z = 0 if i < 4 else 18 if i == 4 else 34
        lane = (i % 3 - 1) * PITCH + (LENGTH - WIDTH) / 2

        def beam(x, w, bottom, h, i=i, lane=lane, z=z):
            if i < 3:
                return box(x, lane, z + bottom, w, WIDTH, h)
            return box(lane, x, z + HEIGHT - bottom - h, WIDTH, w, h)

        end = 0
        for n, depth in enumerate(row):
            at = (LENGTH - WIDTH - PLAY) / 2 + (n - 1) * PITCH
            pieces.extend(
                [
                    (beam(end, at - end, 0, HEIGHT), c),
                    (beam(at, WIDTH + PLAY, 0, depth - PLAY / 2), c),
                ]
            )
            end = at + WIDTH + PLAY
        pieces.append((beam(end, LENGTH - end, 0, HEIGHT), c))
    return pieces


def cars():
    parts = [(box(-0.2, -0.2, 0, 6.4, 6.4, 0.18), "#517087")]
    for i, ((axis, lane, size), pos) in enumerate(zip(CARS, START)):
        x, y, w, h = (pos, lane, size, 1) if axis == "x" else (lane, pos, 1, size)
        parts.append((box(x + 0.04, 6 - y - h + 0.04, 0.18, w - 0.08, h - 0.08, 0.54), SWATCHES[i]))
    parts.append((box(1.5, 3.2, 0.72, 0.18, 0.6, 0.02), CREAM))
    return parts


def beads():
    path = [
        (0, 3, 0),
        (1, 3, 0),
        (2, 3, 0),
        (2, 2, 0),
        (2, 1, 0),
        (2, 1, 1),
        (2, 1, 2),
        (3, 1, 2),
        (4, 1, 2),
        (4, 1, 1),
        (4, 1, 0),
        (4, 0, 0),
        (5, 0, 0),
        (6, 0, 0),
    ]
    shapes = []
    for i, (x, y, z) in enumerate(path):
        shapes.append((box(x, y, z, 0.93, 0.93, 0.93), [RED, MANGO, CREAM, MINT, AZURE][i // 3]))
    shapes.append((box(6.93, 0.3, 0.3, 0.02, 0.33, 0.33), INK))
    return shapes


def key():
    return [
        (box(0, 0, 0, 32, 13, 17), MANGO),
        (box(9.3, 0, 6.8, 13.4, 13, 10.2), None),
        (box(9.5, -9.5, 26, 13, 32, 17), RED),
        (box(9.5, -0.2, 26, 13, 13.4, 7.2), None),
    ]


def text(x, y, size, label, color=CREAM, spacing=0, weight=800):
    return f'<text x="{x}" y="{y}" font-family="Helvetica Neue,Arial,sans-serif" font-weight="{weight}" font-size="{size}" letter-spacing="{spacing}" fill="{color}">{label}</text>'


def save(name, w, h, body):
    (DEST / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>\n'
    )


def main(codes):
    DEST.mkdir(exist_ok=True)
    for slug, shape in [
        ("duet", heart()),
        ("loom", loom(codes)),
        ("sidetrack", cars()),
        ("switchback", beads()),
        ("fit-key", key()),
    ]:
        save(slug, 420, 280, draw(shape, (25, 26, 370, 228)))
    paper = f'<rect width="1200" height="424" rx="22" fill="{INK}"/>'
    paper += '<defs><pattern id="dot" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.5" fill="#486275"/></pattern></defs>'
    paper += '<rect x="525" y="21" width="650" height="380" fill="url(#dot)"/>'
    paper += text(52, 56, 17, "POLYNOMIAL   /   COLLECTION    01", MINT, 3)
    paper += text(46, 180, 122, "PUZZLE", CREAM, -6, 900) + text(
        46, 290, 122, "PRESS", CREAM, -6, 900
    )
    paper += text(54, 363, 23, "Print four puzzles. Solve five challenges.", MANGO, 0, 600)
    paper += draw(heart(), (530, 45, 267, 213)) + draw(loom(codes), (798, 55, 351, 309))
    paper += draw(beads(), (535, 260, 300, 139))
    save("cover", 1200, 424, paper)
    save(
        "icon",
        80,
        80,
        f'<rect width="80" height="80" rx="18" fill="{INK}"/>' + draw(heart(), (7, 7, 66, 66)),
    )
