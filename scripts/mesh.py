"""Rectilinear solid modelling in mm. Both file formats use the same triangles."""

import struct
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from math import prod
from pathlib import Path
from xml.sax.saxutils import quoteattr
from zipfile import ZipFile, ZipInfo

PRINTS = Path("prints")


def box(x, y, z, w, d, h):
    """A box is the pair of its low and high corners."""
    assert min(w, d, h) > 0
    return tuple(round(v, 4) for v in (x, y, z, x + w, y + d, z + h))


def grid(add, cut):
    # Split on every face, including internal ones. Neighbouring faces always
    # share full edges, even where only a portion of a box is exposed.
    axes = [sorted({b[i] for b in add + cut for i in (a, a + 3)}) for a in range(3)]
    cells = set()
    for boxes, op in [(add, cells.update), (cut, cells.difference_update)]:
        for b in boxes:
            op(
                product(
                    *(range(axis.index(b[i]), axis.index(b[i + 3])) for i, axis in enumerate(axes))
                )
            )
    return axes, cells


def validate(faces, expected):
    edges, neighbors = Counter(), defaultdict(set)
    for a, b, c in faces:
        assert len({a, b, c}) == 3
        for u, v in ((a, b), (b, c), (c, a)):
            edges[u, v] += 1
            neighbors[u].add(v)
    assert all(n == 1 and edges[v, u] == 1 for (u, v), n in edges.items()), (
        "open or non-manifold seam"
    )
    seen, stack = set(), [next(iter(neighbors))]
    while stack:
        p = stack.pop()
        if p not in seen:
            seen.add(p)
            stack.extend(neighbors[p] - seen)
    assert len(seen) == len(neighbors), "detached surface"
    # The x component of the divergence theorem gives signed volume.
    volume = (
        sum(
            a[0] * ((b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]))
            for a, b, c in faces
        )
        / 2
    )
    assert abs(volume - expected) < 1e-5 and volume > 0, "bad winding or missing material"


@dataclass
class Part:
    name: str
    faces: list
    bounds: tuple


def part(name, x, y, add, cut=None):
    axes, cells = grid(add, cut or [])
    faces = []
    volume = 0
    for idx in sorted(cells):
        volume += prod(axis[v + 1] - axis[v] for axis, v in zip(axes, idx))
        for i, sign in product(range(3), (-1, 1)):
            neighbor = list(idx)
            neighbor[i] += sign
            if tuple(neighbor) in cells:
                continue
            corners = []
            for u, v in [(0, 0), (1, 0), (1, 1), (0, 1)]:
                key = list(idx)
                key[i] += int(sign > 0)
                key[(i + 1) % 3] += u
                key[(i + 2) % 3] += v
                corners.append(tuple(round(a[k] + t, 4) for a, k, t in zip(axes, key, (x, y, 0))))
            a, b, c, d = corners if sign > 0 else corners[::-1]
            faces.extend([(a, b, c), (c, d, a)])
    validate(faces, volume)
    coords = list(zip(*(v for f in faces for v in f)))
    return Part(name, faces, tuple(fn(axis) for fn in (min, max) for axis in coords))


def binary_stl(parts):
    data = bytearray(b"Puzzle Press | millimeters".ljust(80, b"\0"))
    data.extend(struct.pack("<I", sum(len(p.faces) for p in parts)))
    for p in parts:
        for a, b, c in p.faces:
            normal = []
            for i in range(3):
                j, k = (i + 1) % 3, (i + 2) % 3
                cross = (b[j] - a[j]) * (c[k] - a[k]) - (b[k] - a[k]) * (c[j] - a[j])
                normal.append((cross > 0) - (cross < 0))
            data.extend(struct.pack("<12fH", *normal, *a, *b, *c, 0))
    return data


def write_plate(slug, parts):
    for i, p in enumerate(parts):
        x, y, z, X, Y, Z = p.bounds
        assert min(x, y) >= 5 and max(X, Y) <= 251 and z == 0 and 0 < Z <= 256, (p.name, p.bounds)
        for other in parts[:i]:
            a, b, _, A, B, _ = other.bounds
            assert max(a - X, b - Y, x - A, y - B) >= 3, (p.name, other.name)
    PRINTS.mkdir(exist_ok=True)
    (PRINTS / f"{slug}.stl").write_bytes(binary_stl(parts))
    model = [
        '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>'
    ]
    for i, p in enumerate(parts, 1):
        verts = dict.fromkeys(v for f in p.faces for v in f)
        model.append(f'<object id="{i}" type="model" name={quoteattr(p.name)}><mesh><vertices>')
        for index, (x, y, z) in enumerate(verts):
            verts[x, y, z] = index
            model.append(f'<vertex x="{x}" y="{y}" z="{z}"/>')
        model.append("</vertices><triangles>")
        for a, b, c in p.faces:
            model.append(f'<triangle v1="{verts[a]}" v2="{verts[b]}" v3="{verts[c]}"/>')
        model.append("</triangles></mesh></object>")
    model.append("</resources><build>")
    model.extend(f'<item objectid="{i}"/>' for i in range(1, len(parts) + 1))
    model.append("</build></model>")
    with ZipFile(PRINTS / f"{slug}.3mf", "w") as out:
        # Fixed timestamps and stored bytes make regeneration platform-independent.
        out.writestr(
            ZipInfo("[Content_Types].xml"),
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>',
        )
        out.writestr(
            ZipInfo("_rels/.rels"),
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
        )
        out.writestr(ZipInfo("3D/3dmodel.model"), "".join(model))
    print(f"{slug:14} {len(parts):2d} parts   {sum(len(p.faces) for p in parts):5d} triangles")
