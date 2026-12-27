"""data/house.json -> data/geom.json

Duvarlari kati (solid) olarak kurar. Yontem: plan duzleminde
duvar = dis kontur - odalar; sonra yukseklik bantlarina bolup her bantta
kapi/pencere bosluklarini cikarir. Boolean yok, bu yuzden bozulmaz.
Olcu degisince: house.json'u duzelt, bu dosyayi ve build.py'yi calistir.
"""
import json
import sys
from pathlib import Path

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
EPS = 1e-4


def polys(g):
    if g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    return [p for p in getattr(g, "geoms", []) if isinstance(p, Polygon) and p.area > 1e-6]


def opening_poly(o, depth=0.45):
    """Acikligi duvar kalinligini tamamen kesen bir dikdortgene cevirir."""
    (x0, y0), (x1, y1) = o["p0"], o["p1"]
    if abs(y0 - y1) < abs(x0 - x1):
        return Polygon([(min(x0, x1), y0 - depth), (max(x0, x1), y0 - depth), (max(x0, x1), y0 + depth), (min(x0, x1), y0 + depth)])
    return Polygon([(x0 - depth, min(y0, y1)), (x0 + depth, min(y0, y1)), (x0 + depth, max(y0, y1)), (x0 - depth, max(y0, y1))])


def main():
    h = json.loads((ROOT / "data/house.json").read_text())
    rooms = {r["id"]: orient(Polygon(r["polygon"])) for r in h["rooms"]}
    for a in rooms:
        for b in rooms:
            if a < b and rooms[a].intersection(rooms[b]).area > 1e-3:
                sys.exit(f"HATA: {a} ile {b} ust uste biniyor: {rooms[a].intersection(rooms[b]).area:.3f} m2")
    indoor = {k: v for k, v in rooms.items() if not next(r for r in h["rooms"] if r["id"] == k).get("outdoor")}
    t = h["exterior_wall"]
    outer = unary_union(list(indoor.values())).buffer(t, join_style="mitre")
    outer = outer.buffer(0.30, join_style="mitre").buffer(-0.30, join_style="mitre")
    outer = Polygon(max(polys(outer), key=lambda p: p.area).exterior)
    outer = outer.difference(unary_union([v for k, v in rooms.items() if k not in indoor] or [Polygon()]))
    solid = outer.difference(unary_union(list(indoor.values())))

    H = h["wall_height"]
    ops = []
    for d in h["doors"]:
        ops.append((opening_poly(d), d.get("z0", 0.0), d["height"], d["id"]))
    for w in h["windows"]:
        ops.append((opening_poly(w), w["sill"], w["head"], w["id"]))
    # aciklik yalnizca iki yanindaki odanin arasindaki duvari kesmeli
    cuts = []
    for poly, z0, z1, oid in ops:
        c = [p for p in polys(solid.intersection(poly))]
        mid = poly.centroid
        c.sort(key=lambda p: p.distance(mid))
        if not c:
            sys.exit(f"HATA: {oid} hicbir duvari kesmiyor")
        cuts.append((c[0].buffer(EPS, join_style="mitre"), z0, z1, oid))

    zs = {0.0, H}
    for _, z0, z1, _ in cuts:
        zs |= {z0, z1}
    for r in h["rooms"]:
        if not r.get("outdoor"):
            zs.add(r["ceiling_h"])
        for b in r.get("bands", []):
            zs |= {b["z0"], b["z1"]}
    zs = sorted(z for z in zs if 0 <= z <= H)
    regions = []
    for a, b in zip(zs, zs[1:]):
        m = (a + b) / 2
        c = [p for p, z0, z1, _ in cuts if z0 < m < z1]
        regions.append(solid.difference(unary_union(c)) if c else solid)

    faces = []

    def room_of(px, py):
        p = Point(px, py)
        for k, v in rooms.items():
            if v.buffer(1e-3).contains(p):
                return k
        return None

    def mat(room, m, n):
        if room is None:
            return "exterior"
        r = next(r for r in h["rooms"] if r["id"] == room)
        for b in r.get("bands", []):
            if b["z0"] <= m <= b["z1"] and (not b.get("walls") or wall_dir(n) in b["walls"]):
                return b["mat"]
        return r.get("wall_mat", "wall_paint")

    for (a, b), reg in zip(zip(zs, zs[1:]), regions):
        for p in polys(reg):
            p = orient(p)
            for ring in [p.exterior, *p.interiors]:
                cs = list(ring.coords)
                for (x0, y0), (x1, y1) in zip(cs, cs[1:]):
                    L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
                    if L < 2e-4:
                        continue
                    n = ((y1 - y0) / L, -(x1 - x0) / L)
                    q = ((x0 + x1) / 2 + n[0] * 0.01, (y0 + y1) / 2 + n[1] * 0.01)
                    in_cut = any(c.buffer(0.002).contains(Point(q)) and z0 < (a + b) / 2 < z1 for c, z0, z1, _ in cuts)
                    room = room_of(*q)
                    m = "reveal" if in_cut and room is None else mat(room, (a + b) / 2, n)
                    rr = next((r for r in h["rooms"] if r["id"] == room), {}); wd = wall_dir(n); to = rr.get("tile_off", {}); du = to.get(f"{wd}@{round(x0 if wd in 'EW' else y0, 2)}", to.get(wd, 0))
                    zm = (a + b) / 2
                    zb = next((b["z0"] for b in rr.get("bands", []) if b["z0"] <= zm <= b["z1"]), 0) if m not in ("reveal", "wall_paint", "exterior") else 0   # fayans sirasi kendi bandinin altindan baslar
                    u = lambda x, y: (x if abs(n[1]) > 0.5 else y) - du
                    faces.append({
                        "v": [[x0, y0, a], [x1, y1, a], [x1, y1, b], [x0, y0, b]],
                        "uv": [[u(x0, y0), a - zb], [u(x1, y1), a - zb], [u(x1, y1), b - zb], [u(x0, y0), b - zb]],
                        "m": m, "room": room or "", "n": wall_dir(n),
                    })

    def flat(reg, z, up, m):
        for p in polys(reg):
            for tri in constrained_delaunay_triangles(p).geoms:
                c = list(orient(tri).exterior.coords)[:3]
                if not up:
                    c = c[::-1]
                faces.append({"v": [[x, y, z] for x, y in c], "uv": [[x, y] for x, y in c], "m": m, "room": "", "n": "U" if up else "D"})

    flat(regions[-1], H, True, "wall_top")
    flat(regions[0], 0, False, "exterior")
    for z, lo, hi in zip(zs[1:], regions, regions[1:]):
        flat(lo.difference(hi), z, True, "reveal")
        flat(hi.difference(lo), z, False, "reveal")

    # pervaz ici (pencere/kapi boslugu) yuzleri en yakin odaya yaz: isik haritasi ve boya odayla gitsin
    for f in faces:
        if f["m"] == "reveal":
            c = Point(sum(v[0] for v in f["v"]) / len(f["v"]), sum(v[1] for v in f["v"]) / len(f["v"]))
            k = min(indoor, key=lambda r: indoor[r].distance(c))
            if indoor[k].distance(c) < .30:
                f["room"] = k

    out = {"faces": faces, "outer": [list(c) for c in outer.exterior.coords][:-1], "H": H,
           "cuts": [{"id": i, "bounds": list(c.bounds), "z0": z0, "z1": z1} for c, z0, z1, i in cuts],
           "areas": {k: round(v.area, 2) for k, v in rooms.items()}}
    tmp = ROOT / "data/geom.json.tmp"
    tmp.write_text(json.dumps(out))
    tmp.replace(ROOT / "data/geom.json")
    print("yuz:", len(faces), "| alan:", out["areas"], "| ic toplam:", round(sum(v.area for v in indoor.values()), 1), "| brut:", round(outer.area, 1))


def wall_dir(n):
    """Duvarin baktigi degil, oda icinden bakinca bulundugu yon: N(+Y) E(+X) S W."""
    if abs(n[0]) > abs(n[1]):
        return "E" if n[0] < 0 else "W"
    return "N" if n[1] < 0 else "S"


if __name__ == "__main__":
    main()
