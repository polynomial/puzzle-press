"""The print geometry and discrete input to the Blood solvers share these patterns."""

from mesh import box, part

# Teeth are printed on edge. The second stick turns over to seat on the first.
WIDTH, PITCH, LENGTH, HEIGHT, PLAY = 13, 19, 70, 17, 0.4
TEETH = [[6, 11, 9], [11, 8, 4], [6, 11, 4], [13, 9, 6], [13, 6, 8], [13, 4, 11]]


def bar(label, x, y, teeth):
    length = LENGTH if len(teeth) == 3 else 32
    slots = [
        box(
            (length - WIDTH - PLAY) / 2 + (i - len(teeth) // 2) * PITCH,
            h - PLAY / 2,
            0,
            WIDTH + PLAY,
            HEIGHT - h + PLAY / 2,
            WIDTH,
        )
        for i, h in enumerate(teeth)
    ]
    return part(label, x, y, [box(0, 0, 0, length, HEIGHT, WIDTH)], slots)


def gauge():
    return [bar("Key", 93, 119, [7]), bar("Socket", 131, 119, [HEIGHT - 7])]


def loom():
    return [bar(chr(65 + i), 54 + (i % 2) * 78, 95 + (i // 2) * 24, t) for i, t in enumerate(TEETH)]


HEART = (".##.##.", "#######", "#######", ".#####.", "..###..", "...#...")
TILES = [
    ("##", "##", "#."),
    ("###", ".#."),
    ("##.", ".##"),
    ("#..", "###"),
    ("##", "##"),
    ("##", "#."),
    ("###",),
]


def dots(pattern):
    return [(x, y) for y, row in enumerate(pattern) for x, ch in enumerate(row) if ch == "#"]


def duet():
    # The heart is a shallow open tray. Pieces also stand upright for the cube.
    pitch, edge = 14, 0.2
    cells = dots(HEART)
    frame, well = [], []
    for x, row in cells:
        y = 5 - row
        frame.append(box(x * pitch - 2.4, y * pitch - 2.4, 0, 18.8, 18.8, 6))
        well.append(box(x * pitch - 0.1, y * pitch - 0.1, 2, 14.2, 14.2, 4))
    tray = part("Heart tray", 42, 120, frame, well)
    pieces = [tray]
    layout = [(40, 57), (74, 57), (122, 57), (170, 57), (151, 104), (187, 104), (151, 141)]
    for i, (pattern, (ox, oy)) in enumerate(zip(TILES, layout)):
        shape = []
        for x, y in dots(pattern):
            # Erode only the outside of the outline, keeping cell joins solid.
            x0, y0 = x * pitch, (len(pattern) - 1 - y) * pitch
            shape.append(box(x0 + edge, y0 + edge, 0, pitch - 2 * edge, pitch - 2 * edge, pitch))
            if (x + 1, y) in dots(pattern):
                shape.append(
                    box(x0 + pitch - edge, y0 + edge, 0, 2 * edge, pitch - 2 * edge, pitch)
                )
            if (x, y + 1) in dots(pattern):
                shape.append(box(x0 + edge, y0 - edge, 0, pitch - 2 * edge, 2 * edge, pitch))
                if (x + 1, y) in dots(pattern) and (x + 1, y + 1) in dots(pattern):
                    shape.append(box(x0 + pitch - edge, y0 - edge, 0, 2 * edge, 2 * edge, pitch))
        pieces.append(part(chr(65 + i), ox, oy, shape))
    return pieces


# Knot, straight, elbow. Each bend is a vertical inlet meeting a side port.
CORD = "KSLLSLLSLLSLLSLLSLLSLSLLLLK"


def switchback():
    beads = []
    for i, kind in enumerate(CORD):
        cuts = [box(5.6, 5.6, 0, 2.8, 2.8, 8.4 if kind == "L" else 14)]
        if kind == "L":
            cuts.append(box(7, 5.6, 5.6, 7, 2.8, 2.8))
        if kind == "K":
            cuts.append(box(3.5, 3.5, 9, 7, 7, 5))
        beads.append(
            part(
                f"{i + 1:02d} {kind}",
                41 + 20 * (i % 9),
                141 - 20 * (i // 9),
                [box(0, 0, 0, 14, 14, 14)],
                cuts,
            )
        )
    return beads


# Each token moves only along its length. Tuples are axis, lane, length.
# Lanes run left to right (columns) and top to bottom (rows), starting at 0.
CARS = [
    ("x", 2, 2),
    ("x", 0, 3),
    ("y", 4, 3),
    ("x", 5, 3),
    ("x", 1, 2),
    ("y", 2, 2),
    ("y", 5, 2),
    ("y", 3, 2),
    ("y", 5, 2),
    ("y", 0, 2),
    ("x", 3, 2),
]
START = [0, 1, 0, 0, 2, 2, 1, 4, 3, 0, 3]


def sidetrack():
    # Open one cell at the right wall for the marked block's exit.
    case = [
        box(0, 0, 0, 113, 113, 2.4),
        box(0, 0, 2.4, 3, 113, 5.6),
        box(3, 0, 2.4, 110, 3, 5.6),
        box(3, 110, 2.4, 110, 3, 5.6),
        box(110, 3, 2.4, 3, 53.5, 5.6),
        box(110, 74.5, 2.4, 3, 35.5, 5.6),
    ]
    pieces = [part("Exit tray", 28, 113, case)]
    for i, (_, _, size) in enumerate(CARS):
        w = 17.8 * size - 0.5
        # A recessed stripe identifies the target by touch.
        mark = [box(w - 9, 3, 7.6, 4, 11.3, 1.4)] if i == 0 else []
        pieces.append(
            part(
                chr(65 + i), 28 + 59 * (i % 3), 22 + 22 * (i // 3), [box(0, 0, 0, w, 17.3, 9)], mark
            )
        )
    return pieces


PLATES = {"loom": loom, "duet": duet, "sidetrack": sidetrack, "switchback": switchback}
PLATES["fit-key"] = gauge
