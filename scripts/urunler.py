"""Denenecek esyalar (parametrik, gercek olculer). On yuz -Y'ye bakar, taban z=0, orta x=y=0. Birim metre.
Malzeme adlari = degistirilebilir parcalar (kumas, kapak, tezgah...). Yeni esya: fonksiyon yaz + LISTE'ye satir ekle."""
import math

import bmesh
from mathutils import Matrix, Vector, noise

from lib import _finish, arch, at, box, cyl, frame, lathe, mat, plate, prism, rrect, tilt, tube

for _n, _c, _r, _m in [("kumas", "#b9b8b4", .95, 0), ("kumas2", "#e6e0d4", .95, 0), ("kapak", "#d8d4cb", .4, 0), ("ustkapak", "#d8d4cb", .4, 0), ("govde", "#eceae5", .5, 0), ("tezgah", "#e4e2dd", .15, 0), ("ayak", "#1d1d1e", .4, .3), ("ahsap", "#b88f5c", .4, 0), ("metal", "#c9cbcd", .16, 1), ("siyahmetal", "#1d1d1e", .4, .3), ("celik", "#b4b6b8", .33, 1),
                       ("siyah", "#0b0b0c", .07, 0), ("plastik", "#e9e9e7", .35, 0), ("cam", "#ffffff", .02, 0), ("ayna", "#e4e7e8", .02, 1), ("seramik", "#f3f3f0", .06, 0), ("beyaz", "#eceae5", .85, 0), ("ekran", "#060607", .1, 0), ("isik", "#ffe2b8", .5, 0), ("hali", "#cbbda5", 1, 0), ("tul", "#f6f4ef", .9, 0), ("ara", "#eeeeea", .2, 0), ("perde", "#c9b99f", .95, 0)]:
    mat(_n, _c, _r, _m)


# ---------------------------------------------------------------- yumusak sekiller
def minder(ad, x0, y0, z0, x1, y1, z1, m, r=.05, puf=(.0, .0, .03), n=14, kir=.002, kose=0.0, f=5.0):
    """Yuvarlak kenarli, sismis doseme parcasi. puf: x,y,z yonlerinde sisme; kose: kenar ortasi ice cekilir (kirlent)."""
    h = Vector(((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)); c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); r = min(r, min(h) * .98); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=n, use_grid_fill=True)
    uv = bm.loops.layers.uv.new("UVMap"); s = {}
    for v in bm.verts:
        q = Vector([math.copysign(1 - (1 - abs(a)) ** 1.55, a) for a in v.co]); p = Vector([q[i] * h[i] for i in range(3)]); ic = Vector([max(-(h[i] - r), min(h[i] - r, p[i])) for i in range(3)]); d = p - ic
        nr = d.normalized() if d.length > 1e-9 else Vector((0, 0, 1)); p = ic + nr * r if d.length > 1e-9 else p; g = [1 - abs(a) ** 2.6 for a in q]
        p += Vector((q.x * puf[0] * g[1] * g[2], q.y * puf[1] * g[0] * g[2], q.z * puf[2] * g[0] * g[1]))
        if kose: p.x *= 1 - kose * g[1]; p.y *= 1 - kose * g[0]
        k = noise.noise((p + c) * f) + .5 * noise.noise((p + c) * f * 2.7); p += nr * k * kir * (1 + 1.6 * max(abs(q.x) * abs(q.y), abs(q.x) * abs(q.z))); v.co = p + c
    bm.normal_update()
    for fc in bm.faces:
        a = max(range(3), key=lambda i: abs(fc.normal[i]))
        for l in fc.loops: p = l.vert.co; l[uv].uv = [(p.y, p.z), (p.x, p.z), (p.x, p.y)][a]
    return _finish(ad, bm, m, 0, smooth=True, uv=False)


def kirlent(x, y, z, m, g=.45, don=0, yat=-18, k=.13):
    with at(x, y, don, z), tilt("X", yat): minder("kirlent", -g / 2, -.02, 0, g / 2, .02, g, m, .018, (0, k / 2 - .02, 0), 16, .004, .045, 9)


def ayaklar(w, d, h, m="ayak", r=.014, ic=.07, r2=None):
    for sx in (-1, 1):
        for sy in (-1, 1): cyl("ayak", (sx * (w / 2 - ic), sy * (d / 2 - ic), 0), r2 or r * .75, h, m, seg=20, r2=r)


def loft(ad, halkalar, m, alt=True, ust=True, ters=False):
    bm = bmesh.new(); H = [[bm.verts.new(p) for p in h] for h in halkalar]; n = len(H[0])
    for a, b in zip(H, H[1:]):
        for i in range(n): bm.faces.new([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]])
    if alt: bm.faces.new(H[0][::-1])
    if ust: bm.faces.new(H[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if ters: bm.faces.ensure_lookup_table(); bm.normal_update(); (bm.faces[-1].normal.z < 0) and bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return _finish(ad, bm, m, 0, smooth=True)


# ---------------------------------------------------------------- oturma
def koltuk(w=2.3, kisi=3, d=.95, kol=.16, sez=0, sirt=.80, otur=.45, ince=False, kir=2):
    """sez: sag tarafta uzanma (sezlong) derinligi."""
    a = .13; ayaklar(w - .1, d - .1, a + .02, r=.016); ys, yb = -d / 2, d / 2; xi0, xi1 = -w / 2 + kol, w / 2 - kol
    minder("kasa", -w / 2 + .01, ys + .03, a, w / 2 - .01, yb, a + .17, "kumas", .03, (0, 0, .0), 10, .001)
    if sez: minder("kasa2", xi1 - .92 + kol, ys - sez, a, w / 2 - .01, ys + .1, a + .17, "kumas", .03, (0, 0, 0), 10, .001)
    minder("sirt", -w / 2 + .02, yb - .20, a + .02, w / 2 - .02, yb, sirt - .08, "kumas", .05, (0, .01, .0), 12, .0015)
    minder("kol_sol", -w / 2, ys + .01, a, -w / 2 + kol, yb - .01, otur + .15, "kumas", .045, (.012, .01, .012), 12, .0018)
    if sez: minder("kol_sag", w / 2 - kol, ys + .01 - 0, a, w / 2, yb - .01, otur + .15, "kumas", .045, (.012, .01, .012), 12, .0018)
    else: minder("kol_sag", w / 2 - kol, ys + .01, a, w / 2, yb - .01, otur + .15, "kumas", .045, (.012, .01, .012), 12, .0018)
    sag = xi1 - (.92 - kol) if sez else xi1; k = kisi - (1 if sez else 0); g = (sag - xi0) / k
    for i in range(k):
        x = xi0 + i * g; minder(f"oturak{i}", x + .003, ys, a + .165, x + g - .003, yb - .16, otur, "kumas", .045, (.006, .018, .022), 16, .0028); _sirt(x, g, yb, otur, sirt)
    if sez: minder("oturak_s", sag + .003, ys - sez, a + .165, xi1 + kol - .004 if False else xi1 - .003, yb - .16, otur, "kumas", .045, (.006, .018, .022), 18, .0028); minder("oturak_su", xi1 - .02, ys - sez, a + .165, w / 2 - .012, ys + .02, otur, "kumas", .045, (.0, .012, .016), 12, .0022); _sirt(sag, xi1 - sag, yb, otur, sirt)
    if kir: kirlent(xi0 + .24, yb - .44, otur + .005, "kumas2", .45, 14, -20)
    if kir > 1: kirlent(xi1 - .24, yb - .43, otur + .005, "kumas2", .42, -10, -20)


def _sirt(x, g, yb, otur, sirt):
    with at(x + g / 2, yb - .27, 0, otur - .015), tilt("X", -11): minder("sirtm", -g / 2 + .004, -.095, 0, g / 2 - .004, .095, sirt - otur + .05, "kumas", .06, (.004, .05, .012), 16, .0035)


def berjer():
    ayaklar(.62, .62, .17, "ahsap", .017, .03)
    minder("oturak", -.29, -.36, .30, .29, .26, .46, "kumas", .05, (.004, .02, .025), 16, .0025); minder("kasa", -.31, -.30, .16, .31, .33, .31, "kumas", .04, (0, 0, 0), 10, .001)
    with at(0, .24, 0, .30), tilt("X", -13): minder("sirt", -.31, -.02, 0, .31, .13, .52, "kumas", .06, (.01, .025, .02), 16, .0025)
    for s in (-1, 1): minder("kol", s * .30, -.32, .20, s * .385, .32, .60, "kumas", .04, (.012, .01, .012), 12, .002) if s > 0 else minder("kol", -.385, -.32, .20, -.30, .32, .60, "kumas", .04, (.012, .01, .012), 12, .002)
    kirlent(0, .09, .465, "kumas2", .38, 6, -20, .11)


def sandalye():
    for sx in (-1, 1):
        tube("on", [(sx * .18, -.17, .44), (sx * .21, -.22, 0)], .011, "ayak"); tube("arka", [(sx * .17, .17, .44), (sx * .20, .24, 0)], .011, "ayak")
    minder("oturak", -.23, -.23, .43, .23, .22, .50, "kumas", .034, (.004, .006, .012), 14, .0015)
    with at(0, .20, 0, .47), tilt("X", -9): minder("sirt", -.22, -.012, .06, .22, .035, .40, "kumas", .022, (.0, .010, .01), 14, .0012)
    for s in (-1, 1): tube("dik", [(s * .12, .19, .44), (s * .12, .255, .62)], .009, "ayak")


def puf(): lathe("puf", [(0, .02), (.20, .02), (.235, .05), (.255, .13), (.26, .22), (.25, .33), (.225, .385), (.17, .41), (.08, .42), (0, .422)], "kumas"); tube("biye", [(.246 * math.cos(math.pi * i / 24), .246 * math.sin(math.pi * i / 24), .345) for i in range(49)], .005, "kumas", bend=.001, res=3)


# ---------------------------------------------------------------- masa, sehpa, dolap
def masa(w=1.6, d=.9, h=.75, t=.03, ust="ahsap"):
    prism("tabla", rrect(-w / 2, -d / 2, w / 2, d / 2, .04), h - t, h, ust, .006, 3, "x"); box("kusak", -w / 2 + .12, -d / 2 + .1, h - t - .05, w / 2 - .12, d / 2 - .1, h - t, "ayak", .003)
    for sx in (-1, 1):
        x = sx * (w / 2 - .22); tube("bacak", [(x - .0, -d / 2 + .08, 0), (x, -d / 2 + .16, h - t - .012), (x, d / 2 - .16, h - t - .012), (x, d / 2 - .08, 0)], .017, "ayak", .06)


def sehpa(w=1.1, d=.6):
    prism("tabla", rrect(-w / 2, -d / 2, w / 2, d / 2, .05), .36, .385, "tezgah", .006, 3, "x"); prism("raf", rrect(-w / 2 + .09, -d / 2 + .07, w / 2 - .09, d / 2 - .07, .03), .13, .148, "ahsap", .003, 2, "x")
    for sx in (-1, 1):
        for sy in (-1, 1): box("ayak", sx * (w / 2 - .075) - .012, sy * (d / 2 - .055) - .012, 0, sx * (w / 2 - .075) + .012, sy * (d / 2 - .055) + .012, .36, "ayak", .003)


KULP = .19


def kapak(x0, z0, x1, z1, y, stil="duz", kulp=None, m="kapak", grain="z", t=.019):
    """y: govdenin on yuzu; kapak y-t..y. kulp: 'sol','sag','ust','alt' veya None (kulpsuz)."""
    a = .0016; x0, x1, z0, z1 = x0 + a, x1 - a, z0 + a, z1 - a
    if stil == "cerceve" and min(x1 - x0, z1 - z0) > .2:
        frame("kpk", x0, z0, x1, z1, .068, y - t, y, m, .0018); box("kpk_ic", x0 + .066, y - t + .009, z0 + .066, x1 - .066, y, z1 - .066, m, .0005)
        for q in ((x0 + .068, z0 + .068, x1 - .068, z0 + .074), ): pass
    else: box("kpk", x0, y - t, z0, x1, y, z1, m, .0016, grain=grain)
    if kulp:
        yk = y - t - .028
        if kulp in ("sol", "sag"):
            x = x0 + .035 if kulp == "sol" else x1 - .035; zc = z1 - .16 if z0 < .5 else z0 + .16
            if z1 - z0 > 1.3: zc = 1.05
            tube("kulp", [(x, y - t, zc - KULP / 2), (x, yk, zc - KULP / 2), (x, yk, zc + KULP / 2), (x, y - t, zc + KULP / 2)], .0048, "ayak", .012)
        else:
            z = z1 - .035 if kulp == "ust" else z0 + .035; c = (x0 + x1) / 2; tube("kulp", [(c - KULP / 2, y - t, z), (c - KULP / 2, yk, z), (c + KULP / 2, yk, z), (c + KULP / 2, y - t, z)], .0048, "ayak", .012)


def dolap(w=1.5, d=.58, h=2.2, n=3, stil="duz", surgu=False, baza=.08):
    box("baza", -w / 2 + .01, -d / 2 + .05, 0, w / 2 - .01, d / 2, baza, "kapak", .001); y = -d / 2 + .02; box("govde", -w / 2, y, baza, w / 2, d / 2, h, "govde", .001)
    for s in (-1, 1): box("yan", s * w / 2, y - .02, 0, s * (w / 2 + .018), d / 2, h, "kapak", .001)
    box("ust", -w / 2 - .018, y - .02, h, w / 2 + .018, d / 2, h + .018, "kapak", .001, grain="x"); g = w / n
    for i in range(n):
        x = -w / 2 + i * g
        if surgu: yy = y + (.0 if i % 2 else -.022); box("kpk", x - (.01 if i else 0), yy - .019, baza + .01, x + g + (.01 if i < n - 1 else 0), yy, h - .005, ("ayna" if i == 1 and n > 2 else "kapak"), .0015); [box("profil", q, yy - .023, baza + .01, q + .012, yy + .001, h - .005, "ayak", .001) for q in (x - (.01 if i else 0), x + g - .012 + (.01 if i < n - 1 else 0))]
        else: kapak(x, baza, x + g, h, y, stil, ("sag" if i % 2 == 0 else "sol"))


def komodin():
    ayaklar(.46, .38, .16, "ayak", .012, .04); box("govde", -.235, -.18, .15, .235, .20, .50, "kapak", .003, grain="x"); kapak(-.225, .16, .225, .325, -.18, kulp=None, grain="x"); kapak(-.225, .325, .225, .49, -.18, kulp=None, grain="x")
    for z in (.31, .475): box("tut", -.06, -.206, z - .006, .06, -.197, z + .006, "ayak", .002)


def sifonyer(w=1.2, n=3):
    ayaklar(w, .45, .14, "ayak", .014, .06); box("govde", -w / 2, -.21, .13, w / 2, .235, .82, "kapak", .003, grain="x"); h = .67 / n
    for i in range(n):
        for s in (-1, 1): z = .14 + i * h; kapak(min(0, s * (w / 2 - .01)), z, max(0, s * (w / 2 - .01)), z + h, -.21, grain="x"); box("tut", s * w / 4 - .07, -.237, z + h - .025, s * w / 4 + .07, -.228, z + h - .013, "ayak", .002)


def tv_unite(w=1.8):
    box("govde", -w / 2, -.19, .16, w / 2, .20, .50, "kapak", .003, grain="x"); ayaklar(w, .39, .16, "ayak", .015, .10); g = (w - .02) / 3
    for i in range(3):
        x = -w / 2 + .01 + i * g
        if i == 1:
            box("nis", x + .012, -.1915, .175, x + g - .012, -.189, .485, "siyahmetal", .0005); box("raf", x + .012, -.195, .32, x + g - .012, -.188, .336, "kapak", .001, grain="x")
        else:
            box("kpk", x + .002, -.209, .172, x + g - .002, -.19, .488, "kapak", .002, grain="x"); [box("cita", x + .012 + j * .0225, -.2125, .176, x + .022 + j * .0225, -.208, .484, "kapak", .001) for j in range(int((g - .02) / .0225))]


def tv(w, h):
    box("ekran", -w / 2, -.028, 0, w / 2, 0, h, "siyahmetal", .004); box("cam", -w / 2 + .005, -.0295, .012, w / 2 - .005, -.027, h - .005, "ekran", .001); box("aski", -.2, 0, h * .3, .2, .02, h * .7, "siyahmetal", .002)


def kitaplik(w=.8, h=1.9, d=.3):
    for s in (-1, 1): box("yan", s * w / 2, -d / 2, 0, s * (w / 2 - .02), d / 2, h, "kapak", .0015)
    n = 5; box("arka", -w / 2, d / 2 - .008, .06, w / 2, d / 2, h, "kapak", .0005); import random; r = random.Random(4)
    for i in range(n + 1):
        z = .06 + i * (h - .08) / n; box("raf", -w / 2 + .02, -d / 2, z, w / 2 - .02, d / 2 - .008, z + .02, "kapak", .0015, grain="x")
        if i < n and i != 2:
            x = -w / 2 + .035
            while x < w / 2 - .10 - .22 * (i % 2):
                t, hh = r.uniform(.016, .042), r.uniform(.19, .27); box("kitap", x, -d / 2 + .05, z + .02, x + t, d / 2 - .05, z + .02 + hh, r.choice(["beyaz", "kumas2", "siyahmetal", "ahsap", "beyaz", "kumas2"]), .002); x += t + .001


def yatak(w=1.6, l=2.0, bas=1.12):
    y0, y1 = -l / 2 - .02, l / 2; W = w + .10
    for sx in (-1, 1):
        for y in (y0 + .1, y1 - .1): cyl("ayak", (sx * (W / 2 - .09), y, 0), .02, .10, "ayak", seg=20)
    minder("baza", -W / 2, y0 - .03, .09, W / 2, y1, .34, "kumas", .03, (.004, .004, 0), 12, .001); minder("yatak", -w / 2, y0 + .01, .31, w / 2, y1 - .01, .57, "beyaz", .055, (.004, .004, .008), 16, .001)
    n = round(W / .28); g = (W + .06) / n
    for i in range(n): x = -W / 2 - .03 + i * g; minder(f"baslik{i}", x + .0015, y1, .12, x + g - .0015, y1 + .11, bas, "kumas", .03, (.0, .014, .0), 12, .001)
    # yorgan: ustte duz, yanlardan ve ayak ucundan dokulen kivrimli ortu
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); nx, ny = 84, 80; sark = .30; ust = .585; ox = w / 2 + .012; A = ox + sark; yb = y1 - .62; oy = y0 - .005; R = .05

    def kes(s, o):  # s: ortadan uzaklik boyunca yay; o: kenar -> (yatay, dusey, sarkma orani)
        if s <= o - R: return s, 0.0, 0.0
        t = s - (o - R); q = R * math.pi / 2
        if t < q: a = t / R; return o - R + R * math.sin(a), -R * (1 - math.cos(a)), 0.0
        return o + .02 * (t - q), -R - (t - q), (t - q) / sark
    G = []
    for j in range(ny + 1):
        satir = []; sy = -(oy) + sark - (yb - oy + sark) * 0 if False else None; L = (yb - oy) + sark; v = j / ny * L  # v: bastan ayaga
        for i in range(nx + 1):
            u = -A + 2 * A * i / nx; X, zx, tx = kes(abs(u), ox); X = math.copysign(X, u); vy = v; Yd, zy, ty = kes(vy, yb - oy); Y = yb - Yd
            kv = .010 * max(tx, 0) * (1 - min(1, ty * 3)) * math.sin(Y * 27 + 1.6 * math.sin(Y * 6)) ; X += math.copysign(kv + .012 * tx, u); Y -= .010 * ty * (1 - min(1, tx * 3)) * math.sin(X * 24 + 1.4 * math.sin(X * 7)) + .012 * ty
            kk = min(tx, ty); X -= math.copysign(.10 * kk, u); Y += .10 * kk; z = ust + min(zx, zy) if (tx and ty) else ust + zx + zy; d = noise.noise(Vector((X * 3.1, Y * 2.6, 3))) * .014 + noise.noise(Vector((X * 8 + Y * 3, Y * 7, 8))) * .0055; z += d * (1 if zx + zy > -.02 else .3) + .016 * (1 - (abs(u) / A) ** 4) * (1 if not ty else 0)
            satir.append((bm.verts.new((X, Y, max(z, .12))), u, v))
        G.append(satir)
    for a, b in zip(G, G[1:]):
        for i in range(nx):
            f = bm.faces.new([a[i][0], b[i][0], b[i + 1][0], a[i + 1][0]])
            for l, q in zip(f.loops, (a[i], b[i], b[i + 1], a[i + 1])): l[uv].uv = (q[1], q[2])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _finish("yorgan", bm, "kumas2", 0, smooth=True, uv=False); s = o.modifiers.new("k", "SOLIDIFY"); s.thickness = .022; s.offset = -1
    minder("katlama", -ox - .004, yb - .26, ust - .004, ox + .004, yb + .05, ust + .048, "beyaz", .024, (0, .0, .008), 18, .005)
    for s in (-1, 1):
        if w < 1.2 and s > 0: break
        x = 0 if w < 1.2 else s * w / 4
        with at(x, y1 - .20, s * 1.5, .575), tilt("X", 58): minder("yastik", -.34, -.23, -.025, .34, .23, .025, "beyaz", .022, (0, 0, .062), 18, .006, .03, 7)
        if w > 1.2: kirlent(s * .30, y1 - .43, .60, "kumas", .42, -s * 6, -26, .12)


def hali(w, d): minder("hali", -w / 2, -d / 2, 0, w / 2, d / 2, .016, "hali", .007, (0, 0, .001), 40, .0012, 0, 14)


def perde(w=2.4, h=2.5, tul=True):
    def kumasla(ad, x0, x1, y, m, a, k, faz):
        bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); n = int((x1 - x0) * 110); P = []
        for i in range(n + 1): x = x0 + (x1 - x0) * i / n; P.append((x, a * math.sin(x * k + faz + .8 * math.sin(x * 3.1)), i))
        r = [[bm.verts.new((x + .006 * math.sin(z * 3 + x * 9), y + yy * (.75 + .25 * (1 - z / h)) + .004 * math.sin(z * 4 + i), z)) for x, yy, i in P] for z in [.012 + (h - .03) * j / 10 for j in range(11)]]
        for j in range(10):
            for i in range(n):
                f = bm.faces.new([r[j][i], r[j][i + 1], r[j + 1][i + 1], r[j + 1][i]])
                for l, (ii, jj) in zip(f.loops, [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]): l[uv].uv = (ii / n * (x1 - x0) * 1.7, jj * h / 10)
        return _finish(ad, bm, m, 0, smooth=True, uv=False)
    box("korniş", -w / 2 - .05, -.08, h - .02, w / 2 + .05, .06, h + .01, "plastik", .003)
    if tul: kumasla("tul", -w / 2, w / 2, .025, "tul", .024, 62, 0)
    for s in (-1, 1): x0, x1 = sorted((s * w / 2, s * (w / 2 - .19 * w))); kumasla("fon", x0, x1, -.035, "perde", .034, 58, s)


def lambader():
    lathe("taban", [(0, 0), (.15, 0), (.15, .012), (.02, .02), (0, .02)], "ayak"); cyl("dikme", (0, 0, .01), .009, 1.5, "ayak", seg=20); loft("sapka", [[(r * math.cos(2 * math.pi * i / 48), r * math.sin(2 * math.pi * i / 48), z) for i in range(48)] for r, z in ((.19, 1.32), (.15, 1.62))], "kumas2", False, False).modifiers.new("k", "SOLIDIFY").thickness = .002; lathe("ampul", [(0, 1.40), (.03, 1.42), (.035, 1.46), (.02, 1.5), (0, 1.51)], "isik", seg=24)


def sarkit(): cyl("rozans", (0, 0, 1.18), .05, .02, "ayak"); cyl("kablo", (0, 0, .25), .0025, .95, "ayak", seg=10); lathe("sapka", [(.22 * math.sin(i * math.pi / 32), .27 * math.cos(i * math.pi / 32)) for i in range(0, 17)] + [(.216 * math.sin(i * math.pi / 32), .266 * math.cos(i * math.pi / 32)) for i in range(16, -1, -1)], "ayak"); lathe("ampul", [(0, .05), (.04, .07), (.045, .11), (.03, .16), (0, .2)], "isik", seg=24)


# ---------------------------------------------------------------- mutfak
DA, HA, BZ, TZ = .58, .87, .10, .04  # govde derinligi, tezgah alti, baza, tezgah kalinligi


def _alt_govde(w, m="govde", acik=False):
    box("govde", -w / 2, -DA / 2, BZ, w / 2, DA / 2, HA - (.24 if acik else 0), m, .0008)
    if acik: [box("yan", a, -DA / 2, HA - .24, a + .018, DA / 2, HA, m, .0005) for a in (-w / 2, w / 2 - .018)]; [box("on", -w / 2 + .018, a, HA - .24, w / 2 - .018, a + .018, HA, m, .0005) for a in (-DA / 2, DA / 2 - .018)]
    box("baza", -w / 2, -DA / 2 + .05, 0, w / 2, -DA / 2 + .066, BZ, "kapak", .0008, grain="x")


def tezgah(x0, x1, delik=None, y0=None, y1=None, t=TZ, z=HA):
    y0 = -DA / 2 - .035 if y0 is None else y0; y1 = DA / 2 + .015 if y1 is None else y1
    prism("tezgah", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, z + t, "tezgah", .002, 2, None, [delik] if delik else ())


def batarya(x, y, z, h=.34, m="metal"):
    lathe("bat_taban", [(0, 0), (.026, 0), (.026, .01), (.018, .02), (0, .02)], m, (x, y, z), seg=32); tube("bat", [(x, y, z), (x, y, z + h), (x, y - .20, z + h), (x, y - .20, z + h - .09)], .011, m, .095); tube("kol", [(x + .018, y, z + .06), (x + .07, y, z + .085)], .006, m)


def _evye(w, stil, kulp):
    x = min(w / 2 - .05, .28); y0, y1 = -.20, .20; d = rrect(-x, y0, x, y1, .03, 5)
    tezgah(-w / 2, w / 2, d); evye_cukur(x, y0, y1)


def evye_cukur(x=.28, y0=-.20, y1=.20):
    d = rrect(-x, y0, x, y1, .03, 5); z = HA + TZ
    loft("evye", [[(px * s, py * s, zz) for px, py in d] for s, zz in ((1.0, z - .003), (.995, z - .02), (.985, z - .17), (.95, z - .195), (.25, z - .20))], "celik", False, True, True); cyl("gider", (0, 0, z - .2), .04, .003, "metal", seg=32); batarya(0, .235, z)


def altdolap(w=.6, tip="kapak", stil="duz", kulp=True, tz=True):
    _alt_govde(w, acik=tip == "evye"); y = -DA / 2; K = lambda k: k if kulp else None; ust = HA - (0 if kulp else .028)
    if not kulp and tip != "ocak": box("gola", -w / 2, y - .002, HA - .03, w / 2, y + .001, HA, "ayak", .0005)
    if tip == "kapak":
        if w > .55 and w != .6: kapak(-w / 2, BZ, 0, ust, y, stil, K("sag")); kapak(0, BZ, w / 2, ust, y, stil, K("sol"))
        else: kapak(-w / 2, BZ, w / 2, ust, y, stil, K("sag"))
    elif tip == "evye": kapak(-w / 2, BZ, 0, ust, y, stil, K("sag")); kapak(0, BZ, w / 2, ust, y, stil, K("sol"))
    elif tip == "cekmece":
        zz = [BZ, BZ + (ust - BZ) * .39, BZ + (ust - BZ) * .78, ust]
        for a, b in zip(zz, zz[1:]): kapak(-w / 2, a, w / 2, b, y, stil if b - a > .22 else "duz", K("ust"), grain="x")
    elif tip == "bulasik": kapak(-w / 2, BZ, w / 2, ust, y, stil, K("ust"))
    elif tip == "ocak":
        kapak(-w / 2, BZ, w / 2, BZ + .14, y, "duz", None, grain="x"); firin(w - .006, BZ + .145, y); z = HA + TZ
        box("ocak", -.28, -.25, z, .28, .24, z + .006, "siyah", .003)
        for cx, cy, r in ((-.14, -.12, .075), (.14, -.12, .09), (-.14, .11, .09), (.14, .11, .075)): lathe("goz", [(r, 0), (r + .002, 0), (r + .002, .0006), (r, .0006)], "celik", (cx, cy, z + .006), seg=48)
    if tz: _evye(w, stil, kulp) if tip == "evye" else tezgah(-w / 2, w / 2)


def firin(w, z, y, h=.59):
    box("firin", -w / 2, y - .02, z, w / 2, y, z + h, "siyahmetal", .002); box("firin_cam", -w / 2 + .004, y - .024, z + .004, w / 2 - .004, y - .019, z + h - .105, "siyah", .0015); box("panel", -w / 2 + .004, y - .024, z + h - .10, w / 2 - .004, y - .019, z + h - .004, "siyah", .0015)
    for s in (-1, 1): cyl("dugme", (s * .17, y - .024, z + h - .052), .021, -.022, "celik", "y", 32)
    tube("kol", [(-w / 2 + .05, y - .02, z + h - .15), (-w / 2 + .05, y - .06, z + h - .15), (w / 2 - .05, y - .06, z + h - .15), (w / 2 - .05, y - .02, z + h - .15)], .008, "celik", .012)


def ustdolap(w=.6, h=.72, d=.34, stil="duz", kulp=False, yukari=False):
    box("govde", -w / 2, -d / 2, 0, w / 2, d / 2, h, "govde", .0008); n = 1 if w <= .6 else 2; g = w / n
    for i in range(n): kapak(-w / 2 + i * g, 0, -w / 2 + (i + 1) * g, h, -d / 2, stil, ("sag" if i == 0 else "sol") if kulp else None, "ustkapak")
    box("led", -w / 2 + .03, -d / 2 + .04, -.004, w / 2 - .03, -d / 2 + .052, .001, "isik", .0005)


def boydolap(w=.6, h=2.2, tip="kiler", stil="duz", kulp=True):
    box("govde", -w / 2, -DA / 2, BZ, w / 2, DA / 2, h, "govde", .0008); box("baza", -w / 2, -DA / 2 + .05, 0, w / 2, -DA / 2 + .066, BZ, "kapak", .0008); y = -DA / 2; k = "sag" if kulp else None
    if tip == "firin": kapak(-w / 2, BZ, w / 2, .72, y, stil, "ust" if kulp else None); firin(w - .006, .725, y); box("mikro", -w / 2 + .003, y - .022, 1.325, w / 2 - .003, y, 1.70, "siyah", .002); box("mikro_cizgi", w / 2 - .13, y - .0235, 1.34, w / 2 - .127, y - .021, 1.685, "celik", .0002); kapak(-w / 2, 1.705, w / 2, h, y, stil, None)
    else: kapak(-w / 2, BZ, w / 2, 1.45, y, stil, k); kapak(-w / 2, 1.45, w / 2, h, y, stil, None)


def buzdolabi(w=.7, h=1.86, d=.66, m="celik", ikili=False):
    box("govde", -w / 2, -d / 2 + .06, .03, w / 2, d / 2, h, m, .006); z = .72; y = -d / 2
    if ikili:
        for a, b, c, e in ((-w / 2, 0, .75, h), (0, w / 2, .75, h), (-w / 2, 0, .05, .745), (0, w / 2, .05, .745)): box("kapi", a + .002, y, c, b - .002, y + .055, e, m, .008, 3)
        box("oluk", -.012, y + .012, .06, .012, y + .058, h - .01, "siyahmetal", .001); box("oluk2", -w / 2 + .01, y + .02, .742, w / 2 - .01, y + .058, .753, "siyahmetal", .001)
    else:
        box("kapi_ust", -w / 2, y, z + .004, w / 2, y + .055, h, m, .010, 3); box("kapi_alt", -w / 2, y, .05, w / 2, y + .055, z - .004, m, .010, 3); box("oluk", -w / 2 + .012, y + .012, z - .012, w / 2 - .012, y + .06, z + .012, "siyahmetal", .001)
        for a, b in ((z + .08, z + .62), (z - .50, z - .06)): tube("kol", [(-w / 2 + .045, y, a), (-w / 2 + .045, y - .04, a), (-w / 2 + .045, y - .04, b), (-w / 2 + .045, y, b)], .009, "celik", .014)
    box("altlik", -w / 2 + .03, y + .07, 0, w / 2 - .03, d / 2 - .03, .04, "siyahmetal", .002)


def davlumbaz(w=.6): box("alt", -w / 2, -.25, 0, w / 2, .25, .045, "celik", .003); box("cam", -w / 2 + .03, -.22, -.002, w / 2 - .03, .21, .001, "siyahmetal", .0005); box("baca", -.13, -.02, .045, .13, .25, .75, "celik", .002); box("tus", -.09, -.2515, .015, .09, -.249, .03, "siyah", .0003)


def ada(w=1.8, d=.9, stil="duz"):
    box("govde", -w / 2 + .02, -.25, BZ, w / 2 - .02, .33, HA, "kapak", .001); box("baza", -w / 2 + .06, -.20, 0, w / 2 - .06, .28, BZ, "kapak", .001); g = (w - .04) / 3
    for i in range(3):
        for a, b in ((BZ, .40), (.40, .70), (.70, HA)): x = -w / 2 + .02 + i * g; kapak(x, a, x + g, b, -.25, "duz", "ust", grain="x")
    for s in (-1, 1): box("yan", s * w / 2, -.27, 0, s * (w / 2 - .02), .33, HA, "kapak", .001)
    prism("tezgah", rrect(-w / 2 - .02, -.30, w / 2 + .02, d - .30, .008, 3), HA, HA + TZ, "tezgah", .003, 2, None)


# ---------------------------------------------------------------- banyo
def D(w, d, n=48, us=2.6):  # klozet/lavabo dis hatti: arkasi duz, onu oval. y: 0 (duvar) .. -d
    p = []
    for i in range(n):
        a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); e = 2 / (us if s > 0 else 2.15); p.append((math.copysign(abs(c) ** e, c) * w / 2, math.copysign(abs(s) ** (e if s < 0 else .45), s) * d / 2 - d / 2))
    return p


def klozet():
    y0 = .27; dis = [(.24, .30, .06), (.27, .36, .10), (.33, .44, .20), (.355, .51, .32), (.36, .535, .385), (.36, .54, .40), (.35, .53, .405)]; H = [[(x, y + y0, z) for x, y in D(w, d)] for w, d, z in dis]
    ic = [(.25, .36, .40), (.245, .355, .37), (.19, .27, .25), (.10, .12, .19)]; H += [[(x, y + y0 - .115, z) for x, y in D(w, d, us=2.2)] for w, d, z in ic]; loft("klozet", H, "seramik")
    k = [(x, y + y0 - .05) for x, y in D(.365, .49)]; prism("kapak", k, .41, .428, "seramik", .008, 4); prism("oturak", k, .404, .411, "seramik", .002, 2); box("mentese", -.10, y0 - .055, .405, .10, y0 - .03, .43, "seramik", .006)
    box("panel", -.12, y0 - .012, .92, .12, y0, 1.08, "metal", .003); [box("tus", a, y0 - .016, .935, b, y0 - .011, 1.065, "metal", .002) for a, b in ((-.11, .02), (.024, .11))]


def lavabo(w=.8, d=.46, stil="duz"):
    y1 = d / 2; box("govde", -w / 2, -d / 2 + .02, .42, w / 2, y1, .75, "kapak", .001); ym = -d / 2 + .02; kapak(-w / 2, .42, w / 2, .62, ym, "duz", None, grain="x"); kapak(-w / 2, .62, w / 2, .81, ym, "duz", None, grain="x"); box("gola", -w / 2 + .003, ym - .003, .612, w / 2 - .003, ym + .001, .628, "ayak", .0005)
    k = rrect(-w / 2 - .005, -d / 2 - .005, w / 2 + .005, y1, .02, 5); ic = rrect(-w / 2 + .10, -d / 2 + .05, w / 2 - .10, y1 - .13, .06, 5); z = .87
    bm_h = [k, ic]; prism("govde2", [(-w / 2, -d / 2 + .02), (w / 2, -d / 2 + .02), (w / 2, y1), (-w / 2, y1)], .75, .82, "kapak", .0005, 1, "z", [ic]); prism("lavabo", k, .82, z, "seramik", .006, 3, None, [ic]); cx, cy = 0, (-d / 2 + .05 + y1 - .13) / 2
    loft("tekne", [[(cx + (x - cx) * s, cy + (y - cy) * s, zz) for x, y in ic] for s, zz in ((1.004, z - .004), (.985, z - .03), (.93, z - .085), (.80, z - .105), (.12, z - .112))], "seramik", False, True, True); cyl("gider", (cx, cy, z - .112), .022, .003, "metal", seg=32); batarya(0, y1 - .065, z, .13, "ayak")


def ayna(w=.8, h=.9): box("arka", -w / 2 + .03, -.02, .03, w / 2 - .03, 0, h - .03, "siyahmetal", .001); plate("ayna", rrect(-w / 2, 0, w / 2, h, .04), -.026, -.02, "ayna", .001); [box("led", a, -.0195, .035, b, -.0175, h - .035, "isik", .0003) for a, b in ((-w / 2 + .022, -w / 2 + .029), (w / 2 - .029, w / 2 - .022))]


def dus(w=.9, d=.9):
    """Sol-arka kosede duran, on ve sag yani cam dusakabin."""
    box("tekne_alt", -w / 2, -d / 2, 0, w / 2, d / 2, .03, "seramik", .004); frame_ = [(-w / 2, -d / 2, w / 2, -d / 2 + .05), (-w / 2, d / 2 - .04, w / 2, d / 2), (-w / 2, -d / 2, -w / 2 + .04, d / 2), (w / 2 - .05, -d / 2, w / 2, d / 2)]
    for a, b, c, e in frame_: box("tekne", a, b, .03, c, e, .045, "seramik", .005)
    box("gider", -.3 * w, d / 2 - .10, .03, .3 * w, d / 2 - .06, .032, "celik", .0005)
    for a, b, c, e in ((-w / 2 + .01, -d / 2 + .02, -.02 * w, -d / 2 + .026), (-.06 * w, -d / 2 + .034, w / 2 - .012, -d / 2 + .040), (w / 2 - .026, -d / 2 + .02, w / 2 - .020, d / 2 - .002)): box("cam", a, b, .05, c, e, 1.95, "cam", 0)
    for a, b, c, e in ((-w / 2, -d / 2 + .012, w / 2 - .01, -d / 2 + .045), (w / 2 - .036, -d / 2 + .012, w / 2 - .01, d / 2)):
        for z in (.045, 1.94): box("ray", a, b, z, c, e, z + .022, "ayak", .002)
    for x, y in ((-w / 2 + .008, -d / 2 + .028), (w / 2 - .023, -d / 2 + .028), (w / 2 - .023, d / 2 - .01)): box("dikme", x - .011, y - .014, .045, x + .011, y + .014, 1.96, "ayak", .002)
    x = -.05; yy = d / 2 - .03; tube("kolon", [(x, yy, 1.0), (x, yy, 2.05), (x, yy - .36, 2.05), (x, yy - .36, 2.0)], .010, "ayak", .06); cyl("tepe", (x, yy - .36, 1.985), .12, .012, "ayak", seg=64); box("bat", x - .14, yy - .03, .99, x + .14, yy + .015, 1.03, "ayak", .012, 4); tube("hortum", [(x + .1, yy - .02, .99), (x + .12, yy - .06, .62), (x + .03, yy - .05, .60), (x + .02, yy - .04, 1.5)], .006, "ayak", .08); cyl("el_dus", (x + .02, yy - .065, 1.45), .013, .20, "ayak", seg=24)


def kuvet(w=1.7, d=.75, h=.58):
    k = rrect(-w / 2, -d / 2, w / 2, d / 2, .02, 6); q = rrect(-w / 2 + .07, -d / 2 + .07, w / 2 - .07, d / 2 - .07, .16, 6)
    loft("kuvet", [[(x, y, z) for x, y in k] for z in (0, .01, h - .008)] + [[(x * .996, y * .992, h) for x, y in k]] + [[(x * s, y * s, z) for x, y in q] for s, z in ((1.0, h), (.985, h - .015), (.94, h - .22), (.88, h - .38), (.80, h - .42), (.15, h - .43))], "seramik"); cyl("gider", (w / 2 - .4, 0, h - .43), .03, .004, "metal", seg=32)
    z = h; y = d / 2 - .035; tube("musluk", [(0, y, z), (0, y, z + .12), (0, y - .16, z + .12), (0, y - .16, z + .09)], .013, "ayak", .03); [cyl("vana", (s * .11, y, z), .018, .05, "ayak", seg=32) for s in (-1, 1)]


def makine(renk="plastik"):
    box("govde", -.298, -.27, .012, .298, .28, .848, renk, .008, 3); box("ust", -.3, -.29, .83, .3, .28, .85, renk, .005, 3); z = .44; y = -.27; box("panel", -.294, y - .003, .725, .294, y + .002, .826, renk, .002); box("ekran", -.02, y - .0045, .745, .16, y - .002, .806, "siyah", .002); cyl("dugme", (-.10, y - .003, .775), .028, -.022, "celik", "y", 48); box("cekmece", -.285, y - .005, .74, -.15, y - .002, .812, renk, .003)
    lathe("cerceve", [(.225, 0), (.23, -.012), (.215, -.034), (.165, -.04), (.158, -.03), (.158, 0), (.225, 0)], "celik", (0, y, z), "y", 64)
    lathe("cam", [(.158, 0), (.16, -.028), (.13, -.04), (.08, -.05), (0, -.052)], "siyah", (0, y, z), "y", 64)


def havlupan(w=.5, h=1.2):
    for s in (-1, 1): tube("dik", [(s * w / 2, -.05, 0), (s * w / 2, -.05, h)], .014, "ayak")
    for i in range(16):
        if i in (5, 11): continue
        z = .05 + i * (h - .1) / 15; tube("yatay", [(-w / 2, -.05, z), (w / 2, -.05, z)], .009, "ayak", res=4)
    for s in (-1, 1): [cyl("bag", (s * w / 2, -.05, z), .008, .05, "ayak", "y", 16) for z in (.1, h - .1)]


# ---------------------------------------------------------------- liste
P = lambda ad, sinif, mal: {"ad": ad, "sinif": sinif, "mal": mal}
KM = lambda a="kb9b8b4rou", b="ke6e0d4rou": {"kumas": P("Kumaş", "kumas", a), "kumas2": P("Yastık", "kumas", b)}
AY = {"ayak": P("Ayak / kulp", "ayak", "a1d1d1e")}; AH = {"ahsap": P("Ahşap", "dolap", "m19")}
KP = lambda m="m19": {"kapak": P("Kapak", "dolap", m)}
MU = lambda m="rcfc3b2", t="m20": {"kapak": P("Kapak", "dolap", m), "tezgah": P("Tezgah", "tezgah", t), **AY}
LISTE = [
    # id, ad, grup, cizim, parcalar, ek
    ("koltuk3", "Üçlü koltuk 230", "Oturma", lambda: koltuk(), {**KM(), **AY}, {}),
    ("koltuk2", "İkili koltuk 175", "Oturma", lambda: koltuk(1.75, 2), {**KM(), **AY}, {}),
    ("kose_sag", "Köşe koltuk 290×165", "Oturma", lambda: koltuk(2.9, 3, sez=.70), {**KM("kebe4d6cur", "kcdbfa8cur"), **AY}, {}),
    ("berjer", "Berjer", "Oturma", berjer, {**KM("k1f5b4bvel"), **AH}, {}),
    ("puf", "Puf", "Oturma", puf, {"kumas": P("Kumaş", "kumas", "kcdbfa8cur")}, {}),
    ("sandalye", "Yemek sandalyesi", "Oturma", sandalye, {"kumas": P("Kumaş", "kumas", "kc9b99frou"), **AY}, {}),
    ("masa160", "Yemek masası 160×90", "Masa ve sehpa", lambda: masa(), {**AH, **AY}, {}),
    ("masa120", "Mutfak masası 120×75", "Masa ve sehpa", lambda: masa(1.2, .75), {**AH, **AY}, {}),
    ("sehpa110", "Orta sehpa 110×60", "Masa ve sehpa", lambda: sehpa(), {"tezgah": P("Üst tabla", "tezgah", "m21"), **AH, **AY}, {}),
    ("tvunite", "TV ünitesi 180", "Salon dolapları", lambda: tv_unite(), {**KP(), **AY}, {}),
    ("tv55", "Televizyon 55 inç", "Salon dolapları", lambda: tv(1.23, .71), {}, {"yuk": 1.0}),
    ("tv65", "Televizyon 65 inç", "Salon dolapları", lambda: tv(1.45, .83), {}, {"yuk": .95}),
    ("kitaplik", "Kitaplık 80×190", "Salon dolapları", lambda: kitaplik(), KP(), {}),
    ("yatak160", "Çift kişilik yatak 160×200", "Yatak odası", lambda: yatak(), KM("kc9b99frou", "kb9b8b4rou"), {}),
    ("yatak180", "Çift kişilik yatak 180×200", "Yatak odası", lambda: yatak(1.8), KM("k5a5b5erou", "ke6e0d4rou"), {}),
    ("yatak90", "Tek kişilik yatak 90×200", "Yatak odası", lambda: yatak(.9), KM("k8b957crou", "ke6e0d4rou"), {}),
    ("komodin", "Komodin 47", "Yatak odası", komodin, {**KP(), **AY}, {}),
    ("sifonyer", "Şifonyer 120", "Yatak odası", sifonyer, {**KP(), **AY}, {}),
    ("dolap150", "Gardırop 3 kapaklı 150", "Yatak odası", lambda: dolap(), {**KP("rcfc3b2"), **AY}, {}),
    ("dolap200", "Gardırop 4 kapaklı 200, çerçeveli", "Yatak odası", lambda: dolap(2.0, .58, 2.3, 4, "cerceve"), {**KP("refeeea"), **AY}, {}),
    ("surgulu240", "Sürgülü gardırop 240, aynalı", "Yatak odası", lambda: dolap(2.4, .62, 2.3, 3, surgu=True), {**KP(), **AY}, {}),
    ("hali230", "Halı 160×230", "Halı ve perde", lambda: hali(2.3, 1.6), {"hali": P("Halı", "hali", "he8e0d2")}, {"golge": 0}),
    ("hali300", "Halı 200×300", "Halı ve perde", lambda: hali(3.0, 2.0), {"hali": P("Halı", "hali", "hcbbda5")}, {"golge": 0}),
    ("perde240", "Perde ve tül 240", "Halı ve perde", lambda: perde(), {"perde": P("Fon perde", "kumas", "kc9b99frou")}, {"golge": 0}),
    ("perde170", "Perde ve tül 170", "Halı ve perde", lambda: perde(1.7), {"perde": P("Fon perde", "kumas", "kb9b8b4rou")}, {"golge": 0}),
    ("lambader", "Ayaklı lamba", "Aydınlatma", lambader, {"kumas2": P("Şapka", "kumas", "ke6e0d4rou"), **AY}, {}),
    ("sarkit", "Sarkıt lamba", "Aydınlatma", sarkit, AY, {"tavan": 1, "golge": 0}),
    ("alt60", "Alt dolap 60", "Mutfak dolabı", lambda: altdolap(.6), MU(), {}),
    ("alt80", "Alt dolap 80, çift kapak", "Mutfak dolabı", lambda: altdolap(.8), MU(), {}),
    ("cek60", "Çekmeceli dolap 60", "Mutfak dolabı", lambda: altdolap(.6, "cekmece"), MU(), {}),
    ("cek90", "Çekmeceli dolap 90", "Mutfak dolabı", lambda: altdolap(.9, "cekmece"), MU(), {}),
    ("evye80", "Evyeli dolap 80", "Mutfak dolabı", lambda: altdolap(.8, "evye"), MU(), {}),
    ("ocak60", "Ankastre ocak ve fırın 60", "Mutfak dolabı", lambda: altdolap(.6, "ocak"), {a: b for a, b in MU().items() if a != "ayak"}, {}),
    ("ust60", "Üst dolap 60", "Mutfak dolabı", lambda: ustdolap(.6), {"ustkapak": P("Kapak", "dolap", "refeeea")}, {"yuk": 1.45, "golge": 0}),
    ("ust80", "Üst dolap 80", "Mutfak dolabı", lambda: ustdolap(.8), {"ustkapak": P("Kapak", "dolap", "refeeea")}, {"yuk": 1.45, "golge": 0}),
    ("kiler60", "Boy dolap 60", "Mutfak dolabı", lambda: boydolap(), {**KP("rcfc3b2"), **AY}, {}),
    ("firinkule", "Boy dolap, fırın ve mikrodalga", "Mutfak dolabı", lambda: boydolap(tip="firin"), {**KP("rcfc3b2"), **AY}, {}),
    ("ada180", "Mutfak adası 180×90", "Mutfak dolabı", ada, MU("m19", "m20"), {}),
    ("davlumbaz", "Davlumbaz 60", "Beyaz eşya", davlumbaz, {}, {"yuk": 1.6, "golge": 0}),
    ("buz70", "Buzdolabı 70, inoks", "Beyaz eşya", lambda: buzdolabi(), {}, {}),
    ("buz60", "Buzdolabı 60, beyaz", "Beyaz eşya", lambda: buzdolabi(.6, 1.86, .65, "plastik"), {}, {}),
    ("buz90", "Gardırop tipi buzdolabı 91", "Beyaz eşya", lambda: buzdolabi(.91, 1.85, .72, "celik", True), {}, {}),
    ("camasir", "Çamaşır makinesi 60", "Beyaz eşya", makine, {}, {}),
    ("lavabo80", "Banyo dolabı ve lavabo 80", "Banyo", lambda: lavabo(), {**KP(), "ayak": P("Batarya", "ayak", "ac9cbcd")}, {"yuk": .42}),
    ("lavabo60", "Banyo dolabı ve lavabo 60", "Banyo", lambda: lavabo(.6, .42), {**KP("rcfc3b2"), "ayak": P("Batarya", "ayak", "ac9cbcd")}, {"yuk": .42}),
    ("ayna80", "Işıklı ayna 80×90", "Banyo", lambda: ayna(), {}, {"yuk": 1.05, "golge": 0}),
    ("klozet", "Asma klozet", "Banyo", klozet, {}, {"yuk": .06}),
    ("dus90", "Duşakabin 90×90", "Banyo", lambda: dus(), {"ayak": P("Metal rengi", "ayak", "a1d1d1e")}, {}),
    ("dus120", "Duşakabin 120×80", "Banyo", lambda: dus(1.2, .8), {"ayak": P("Metal rengi", "ayak", "ac9cbcd")}, {}),
    ("kuvet170", "Küvet 170×75", "Banyo", kuvet, {"ayak": P("Batarya", "ayak", "ac9cbcd")}, {}),
    ("havlupan", "Havlupan 50×120", "Banyo", havlupan, {"ayak": P("Renk", "ayak", "a1d1d1e")}, {"yuk": .75, "golge": 0}),
]
HAM = [  # PolyHaven (CC0) ya da indirilen glb/gltf: id, dosya, ad, grup, ek (olcu m: en, derinlik, yukseklik)
    ("yuvarlak_sehpa", "coffee_table_round_01/coffee_table_round_01.gltf", "Yuvarlak mermer sehpa", "Masa ve sehpa", {"kat": .75}),
    ("lounge", "mid_century_lounge_chair/mid_century_lounge_chair.gltf", "Deri dinlenme koltuğu", "Oturma", {"kat": .8}),
    ("konsol", "modern_wooden_cabinet/modern_wooden_cabinet.gltf", "Ceviz konsol", "Salon dolapları", {"kat": .75}),
    ("bitki_buyuk", "pachira_aquatica_01/pachira_aquatica_01.gltf", "Büyük saksı bitkisi", "Süs", {"son": "_d", "enuzun": 1.55, "saksi": 1}),
    ("bitki", "potted_plant_04/potted_plant_04.gltf", "Küçük saksı bitkisi", "Süs", {}),
    ("bitki2", "potted_plant_01/potted_plant_01.gltf", "Saksı bitkisi", "Süs", {}),
    ("vazo", "ceramic_vase_03/ceramic_vase_03.gltf", "Seramik vazo", "Süs", {}),
    ("tablo", "hanging_picture_frame_01/hanging_picture_frame_01.gltf", "Tablo 60×84", "Süs", {"yuk": 1.1, "golge": 0, "cam": "_glass", "resim": "tablo_resim.png"}),
]
