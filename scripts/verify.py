"""Read back the published files. Compare triangle positions and winding in mm."""

import struct
from collections import Counter
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def signature(face):
    # Studio stores single precision and can cycle the starting vertex.
    tri = tuple(tuple(round(c, 3) for c in p) for p in face)
    return min(tri, tri[1:] + tri[:1], tri[2:] + tri[:2])


def mesh_triangles(mesh, shift):
    vertices = [
        tuple(float(v.get(k)) + s for k, s in zip("xyz", shift)) for v in mesh.find("{*}vertices")
    ]
    for t in mesh.find("{*}triangles"):
        yield signature([vertices[int(t.get(k))] for k in ["v1", "v2", "v3"]])


def offset(node):
    v = list(map(float, node.get("transform", "1 0 0 0 1 0 0 0 1 0 0 0").split()))
    assert v[:9] == [1, 0, 0, 0, 1, 0, 0, 0, 1] and len(v) == 12
    return v[9:]


def studio_project(path):
    if path.suffix.lower() != ".3mf":
        return False
    with ZipFile(path) as f:
        return "Metadata/project_settings.config" in f.namelist()


def read_3mf(path):
    with ZipFile(path) as f:
        assert not any(n.endswith(".gcode") for n in f.namelist())
        for name in f.namelist():
            if not name.endswith(".png"):
                assert b"/Users/" not in f.read(name) and b"/home/" not in f.read(name)
        root = ET.fromstring(f.read("3D/3dmodel.model"))
        assert root.get("unit") == "millimeter"
        objects = {node.get("id"): node for node in root.find("{*}resources")}
        for item in root.find("{*}build"):
            assert item.get("printable", "1") == "1"
            obj = objects[item.get("objectid")]
            shift = offset(item)
            if obj.find("{*}components") is not None:
                (component,) = obj.find("{*}components")
                shift = [a + b for a, b in zip(shift, offset(component))]
                sub = next(v for k, v in component.items() if k.endswith("}path"))
                (obj,) = ET.fromstring(f.read(sub.lstrip("/"))).find("{*}resources")
                assert component.get("objectid") == obj.get("id")
            yield Counter(mesh_triangles(obj.find("{*}mesh"), shift))


def verify(path, parts):
    expected = [Counter(map(signature, p.faces)) for p in parts]
    if path.suffix == ".stl":
        data = path.read_bytes()
        assert len(data) == 84 + 50 * struct.unpack_from("<I", data, 80)[0]
        triangles = [
            signature((v[3:6], v[6:9], v[9:12])) for v in struct.iter_unpack("<12fH", data[84:])
        ]
        assert Counter(triangles) == sum(expected, Counter()), path
    else:
        actual = list(read_3mf(path))
        assert len(actual) == len(parts), path
        for p, want, got in zip(parts, expected, actual):
            assert want == got, (
                path,
                p.name,
                list((want - got).keys())[:1],
                list((got - want).keys())[:1],
            )
