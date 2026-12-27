"""Analiz planini (data/analiz/plan_*.json) modelin okudugu data/house.json'a cevirir.
data/olculer.json varsa (metreyle alinan gercek olculer) en son o uygulanir.
Kullanim: python make_house.py data/analiz/plan_walk.json
"""
import json
import sys
from pathlib import Path

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
TILE = {"wall_h": .252, "border": .077}

# oda -> malzeme. Fayans degistirmek icin burasi (ya da simulasyondaki secici) yeterli.
# zemin UV'si: butun kuru odalarda ayni (dunya y, x) ve ayni kaydirma -> parke kapidan kapiya kesintisiz devam eder (yenileme 2026-12-27).
# Kare karoda eksenleri degistirmek derzleri yerinden oynatmaz.
FIN = {
    "hol": dict(floor_mat="floor_beige", floor_grain="x"), "koridor": dict(floor_mat="floor_beige", floor_grain="x"),
    "salon": dict(floor_mat="laminate", floor_grain="x"),
    "oda1": dict(floor_mat="laminate", floor_grain="x"), "oda2": dict(floor_mat="laminate", floor_grain="x"), "oda3": dict(floor_mat="laminate", floor_grain="x"),
    "mutfak": dict(floor_mat="floor_beige", floor_grain="x", bands=[["kit_beige", 0, 1.0], ["border_kitchen", 1.0, 1.07], ["kit_white", 1.07, 9]]),
    "banyo": dict(floor_mat="floor_blue", bands=[["tile_blue", 0, 1.008], ["border_blue", 1.008, 1.085], ["tile_white", 1.085, 9]]),
    "wc": dict(floor_mat="floor_blue", bands=[["tile_blue", 0, 1.008], ["border_blue", 1.008, 1.085], ["tile_white", 1.085, 9]]),
}
FRAME_LIP = .055  # plandaki kapi olcusu pervaz disindan; net aciklik = - 2*FRAME_LIP


def r3(v):
    return round(float(v), 3)


def rect(a, b):
    return box(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))


def main():
    src = json.loads((ROOT / sys.argv[1]).read_text())
    fixes = ROOT / "data/plan_duzeltme.json"
    fx = json.loads(fixes.read_text()) if fixes.exists() else {}
    H = 2.72
    rooms, beams = [], []
    cols = {}
    for b in src["beams_columns"]:
        kind, note, room = b["kind"], b["drop_or_note"], b["room"]
        if kind == "column":
            cols.setdefault(room, []).append(rect(b["p0"], b["p1"]))
        elif kind == "beam":
            import re
            m = re.search(r"soffit[^0-9]{0,40}?([12]\.\d+)", note)
            beams.append({"room": room, "min": [r3(min(b["p0"][0], b["p1"][0])), r3(min(b["p0"][1], b["p1"][1]))],
                          "max": [r3(max(b["p0"][0], b["p1"][0])), r3(max(b["p0"][1], b["p1"][1]))], "z0": float(m.group(1)) if m else 2.15})
    for r in src["rooms"]:
        if r["id"].startswith(("balkon", "aydin")):
            continue
        p = Polygon(r["polygon"])
        for c in cols.get(r["id"], []):
            p = p.difference(c.buffer(.0005, join_style="mitre"))
        p = p if isinstance(p, Polygon) else max(p.geoms, key=lambda g: g.area)
        p = orient(p.simplify(.002))
        f = FIN[r["id"]]
        q = {"id": r["id"], "name": r["name_tr"], "polygon": [[r3(x), r3(y)] for x, y in p.exterior.coords[:-1]], "ceiling_h": r["ceiling_h"],
             "floor_mat": f["floor_mat"]}
        if f["floor_mat"] in ("floor_beige", "laminate"):
            q["floor_off"] = [.334, 3.837]
        if "floor_grain" in f:
            q["floor_grain"] = f["floor_grain"]
        if "bands" in f:
            q["bands"] = [{"mat": m, "z0": a, "z1": min(b, H)} for m, a, b in f["bands"]]
        rooms.append(q)
    top = {r["id"]: r["ceiling_h"] for r in rooms}
    for b in beams:
        b["z1"] = top[b["room"]]
        f = FIN[b["room"]]
        b["mat"] = f["bands"][-1][0] if "bands" in f else "wall_paint"
    beams += fx.get("beams_add", [])
    for s in src["beams_columns"]:
        if s["kind"] == "shaft":
            p = rect(s["p0"], s["p1"])
            rooms.append({"id": "aydinlik", "name": "Aydinlik", "outdoor": True, "polygon": [[r3(x), r3(y)] for x, y in orient(p).exterior.coords[:-1]], "ceiling_h": H, "floor_mat": "exterior", "wall_mat": "exterior"})

    def shrink(p0, p1, k):
        (x0, y0), (x1, y1) = p0, p1
        L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5
        dx, dy = (x1 - x0) / L * k, (y1 - y0) / L * k
        return [r3(x0 + dx), r3(y0 + dy)], [r3(x1 - dx), r3(y1 - dy)]
    doors, windows = [], []
    for d in src["doors"]:
        balk = "balkon" in d["id"].lower()
        p0, p1 = shrink(d["p0"], d["p1"], 0 if balk else FRAME_LIP)
        doors.append({"id": d["id"], "between": d["between"], "p0": p0, "p1": p1, "height": r3(d["height"] - (0 if balk else FRAME_LIP) + (.01 if not balk else 0)), "hinge": d["hinge_and_swing"], "leaf": d["leaf"]})
    for w in src["windows"]:
        windows.append({"id": w["id"], "room": w["room"], "p0": [r3(c) for c in w["p0"]], "p1": [r3(c) for c in w["p1"]], "sill": w["sill"], "head": w["head"], "layout": w["layout"]})
    out = {"exterior_wall": .22, "wall_height": H, "rooms": rooms, "beams": beams, "doors": doors, "windows": windows,
           "fixtures_hint": [b for b in src["beams_columns"] if b["kind"] in ("fixture", "other")]}
    for path, val in fx.get("set", {}).items():   # "rooms.salon.ceiling_h": 2.7
        t = out
        ks = path.split(".")
        for k in ks[:-1]:
            t = (t[int(k)] if k.isdigit() else next(i for i in t if i["id"] == k)) if isinstance(t, list) else t[k]
        t[ks[-1]] = val
    (ROOT / "data/house.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print("oda", len(rooms), "kapi", len(doors), "pencere", len(windows), "kiris", len(beams))


if __name__ == "__main__":
    main()
