"""Render the solver's witnesses as spoiler cards and a step-by-step guide."""

import json
from pathlib import Path

from art import CREAM, INK, MANGO, MINT, SWATCHES, save, text
from models import CARS, HEIGHT, PLAY, TEETH
from replay import check_cord, check_duet, check_loom, check_route, letter


def rect(x, y, w, h, c, r=6):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'


def label(x, y, c, size=17):
    return f'<text x="{x}" y="{y}" text-anchor="middle" fill="{INK}" font-size="{size}" font-family="Arial,sans-serif" font-weight="bold">{c}</text>'


def cells(board, x0, y0, layer, w):
    result = ""
    for (x, y, z), v in board.items():
        if z != layer:
            continue
        c = SWATCHES[(int(v) - 1) // 3 if v.isdigit() else ord(v) - 65]
        x1, y1 = x0 + x * w, y0 + y * w
        result += rect(x1 + 1, y1 + 1, w - 2, w - 2, c)
        result += label(x1 + w / 2, y1 + w / 2 + 6, v)
    return result


def layers(slug, board):
    out = rect(0, 0, 510, 197, INK, 12)
    for i, desc in enumerate(["BOTTOM", "MIDDLE", "TOP"]):
        out += text(i * 166 + 25, 31, 14, desc, CREAM, 1.3)
        out += cells(board, 23 + i * 166, 46, i, 44)
    save(slug, 510, 197, out)


def layout(state, step):
    out = rect(0, 0, 314, 294, INK, 15)
    for row in range(6):
        for col in range(6):
            out += rect(12 + col * 45, 12 + row * 45, 43, 43, "#254258")
    for i, (car, k) in enumerate(zip(CARS, state)):
        axis, lane, n = car
        x, y, w, h = (k, lane, n, 1) if axis == "x" else (lane, k, 1, n)
        out += rect(12 + x * 45, 12 + y * 45, 45 * w - 2, 45 * h - 2, SWATCHES[i])
        out += label(11 + (x + w / 2) * 45, 17 + (y + h / 2) * 45, letter(i), 19)
        if i == 0:
            out += rect(12 + x * 45 + 71, 110, 5, 26, INK, 2)
    out += '<path d="M288 115L303 124L288 133Z" fill="#FF654D"/>'
    save(f"slide-{step}", 314, 294, out)


def main(w):
    heart, cube = check_duet(w)
    save("heart", 356, 310, rect(0, 0, 356, 310, INK, 12) + cells(heart, 17, 17, 0, 46))
    layers("cube", cube)
    layers("snake", check_cord(w["snake"]))
    rows = check_loom(w["loom"])
    out = rect(0, 0, 450, 305, INK, 12)
    for i, profile in enumerate(rows):
        x, y = 22 + 222 * (i // 3), 53 + 81 * (i % 3)
        code = w["loom"][i]
        out += text(x, y + 27, 19, letter(code // 2), CREAM)
        x += 25
        out += rect(x, y, 154, 37, MANGO if i < 3 else MINT, 0)
        for j, level in enumerate(profile):
            u = x + 20 + j * 42
            out += rect(u, y, 29, round(37 - 2.2 * level * 17 / HEIGHT, 2), INK, 0)
            out += text(u + 2, y + 56, 14, f"{level - PLAY / 2:.1f}", CREAM, 0, 500)
    out += text(21, 28, 14, "ROWS     L → R", MANGO, 1.5)
    out += text(243, 28, 14, "COLUMNS     T → B", MINT, 1.5)
    save("weave", 450, 305, out)
    states, moves = check_route(w["slides"])
    for i, state in enumerate(states):
        layout(state, i)
    order = " → ".join(map(letter, w["order"]))
    assert all(
        t == row or t[::-1] == row for t, row in zip([TEETH[n // 2] for n in w["loom"]], rows)
    )
    Path("docs/steps.json").write_text(
        json.dumps({"moves": moves, "order": order}, ensure_ascii=False) + "\n"
    )
    lines = [
        "# One solution to each challenge",
        "",
        (
            "The colors and letters are diagram keys. All plates print in one color. "
            "The [play guide](play.md) shows how to start without revealing the answers."
        ),
        "",
        "## Duet",
        "",
        "![Heart with the seven tile letters](art/heart.svg)",
        "",
        f"Build the cube in order **{order}**. Read each layer from above without turning the cube. A letter across two layers is one upright piece.",
        "",
        "![Cube layers from bottom to top](art/cube.svg)",
        "",
        "## Loom",
        "",
        (
            "Read the gold rows from left to right, starting with the back row. Read mint columns from back to front, starting with the left column. "
            "Numbers give the remaining bar thickness under each cut in mm. Turn the mint bars slot-side down along their long axes."
        ),
        "",
        "![Six notch profiles](art/weave.svg)",
        "",
        "## Sidetrack",
        "",
        (
            "Use the [starting layout](art/slide-0.svg). Count a continuous slide of one block as one move. "
            "The arrows show direction and the numbers show spaces. When A reaches the right edge, pull it out."
        ),
        "",
    ]
    lines += [f"{i}. {move}" for i, move in enumerate(moves, 1)]
    lines += [
        "",
        "## Switchback",
        "",
        (
            "Thread from bead 1 through 27. Each number marks its final position. "
            "Look down on the three layers from the same side. The knots face out at 1 and 27."
        ),
        "",
        "![Numbered positions on each layer](art/snake.svg)",
        "",
    ]
    Path("docs/solutions.md").write_text("\n".join(lines))
