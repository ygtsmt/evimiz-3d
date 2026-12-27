"""Evi kurar -> ev.blend
Kullanim: Blender -b --factory-startup -P scripts/build.py -- [--only mutfak,hol] [--out ev.blend]
"""
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import bpy

import lib
from fixtures import *
from lib import *

ZONES = ["mutfak", "banyo_wc", "hol", "odalar", "yenileme"]


def shell(h, g):
    """Duvarlar, zeminler, tavanlar, kirisler."""
    with group("Yapi"):
        # her odanin duvari ayri nesne: Duvar_<oda> (boya/fayans oda oda degisebilsin), Duvar_dis = dis yuzler, pervaz ici, ust
        by = {}
        for f in g["faces"]:
            by.setdefault(f["room"] or "dis", []).append(f)
        for room, fs in sorted(by.items()):
            names = sorted({f["m"] for f in fs})
            me = bpy.data.meshes.new(f"Duvar_{room}")
            V, F, MI, UV, idx = [], [], [], [], {}
            for f in fs:
                t = []
                for v in f["v"]:
                    k = tuple(round(c, 4) for c in v)
                    if k not in idx:
                        idx[k] = len(V); V.append(k)
                    t.append(idx[k])
                if len(set(t)) < 3:
                    continue
                F.append(t); MI.append(names.index(f["m"])); UV += f["uv"]
            me.from_pydata(V, [], F)
            uv = me.uv_layers.new(name="UVMap")
            uv.data.foreach_set("uv", [c for p in UV for c in p])
            for n in names:
                me.materials.append(M(n))
            me.polygons.foreach_set("material_index", MI)
            lib._coll[-1].objects.link(bpy.data.objects.new(f"Duvar_{room}", me))
        for r in h["rooms"]:
            poly(f"Zemin_{r['id']}", r["polygon"], r.get("floor_z", 0), r["floor_mat"], True, r.get("floor_grain"), r.get("floor_off", [0, 0]), r.get("floor_holes", ()))
            if not r.get("outdoor"):
                poly(f"Tavan_{r['id']}", r["polygon"], r["ceiling_h"], r.get("ceiling_mat", "ceiling_paint"), False)
        for i, b in enumerate(h.get("beams", [])):
            (x0, y0), (x1, y1) = b["min"], b["max"]
            box(f"Kiris_{b['room']}_{i}", x0, y0, b["z0"], x1, y1, b["z1"], b.get("mat", "wall_paint"), .004, grain=None)
        # kapi altlarinda zemin/esik ve doseme
        ox = [p[0] for p in g["outer"]]; oy = [p[1] for p in g["outer"]]
        prism("Doseme", g["outer"], -.16, -.012, "exterior", 0, grain=None, holes=[q for r in h["rooms"] for q in r.get("floor_holes", ())])
        prism("Ust_kapak", g["outer"], h["wall_height"] + .001, h["wall_height"] + .02, "wall_top", 0, grain=None)


def poly(name, pts, z, m, up, grain=None, off=(0, 0), holes=()):
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    me = bpy.data.meshes.new(name)
    tris = tessellate_polygon([[Vector((x, y, 0)) for x, y in lp] for lp in [pts, *holes]]); pts = [p for lp in [pts, *holes] for p in lp]
    F = []
    for t in tris:
        a, b, c = (Vector(pts[i]) for i in t)
        ccw = (b - a).cross(c - a) > 0
        F.append(tuple(t) if ccw == up else tuple(t[::-1]))
    me.from_pydata([(x, y, z) for x, y in pts], [], F)
    uv = me.uv_layers.new(name="UVMap")
    for l in me.loops:
        x, y = pts[l.vertex_index]
        x -= off[0]; y -= off[1]
        uv.data[l.index].uv = (y, x) if grain == "x" else (x, y)
    me.materials.append(M(m))
    o = bpy.data.objects.new(name, me); lib._coll[-1].objects.link(o)
    return o


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = a[a.index("--only") + 1].split(",") if "--only" in a else ZONES
    out = a[a.index("--out") + 1] if "--out" in a else "ev.blend"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    h = json.loads((ROOT / "data/house.json").read_text())
    g = json.loads((ROOT / "data/geom.json").read_text())
    shell(h, g)
    for z in only:
        if z and (ROOT / f"scripts/{z}.py").exists():
            with group(z.capitalize()):
                importlib.import_module(z).build(h)
    import render
    render.setup()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out if Path(out).is_absolute() else ROOT / out), compress=True)
    print("KAYDEDILDI", out, "nesne:", len(bpy.data.objects))


if __name__ == "__main__":
    main()
