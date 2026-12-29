"""Mutfak: dolaplar, tezgah, evye, davlumbaz, kombi, dogal gaz hatti, balkon kapisi + pencere, petek, kartonpiyer, isik.

Butun yerler house.json'dan (oda konturu, kapi/pencere) turetilir. Icerideki sayilar "olcum ekseni"ndedir:
  a = giris duvarindan (B) balkon duvarina (D) dogru metre,  b = evye duvarindan (G) kombi duvarina (K) dogru metre.
E.X / E.Y / E.Z bu degerleri evin guncel olculerine cevirir; oda olcusu degisirse dolaplar kolon ile duvar arasina yeniden oturur.
"""
import math
import random

from mathutils import Vector

import lib
from fixtures import *
from lib import *

# fotograflardaki olcum odasi (20x25 fayans ile olceklendi)
REF = dict(col_a=.50, col_b=.40, end_a=4.18, door_b=1.476, H=2.64)


class Eksen:
    """house.json -> mutfagin koseleri + olcum ekseninden dunya eksenine cevirme."""

    def __init__(s, h):
        s.r = next(r for r in h["rooms"] if r["id"] == "mutfak")
        P = s.r["polygon"]
        xs, ys = [p[0] for p in P], [p[1] for p in P]
        s.xW, s.xE, s.yS, s.yN, s.H = min(xs), max(xs), min(ys), max(ys), s.r["ceiling_h"]
        e = 1e-3
        s.xC = min(p[0] for p in P if abs(p[1] - s.yS) < e)          # guneybati kolonu: dogu yuzu
        s.yC = min(p[1] for p in P if abs(p[0] - s.xW) < e)          # ... kuzey yuzu
        s.xP = max(p[0] for p in P if abs(p[1] - s.yS) < e)          # guneydogu plastiri: bati yuzu
        s.yP = min(p[1] for p in P if abs(p[0] - s.xE) < e)          # ... kuzey yuzu
        bm = [b for b in h["beams"] if b["room"] == "mutfak"]
        s.yB = min([b["min"][1] for b in bm] or [s.yN])
        s.zB = min([b["z0"] for b in bm] or [s.H])
        s.yQ = max(p[1] for p in P if abs(p[0] - s.xW) < e)          # kuzeybati kolonu: guney yuzu (kolon yoksa yN)
        s.xQ = max(p[0] for p in P if abs(p[1] - s.yQ) < e) if s.yN - s.yQ > e else s.xW   # ... dogu yuzu
        d = {k["id"]: k for k in h["doors"] + h["windows"]}
        s.D, s.W, s.K = d["D_balkon_mutfak"], d["W_mutfak"], d["D_mutfak"]
        s.yK = min(s.K["p0"][1], s.K["p1"][1]) - .055                # hol kapisi pervazinin dolap tarafi

    def X(s, a):
        c = REF["col_a"]
        return s.xW + a * (s.xC - s.xW) / c if a < c else s.xC + (a - c) * (s.xE - s.xC) / (REF["end_a"] - c)

    def Y(s, b):
        c = REF["col_b"]
        return s.yS + b * (s.yC - s.yS) / c if b < c else s.yC + (b - c) * (s.yK - s.yC) / (REF["door_b"] - c)

    def Z(s, z):
        return z if z < 1.1 else z * s.H / REF["H"]


# ---------------------------------------------------------------- malzeme
def mats(E):
    # paletteki cab_frame fotografa gore fazla turuncu; ayni doku, olculen renge cekildi
    wood_mat("mutfak_kiraz", "cherry_veneer", "#754839", size=1.1, rot=90, rough=(.26, .42), coat=.22, contrast=2.0)
    wood_mat("mutfak_maun", "oak_veneer_01", "#5f3026", size=1.6, rough=(.28, .45), coat=.3, contrast=1.1)
    # suntalam: palettekinden soluk, damari belli belirsiz; koyu_govde = ocak boslugu yan panosu
    wood_mat("mutfak_suntalam", "cherry_veneer", "#cbb390", size=1.4, rot=90, rough=(.38, .52), contrast=.42)
    wood_mat("mutfak_suntalam_koyu", "cherry_veneer", "#927a63", size=1.4, rot=90, rough=(.38, .52), contrast=.5)
    # tezgahtaki lekeler (dunya konumu, yaricap, renk, kuvvet): on kenarda iki kahverengi, kose tarafinda biri pembe biri gri
    on = E.yS + TB - .003
    mermer_mat("mutfak_mermer", [((E.X(2.66), on, TZ - .008), .020, "#8d7763", .55), ((E.X(2.48), on, TZ - .010), .026, "#83705f", .65), ((E.X(2.02), on, TZ - .014), .014, "#a08c74", .5),
                                 ((E.X(1.10), E.yS + .51, TZ), .050, "#c3aba4", .38), ((E.X(1.15), E.yS + .23, TZ), .046, "#a8adaf", .45)])
    mat("kulp_nikel", "#aaa39a", .33, metal=1.0)
    mat("pirinc_koyu", "#7d6a42", .42, metal=.9)
    mat("pirinc_kararmis", "#3b342a", .55, metal=.7)               # kombi altindaki baglantilar: golgede, kirlenmis
    mat("alci_golgeli", "#a39e99", .8)
    mat("krem_plastik", "#cfc6b4", .38)
    mat("krem_priz", "#dccda9", .35)
    mat("evye_seramik", "#cfc8bd", .16, coat=.35)
    mat("batarya_krom", "#a9adb2", .20, metal=1.0)
    mat("davlumbaz_beyaz", "#e9ebee", .28, coat=.25)
    mat("filtre_alu", "#9ea2a6", .42, metal=1.0, bump=.0008, bump_scale=420)
    mat("siva_beyaz", "#d3cec8", .75, bump=.0009, bump_scale=70, var=.03)
    mat("silikon_kirli", "#a9a49f", .55, bump=.0006, bump_scale=140, var=.12)
    mat("etiket_mavi", "#2f5f8f", .35)
    mat("etiket_lacivert", "#33465a", .35)
    mat("etiket_gri", "#8c9298", .4)
    mat("panel_gri", "#dfe1e2", .3, coat=.2)
    mat("flans_beyaz", "#e6e7e6", .3)
    mat("dolap_golge", "#2a1712", .7)
    mat("kombi_alt", "#3b3b3d", .6)
    mat("lamba_govde", "#eef0f2", .3)
    mat("lamba_akrilik", "#f2f6ff", .4, emit=24.0)
    mat("derz_mermer", "#8b8681", .85)
    mat("derz_silikon", "#aaa6a0", .6)
    glass("cam_buzlu_gri", rough=.56, tint="#e4e7ea")
    mat("evye_derz", "#7b736a", .5, var=.15)
    mat("sunta_kirik", "#5f4632", .9, bump=.0012, bump_scale=300, var=.25)


def mermer_mat(name, lekeler=()):
    """Marmara mermeri: beyaz zemin, tezgah boyunca (dunya X) uzayan yumusak gri damar, bulut gibi leke, cok az sari iz."""
    if name in lib._mats:
        return lib._mats[name]
    m, nt, b = lib._new(name)
    N = nt.nodes.new
    geo = N("ShaderNodeNewGeometry")

    def gurultu(sc, olcek, det, rgh, dist=0):
        mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = olcek; mp.inputs["Rotation"].default_value = (0, 0, math.radians(4))
        nt.links.new(geo.outputs["Position"], mp.inputs[0])
        n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = det
        n.inputs["Roughness"].default_value = rgh; n.inputs["Distortion"].default_value = dist
        nt.links.new(mp.outputs[0], n.inputs["Vector"])
        return n.outputs[0]

    def aralik(x, a, bb, lo, hi):
        r = N("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"
        for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (a, bb, lo, hi)):
            r.inputs[k].default_value = v
        nt.links.new(x, r.inputs[0]); return r.outputs[0]

    def karis(col_a, renk, fac):
        x = N("ShaderNodeMix"); x.data_type = "RGBA"
        nt.links.new(fac, x.inputs[0])
        if isinstance(col_a, str):
            x.inputs[6].default_value = lin(col_a)
        else:
            nt.links.new(col_a, x.inputs[6])
        x.inputs[7].default_value = lin(renk); return x.outputs[2]
    damar = aralik(gurultu(3.0, (1.0, 3.3, 3.3), 7, .60, .9), .50, .70, 0, .72)
    maske = aralik(gurultu(1.9, (1, 1.7, 1), 4, .55, .6), .42, .62, .04, 1)
    c = N("ShaderNodeMath"); c.operation = "MULTIPLY"; nt.links.new(damar, c.inputs[0]); nt.links.new(maske, c.inputs[1])
    col = karis("#e6e7e6", "#9da2a6", c.outputs[0])
    col = karis(col, "#c9cbcc", aralik(gurultu(4.5, (1, 1, 1), 5, .55), .50, .78, 0, .55))
    col = karis(col, "#c9b99c", aralik(gurultu(7.0, (1, 1, 1), 2, .4), .70, .86, 0, .45))
    for p, yc, renk, k in lekeler:
        d = N("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = p
        nt.links.new(geo.outputs["Position"], d.inputs[0])
        t = N("ShaderNodeMath"); t.operation = "MULTIPLY_ADD"; t.inputs[1].default_value = yc * 1.6; t.inputs[2].default_value = -yc * .8      # kenari dagit
        nt.links.new(gurultu(1.1 / yc, (1, 1, 1), 4, .6), t.inputs[0])
        q = N("ShaderNodeMath"); q.operation = "ADD"; nt.links.new(d.outputs["Value"], q.inputs[0]); nt.links.new(t.outputs[0], q.inputs[1])
        col = karis(col, renk, aralik(q.outputs[0], yc * .25, yc * 1.05, k, 0))
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(aralik(gurultu(18, (1, 1, 1), 4, .6), .3, .7, .20, .36), b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = .15; b.inputs["Coat Roughness"].default_value = .15
    return m


# ---------------------------------------------------------------- sekil yardimcilari
def loft(name, rings, m, cap=True, smooth=True):
    """Ayni nokta sayisinda halkalari sirayla birbirine baglar."""
    import bmesh
    bm = bmesh.new()
    R = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(R[0])
    for a, b in zip(R, R[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([a[i], a[j], b[j], b[i]])
    if cap:
        bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return lib._finish(name, bm, m, 0, smooth=smooth)


def superelips(c, u, v, a, b, k=2.0, n=20):
    """c merkez, u/v yonleri, a/b yari eksen, k=2 elips, k buyudukce dikdortgen."""
    o = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = math.cos(t), math.sin(t)
        o.append(tuple(Vector(c) + Vector(u) * (a * math.copysign(abs(x) ** (2 / k), x)) + Vector(v) * (b * math.copysign(abs(y) ** (2 / k), y))))
    return o


def gonye_cerceve(name, x0, z0, x1, z1, prof, y, m, wx, wz):
    """Kapak cercevesi: profil dort kenarda gonyeli doner, damar her kenarin kendi boyunca.
    prof: [(t, h)], t=0 dis kenar .. 1 ic kenar (genislik wx/wz ile carpilir), h: arka yuzden yukseklik."""
    import bmesh
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    off = (hash(round(x0 * 977 + z0 * 463, 3)) % 97) / 97
    P = list(prof) + [prof[0]]
    L = [0]
    for (a, b), (c, d) in zip(P, P[1:]):
        L.append(L[-1] + math.hypot((c - a) * wx, d - b))

    def pt(k, t, hh):
        dx, dz = t * wx, t * wz
        return ((x0 + dx, y + hh, z0 + dz), (x1 - dx, y + hh, z0 + dz), (x1 - dx, y + hh, z1 - dz), (x0 + dx, y + hh, z1 - dz))[k % 4]
    kn = {}
    for k in range(4):
        r = [(bm.verts.new(pt(k, *p)), bm.verts.new(pt(k + 1, *p))) for p in P]
        for i in range(len(P) - 1):
            (a, b), (c, d) = r[i], r[i + 1]
            f = bm.faces.new([a, b, d, c]); f.material_index = 0; kn[f] = k
            for l in f.loops:
                co = l.vert.co
                s = co.x if k % 2 == 0 else co.z
                l[uvl].uv = (off + k * .23 + L[i if l.vert in (a, b) else i + 1], off * 1.7 + s)
    # kapali halka olarak kaynat -> yuz yonleri dogru; sonra gonye kenarlarini ayir ki kose keskin kalsin
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) == 2 and kn[e.link_faces[0]] != kn[e.link_faces[1]]])
    return lib._finish(name, bm, m, 0, smooth=True, uv=False)


# kiraz kaplama MDF kapak profili: dis duzluk, ince kanal, yuvarlak ic pah
KAPAK = [(0, 0), (0, .0165), (.03, .0185), (.50, .0185), (.525, .0158), (.565, .0158), (.59, .0185), (.66, .0196), (.74, .0190),
         (.83, .0168), (.91, .0135), (.965, .0105), (.985, .0085), (1, .0085), (1, 0)]
DUZ = [(0, 0), (0, .0165), (.03, .0185), (.90, .0185), (.96, .0172), (1, .014), (1, 0)]


def kulp(name, x, y, z, L=.112, dikey=True, m="kulp_nikel"):
    """Yay kulp: ortada genis, uclarda ince. (x,y,z) orta noktasi, y kapak yuzeyi."""
    rings, n = [], 20
    u = Vector((0, 0, 1)) if dikey else Vector((1, 0, 0))
    w = Vector((1, 0, 0)) if dikey else Vector((0, 0, 1))
    for i in range(n + 1):
        t = i / n
        q = math.sin(math.pi * t)
        yy = .027 * q ** .62 - .0015
        dt = 1e-3
        a, b = max(0, t - dt), min(1, t + dt)
        T = (u * (L * (b - a)) + Vector((0, 1, 0)) * (.027 * (math.sin(math.pi * b) ** .62 - math.sin(math.pi * a) ** .62 if 0 < a and b < 1 else (.9 if i == 0 else -.9) * .05))).normalized()
        N = T.cross(w).normalized()
        c = Vector((x, y, z)) + u * ((t - .5) * L) + Vector((0, yy, 0))
        rings.append(superelips(c, w, N, .0034 + .0050 * q, .0024 + .0019 * q, 2.4, 14))
    loft(name, rings, m)


def kapak(name, x0, z0, x1, z1, y, sw=.058, sz=None, dolgu="cab_panel", kulp_x=None, kulp_z=None, yatay=False, prof=KAPAK, cam=False):
    """Cerceveli kapak/cekmece onu. y: kapagin arka yuzu (kapak kalinligi ~19 mm odaya dogru)."""
    g = .0012
    x0, x1, z0, z1 = x0 + g, x1 - g, z0 + g, z1 - g
    sz = sz or sw
    gonye_cerceve(name + "_cerceve", x0, z0, x1, z1, prof, y, "mutfak_kiraz", sw, sz)
    a = .004
    if cam:
        box(name + "_cam", x0 + sw - a, y + .003, z0 + sz - a, x1 - sw + a, y + .007, z1 - sz + a, dolgu, 0)
    else:
        box(name + "_panel", x0 + sw - a, y + .001, z0 + sz - a, x1 - sw + a, y + .0072, z1 - sz + a, dolgu, 0)
    if kulp_x is not None:
        kulp(name + "_kulp", kulp_x, y + (.0072 if yatay else .0182), kulp_z, dikey=not yatay, L=.104 if yatay else .112)


def karkas(name, x0, x1, z0, z1, d, raflar=(), arka=.0015, ust=True, geri=.03, yan0=True, yan1=True):
    """Suntalam govde: yan, alt, ust, arka, raflar. y: 0 (duvar) .. d"""
    t, m = .018, "mutfak_suntalam"
    if yan0:
        box(name + "_yan0", x0, arka, z0, x0 + t, d, z1, m, .0008)
    if yan1:
        box(name + "_yan1", x1 - t, arka, z0, x1, d, z1, m, .0008)
    a, b = x0 + (t + .0005 if yan0 else 0), x1 - (t + .0005 if yan1 else 0)
    box(name + "_alt", a, arka, z0, b, d - .001, z0 + t, m, .0008, grain="x")
    if ust:
        box(name + "_ust", a, arka, z1 - t, b, d - .001, z1, m, .0008, grain="x")
    box(name + "_arkalik", a, arka + .001, z0 + t + .0005, b, arka + .005, z1 - (t + .0005 if ust else 0), m, 0)
    for i, z in enumerate(raflar):
        box(f"{name}_raf{i}", a, arka + .006, z, b, d - geri, z + t, m, .0008, grain="x")


def ayak(name, x, y, h):
    """Beyaz plastik ayarli dolap ayagi."""
    lathe(name, [(0, .0005), (.024, .0005), (.026, .003), (.024, .007), (.0145, .011), (.0135, .016), (.0135, h - .006), (.019, h - .004), (.019, h - .0005), (0, h - .0005)], "pvc_white", (x, y, 0), seg=28)


def tac(name, path, z):
    """Dolap ustu tac: alt fitil, ic bukey pah, ust dudak. Yolun SOLU disari."""
    p = [(-.012, z), (.005, z), (.0065, z + .0035), (.005, z + .007), (.009, z + .0095), (.013, z + .0125)]
    p += [(.013 + .029 * (1 - math.cos(math.radians(a))), z + .0125 + .030 * math.sin(math.radians(a))) for a in range(12, 91, 13)]
    p += [(.044, z + .0435), (.0475, z + .046), (.049, z + .050), (.049, z + .058), (.047, z + .060), (-.012, z + .060)]
    sweep(name, path, p, "mutfak_kiraz", grain="x", smooth=True)


def isik_bandi(name, path, z0, zust, h=.070, arka=.0148):
    """Dolap altindaki profilli isik bandi. Yolun SOLU disari, on yuz d=0. Alttan uste: duz serit, ince oluk, fitil, ic bukey oyuk, ust dudak.
    h: citanin tam boyu; zust'un ustunde kalan kisim (kapagin arkasinda) kesilir."""
    q = [(0, .001), (0, .385), (-.0022, .40), (-.0024, .435), (-.0004, .455), (.0016, .490), (.0022, .530), (.0014, .570), (-.0008, .600), (-.0010, .620)]
    q += [(-.0010 - .0082 * math.sin(math.pi * i / 9) ** .8, .620 + .27 * i / 9) for i in range(1, 9)] + [(-.0010, .890), (-.0004, .905), (-.0004, .985), (-.0014, 1.0)]
    p = [(-arka, z0), (-.001, z0)]
    for d, t in q:
        z = z0 + t * h
        if z >= zust:
            (d0, z1) = p[-1]
            p.append((d0 + (d - d0) * (zust - z1) / max(z - z1, 1e-6), zust)); break
        p.append((d, z))
    if p[-1][1] < zust - 1e-6:
        p.append((p[-1][0], zust))
    p.append((-arka, zust))
    sweep(name, path, p, "mutfak_kiraz", grain="x", smooth=True)


def otele(path, d):
    """Acik yolu soluna d kadar gonyeli kaydirir (lib.sweep ile ayni kural)."""
    P = [Vector(p) for p in path]; o = []
    for i in range(len(P)):
        d1 = (P[i] - P[i - 1]).normalized() if i else (P[1] - P[0]).normalized()
        d2 = (P[i + 1] - P[i]).normalized() if i < len(P) - 1 else d1
        n = Vector((-d1.y, d1.x)) + Vector((-d2.y, d2.x))
        o.append(tuple(P[i] + n / max(n.length_squared / 2, 1e-6) * d))
    return o


def yuvarla(path, r, n=5):
    """Yolun ara koselerini r yaricapiyla yumusatir."""
    P = [Vector(p) for p in path]; o = [tuple(P[0])]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = (a - b).normalized(), (c - b).normalized()
        yari = math.acos(max(-1, min(1, u.dot(v)))) / 2
        k = min(r / math.tan(yari), (a - b).length * .45, (c - b).length * .45)
        s, e = b + u * k, b + v * k
        o += [tuple(s.lerp(b, t).lerp(b.lerp(e, t), t)) for t in [i / n for i in range(n + 1)]]
    return o + [tuple(P[-1])]


def bant(name, path, z0, z1, m="mutfak_kiraz", t=.0012):
    """Raf kenar bandi (PVC); yolun SOLU disari."""
    sweep(name, path, [(0, z0 + .0002), (t, z0 + .0007), (t, z1 - .0007), (0, z1 - .0002)], m, grain="x", smooth=False)


def jitter_serit(name, x0, z0, x1, z1, w, y, m, seed=1, dis=False, amp=.5, step=.007):
    """Cam/kasa kenarindaki duzensiz silikon-boya izi: dis kenar duz, ic kenar tirtikli ince serit cercevesi."""
    import bmesh
    rnd = random.Random(seed)
    pts, nrm = [], []
    for (ax, az), (bx, bz), (nx, nz) in (((x0, z0), (x1, z0), (0, 1)), ((x1, z0), (x1, z1), (-1, 0)), ((x1, z1), (x0, z1), (0, -1)), ((x0, z1), (x0, z0), (1, 0))):
        k = max(3, int(math.hypot(bx - ax, bz - az) / step))
        for i in range(k):
            pts.append((ax + (bx - ax) * i / k, az + (bz - az) * i / k)); nrm.append((nx, nz))
    bm = bmesh.new()
    s = 1 if not dis else -1
    v = .5
    a, b, c = [], [], []
    for (x, z), (nx, nz) in zip(pts, nrm):
        v = min(1, max(0, v + rnd.uniform(-.22, .22)))
        q = w * (1 - amp + 2 * amp * v) * s
        cx = nx + (0 if 0 < abs(nx) else (1 if x == x0 else (-1 if x == x1 else 0)))
        cz = nz + (0 if 0 < abs(nz) else (1 if z == z0 else (-1 if z == z1 else 0)))
        a.append(bm.verts.new((x, y, z)))
        b.append(bm.verts.new((x + cx * q * .5, y + .0012 + .0008 * v, z + cz * q * .5)))
        c.append(bm.verts.new((x + cx * q, y + .0001, z + cz * q)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([a[i], a[j], b[j], b[i]]); bm.faces.new([b[i], b[j], c[j], c[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return lib._finish(name, bm, m, 0, smooth=True)


def boru_manson(name, p, eksen, r=.0198, L=.034, m="black_paint"):
    """Disli dirsek/manson kalinlasmasi; p orta noktasi."""
    q = list(p); q["xyz".index(eksen)] -= L / 2
    cyl(name, tuple(q), r, L, m, eksen, 32, .003)


# ---------------------------------------------------------------- evye duvari ust dolaplar
A = [.52, .85, 1.19, 1.515, 1.86, 2.24, 2.595, 2.95, 3.30, 3.73, 4.16]   # kapak kenarlari (kolon -> balkon)


def ust_dolaplar(E):
    x = [E.X(a) for a in A]
    z0, z1 = E.Z(1.54), E.Z(2.34)
    d, kz = .311, E.Z(1.655)
    with on_wall((0, E.yS), "S"):       # yerel x = dunya x, y = duvardan mesafe
        ad = ["Davlumbaz_Ustu", "Beyaz_1", "Buzlu_Camli", "Beyaz_2"]
        for i in range(4):
            a, m, b = x[2 * i:2 * i + 3]
            cam = i == 2
            with group("Mutfak_Ust_Dolap_" + ad[i]):
                n = "Ust_" + ad[i]
                raf = [z0 + (z1 - z0) * .345, z0 + (z1 - z0) * .665]
                karkas(n, a + .0006, b - .0006, z0, z1, d, raf if cam else raf[:1], geri=.055 if cam else .03)
                kw = dict(dolgu="cam_buzlu_gri", cam=True) if cam else {}
                # kapak kenarindan dolguya: 55-60 mm; ilk cift daha dar
                kapak(n + "_kapak_sag", a, z0, m, z1, d, kulp_x=m - .026, kulp_z=kz, **kw)
                kapak(n + "_kapak_sol", m, z0, b, z1, d, kulp_x=m + .026, kulp_z=kz, **kw)
        with group("Mutfak_Ust_Dolap_Buzdolabi_Ustu"):
            n = "Ust_Buzdolabi"
            a, m, b = x[8:11]
            zb = E.Z(1.945)
            px, py = E.xP - .003, E.yP - E.yS + .003        # plastirin onunde centik
            t, c = .018, "mutfak_suntalam"
            pol = [(a + .0006, .0015), (px, .0015), (px, py), (b, py), (b, d - .001), (a + .0006, d - .001)] if px < b else [(a, .0015), (b, .0015), (b, d - .001), (a, d - .001)]
            prism(n + "_alt", pol, zb, zb + t, c, .0008, grain="x")
            prism(n + "_ust", pol, z1 - t, z1, c, .0008, grain="x")
            box(n + "_yan0", a + .001, .002, zb + t + .0005, a + t, d - .001, z1 - t - .0005, c, .0008)
            box(n + "_yan1", b - t, (py if px < b else .002), zb + t + .0005, b, d - .001, z1 - t - .0005, c, .0008)
            hz = zb + .095
            kapak(n + "_kapak_sag", a, zb, m, z1, d, sw=.062, kulp_x=m - .028, kulp_z=hz)
            kapak(n + "_kapak_sol", m, zb, b, z1, d, sw=.062, kulp_x=m + .028, kulp_z=hz)
        with group("Mutfak_Ust_Dolap_Tac_Evye"):
            tac("Tac_evye", [(E.xC + .003, .330), (E.xE - .003, .330)], z1 + .0008)
            box("Tac_evye_kapama", x[0], .002, z1 + .0008, x[8], .316, z1 + .012, "mutfak_suntalam", 0, grain="x")
        with group("Mutfak_Ust_Dolap_Isik_Bandi_Evye"):
            isik_bandi("Isik_bandi_evye", [(x[2] + .001, .3165), (x[8] - .004, .3165)], E.Z(1.476), z0 - .0008)
        with group("Mutfak_Duvar_Gaz_Vanasi"):
            # isik bandinin hemen altinda, duvardan cikan kararmis pirinc vana, kelebek kol yatay
            xb, zv = E.X(1.80), E.Z(1.449)
            lathe("Duvar_vana_rozet", [(.010, .006), (.018, .005), (.023, .0008)], "pirinc_koyu", (xb, 0, zv), "y", 36)
            cyl("Duvar_vana_nipel", (xb, .001, zv), .0095, .022, "pirinc_koyu", "y", 24)
            cyl("Duvar_vana_somun", (xb, .020, zv), .0165, .013, "pirinc_koyu", "y", 6, .0015)
            cyl("Duvar_vana_govde", (xb, .032, zv), .0145, .034, "pirinc_koyu", "y", 32, .004)
            cyl("Duvar_vana_kor_tapa", (xb, .066, zv), .0125, .008, "pirinc_koyu", "y", 6, .0015)
            cyl("Duvar_vana_mil", (xb, .049, zv + .012), .0050, .012, "pirinc_koyu", "z", 20)
            box("Duvar_vana_kol", xb - .036, .0425, zv + .0235, xb + .036, .0555, zv + .0285, "pirinc_koyu", .0022, 3)


def davlumbaz(E):
    x0, x1 = E.X(.54), E.X(1.20) - .012
    z0, z1 = E.Z(1.497), E.Z(1.54) - .001
    with group("Mutfak_Davlumbaz"), on_wall((0, E.yS), "S"):
        box("Davlumbaz_govde", x0 + .004, .030, z0 + .006, x1 - .004, .322, z1, "davlumbaz_beyaz", .002)
        box("Davlumbaz_on_dudak", x0, .323, z0, x1, .352, z1, "davlumbaz_beyaz", .004, 3)
        xm = (x0 + x1) / 2
        for i, (a, b) in enumerate(((x0 + .05, xm - .012), (xm + .012, x1 - .05))):
            box(f"Davlumbaz_filtre{i}", a, .075, z0 + .0025, b, .285, z0 + .0055, "filtre_alu", .001)
            box(f"Davlumbaz_filtre{i}_tutamak", (a + b) / 2 - .02, .262, z0 - .0005, (a + b) / 2 + .02, .274, z0 + .0022, "steel", .001)
        # besleme kablosu: duvar boyunca iner, supurgeligin uzerinden tezgaha; ucta priz fisi bosta
        xc, xk = E.X(.70), E.xC
        yk = E.yC - E.yS
        zt = TZ + .0045
        tube("Davlumbaz_kablo", [(xc - .03, .055, z0 + .004), (xc - .034, .012, z0 - .05), (xc - .040, .0045, 1.24), (xc - .044, .0045, 1.10), (xc - .054, .010, 1.02), (xk + .078, .036, .935),
                                 (xk + .062, .048, TZ + .012), (xk + .056, .075, zt), (xk + .043, yk * .42, zt), (xk + .040, yk * .60, zt), (xk + .047, yk * .74, zt)], .0032, "pvc_white", bend=.05)
        with at(xk + .047, yk * .74, 10, TZ):
            box("Davlumbaz_fis", -.013, 0, .0008, .013, .030, .024, "pvc_white", .006, 3)
            lathe("Davlumbaz_fis_govde", [(0, 0), (.0175, 0), (.0185, .004), (.0185, .010), (0, .010)], "pvc_white", (0, .030, .0192), "y", 28)
            for s in (-1, 1):
                cyl("Davlumbaz_fis_pim", (s * .0095, .040, .0192), .0024, .018, "nickel", "y", 14, 0)


# ---------------------------------------------------------------- giris duvari ust dolap
def bati_ust(E):
    x0, z0, z1 = E.xW, E.Z(1.53), E.Z(2.34)
    y0, y1, y2, yf, yc = E.Y(.41), E.Y(.448), E.Y(1.175), E.Y(1.30), E.yK - .002
    ym = (y1 + y2) / 2
    d, xk = .317, .16
    zp, zk, zs = E.Z(1.472) - .005, z0 - .007, z0 + .007          # bant alti, kapak alti, raf ustu
    c = "mutfak_suntalam"
    with group("Mutfak_Bati_Ust_Dolap"), on_wall((x0, 0), "W"):          # yerel x = -dunya y
        karkas("Bati_ust", -y2, -y0, z0, z1, d, [z0 + .28, z0 + .54])
        box("Bati_ust_dolgu", -y1 + .0008, d, zp, -y0, d + .0185, z1, "mutfak_kiraz", .0015)
        kapak("Bati_ust_kapak_sag", -y2, zk, -ym, z1, d, kulp_x=-ym - .026, kulp_z=E.Z(1.635))
        kapak("Bati_ust_kapak_sol", -ym, zk, -y1, z1, d, kulp_x=-ym + .026, kulp_z=E.Z(1.635))
    # bandin on yuzu: kapaklarin 7 mm gerisinde, rafin onunu de ortup pah boyunca kapi pervazina doner
    f = d + .0115
    bant_yol = [(xk - .004, yc), (f, yf), (f, y1 + .001)]
    with group("Mutfak_Bati_Ust_Acik_Raf"), at(x0, 0):                   # yerel x = duvardan mesafe, y = dunya y
        ic = otele(bant_yol, -.0150)
        (ax, ay), (bx, by) = ic[0], ic[1]
        ic[0] = (ax + (ax - bx) * (yc - ay) / (ay - by), yc)
        kapali = [(.0015, y2 + .0006), (ic[2][0], y2 + .0006), ic[1], ic[0], (.0015, yc)]        # ust/alt tabla: onu tac / bant ile ortulu
        fo = d + .018
        yol = yuvarla([(.002, yc), (xk, yc), (fo, yf), (fo, y2 + .001)], .009)
        acik = [(.0015, y2 + .0006), (fo, y2 + .0006)] + yol[-2:0:-1] + [(.0015, yc)]
        zm = E.Z(1.94)
        prism("Bati_raf_alt", kapali, zs - .018, zs - .0004, c, .0004, grain="y")
        prism("Bati_raf_ust", kapali, z1 - .018, z1, c, .0004, grain="y")
        prism("Bati_raf_orta", acik, zm - .018, zm, c, .0006, grain="y")
        bant("Bati_raf_bant_orta", yol, zm - .018, zm)
        bant("Bati_raf_bant_alt", [(.002, yc), (ic[0][0], yc)], zs - .0184, zs - .0004)
        box("Bati_raf_arkalik", .0018, y2 + .001, zs, .0115, yc - .001, zm - .0185, c, .0006)
        box("Bati_raf_arkalik_orta", .0018, y2 + .001, zm + .0005, .0115, yc - .001, E.Z(2.05) + .010, c, .0006)
        # gaz borusunu gizleyen one alinmis kutu: on tahta asagi sarkar, alti suntalam, on alt kenarda ince koyu bant
        zb = E.Z(2.05)
        box("Bati_raf_kutu_alt", .0118, y2 + .001, zb + .003, .0665, yc - .001, zb + .019, c, .0006, grain="y")
        box("Bati_raf_kutu_on", .067, y2 + .001, zb + .0012, .083, yc - .001, z1 - .0185, c, .0006)
        box("Bati_raf_kutu_bant", .067, y2 + .001, zb, .083, yc - .001, zb + .0011, "mutfak_kiraz", 0, grain="y")
        with on_wall((.0117, 0), "W"):
            schuko("Bati_raf_priz", -E.Y(1.325), E.Z(1.60) - .003)
    with group("Mutfak_Bati_Ust_Dolap_Tac"), at(x0, 0):
        ft = d + .019
        tac("Tac_bati", [(.004, yc), (xk, yc), (ft, yf), (ft, E.yC + .003)], z1 + .0008)
        # tacin raf ustunde asagi inen etegi: ust tablanin alnini orter
        sweep("Tac_bati_etek", [(.004, yc), (xk, yc), (ft, yf), (ft, y2 + .0006)], [(-.0222, z1 - .0190), (.0035, z1 - .0190), (.005, z1 - .0175), (.005, z1 + .0008), (-.0222, z1 + .0008)], "mutfak_kiraz", grain="x")
        prism("Tac_bati_kapama", [(.002, y0), (ft - .02, y0), (ft - .02, yf - .01), (xk, yc - .02), (.002, yc - .02)], z1 + .0016, z1 + .012, c, 0, grain="y")
    with group("Mutfak_Bati_Ust_Dolap_Isik_Bandi"), at(x0, 0):
        yy = y2 + .0004
        (ax, ay), (bx, by) = bant_yol[:2]                                   # pahli uc, rafin yan kenarini gecsin
        k = .008 / math.hypot(ax - bx, ay - by)
        isik_bandi("Isik_bandi_bati_raf", [(ax + (ax - bx) * k, ay + (ay - by) * k), (bx, by), (f, yy)], zp, zs)
        isik_bandi("Isik_bandi_bati", [(f, yy), bant_yol[2]], zp, zk - .0008)


def schuko(name, x, z, m="krem_priz"):
    """Toprakli priz: kare cerceve, derin yuvarlak yuva, iki delik, ortada vida, ustte/altta toprak yayi."""
    R, y1 = .0200, .0135
    with group(name):
        plate(name + "_cerceve", rrect(x - .042, z - .042, x + .042, z + .042, .006), 0, .0085, m, .002, 3, holes=[[(x + (R + .002) * math.cos(2 * math.pi * i / 48), z - (R + .002) * math.sin(2 * math.pi * i / 48)) for i in range(48)]])
        lathe(name + "_yuva", [(.0300, .0084), (.0296, .0118), (.0280, .0132), (R + .0010, y1), (R, y1 - .0008), (R - .0006, .0024), (0, .0020)], m, (x, 0, z), "y", 56)
        for s in (-1, 1):
            cyl(f"{name}_delik{s}", (x + s * .0095, .0019, z), .0027, .0009, "black_plastic", "y", 20, 0)
            box(f"{name}_toprak{s}", x - .0028, .0024, z + s * (R - .0016) - .0011, x + .0028, .0100, z + s * (R - .0016) + .0011, "pirinc_koyu", .0004)
        cyl(name + "_vida", (x, .0019, z), .0024, .0010, "nickel", "y", 18, .0002)


# ---------------------------------------------------------------- tezgah
TZ, TK = .876, .034          # tezgah ust kotu, kalinlik
TB = .648                    # evye kolunun derinligi


def kenar(name, path, prof, m):
    """Tezgah on kenari: supurme, ama UV dunya duzleminden (mermer damari kirilmadan devam eder)."""
    o = sweep(name, path, prof, m, smooth=True)
    me = o.data
    uv = me.uv_layers["UVMap"].data
    for l in me.loops:
        co = me.vertices[l.vertex_index].co
        uv[l.index].uv = (co.x, co.y - (TZ - co.z))
    return o


def tezgah(E):
    xb = lambda a: E.X(a)
    x_end, xj = xb(3.30), xb(1.51)
    d = TB
    yc, yS = E.yC - E.yS, E.yS
    xr = E.xW + .548                                   # donus kolunun on kenari
    yf, ye = E.Y(1.333) - yS, E.yK - .004 - yS         # pah baslangici, kapi pervazi
    xk = E.xW + .165
    g, r = .0015, .013
    dj = .0009                                         # iki mermer parcasi arasindaki ince derzin yarisi
    m = "mutfak_mermer"
    with group("Mutfak_Tezgah"), at(0, yS):
        z0 = TZ - TK
        ex, ey = xb(2.77), .375
        R = .168
        delik = [(ex + R * math.cos(2 * math.pi * i / 72), ey + R * math.sin(2 * math.pi * i / 72)) for i in range(72)]
        hx, hy = xb(1.69), .17
        kucuk = [(hx + .026 * math.cos(2 * math.pi * i / 32), hy + .026 * math.sin(2 * math.pi * i / 32)) for i in range(32)]
        prism("Tezgah_evye_kolu", [(xj + dj, g), (x_end - r, g), (x_end - r, d - r), (xj + dj, d - r)], z0, TZ, m, .0015, 2, grain=None, holes=[delik[::-1], kucuk[::-1]])
        # donus kolunun pahli ucu: koseler elde yuvarlatilmis
        uc = yuvarla([(E.xW + g, ye - r), (xk - r * .3, ye - r), (xr - r, yf - r * .45), (xr - r, d - r)], .016)
        prism("Tezgah_kose", [(xj - dj, g), (xj - dj, d - r)] + uc[::-1] + [(E.xW + g, yc + g), (E.xC + g, yc + g), (E.xC + g, g)],
              z0, TZ, m, .0006, 2, grain=None)
        box("Tezgah_derz", xj - dj + .0001, .02, z0 + .002, xj + dj - .0001, d - .0015, TZ - .0004, "derz_mermer", 0, grain=None)
        # yuvarlatilmis on kenar (d: yolun soluna, disari)
        pr = [(0, z0)] + [(r - .010 + .010 * math.sin(math.radians(a)), z0 + .010 - .010 * math.cos(math.radians(a))) for a in range(0, 91, 15)] \
            + [(r - .012 + .012 * math.cos(math.radians(a)), TZ - .012 + .012 * math.sin(math.radians(a))) for a in range(0, 91, 11)] + [(0, TZ)]
        kenar("Tezgah_kenar_bati", uc + [(xj - dj, d - r)], pr, m)
        kenar("Tezgah_kenar_evye", [(xj + dj, d - r), (x_end - r, d - r), (x_end - r, g)], pr, m)
    with group("Mutfak_Tezgah_Supurgeligi"), at(0, yS):
        # ayri mermer citalar: 30 mm derin, ~45 mm yuksek, on ust kosesi yarim yuvarlak
        def cita(n, p0, p1, h=.046, t=.029):
            q = [(.0015, TZ + .0006), (t, TZ + .0006), (t, TZ + h - .025)] + [(t - .021 + .021 * math.cos(math.radians(a)), TZ + h - .025 + .025 * math.sin(math.radians(a))) for a in range(10, 91, 10)] + [(.0015, TZ + h)]
            o = sweep(n, [p0, p1], q, m, smooth=True)
            o.data.uv_layers["UVMap"].data.foreach_set("uv", [c for l in o.data.loops for c in ((lambda v: (v.x + v.y, v.y + v.z))(o.data.vertices[l.vertex_index].co))])
            # citanin dibindeki kararmis silikon hatti
            sweep(n + "_silikon", [p0, p1], [(t - .0004, TZ + .0003), (t + .0022, TZ + .0003), (t + .0010, TZ + .0008), (t + .0003, TZ + .0022), (t - .0004, TZ + .0022)], "derz_silikon", smooth=True)
        cita("Tezgah_cita_evye_1", (E.xC + .031, 0), (xb(2.02), 0))
        cita("Tezgah_cita_evye_2", (xb(2.02) + .0008, 0), (x_end - .006, 0))
        cita("Tezgah_cita_kolon_dogu", (E.xC, yc + .029), (E.xC, .0015), .043)
        cita("Tezgah_cita_kolon_kuzey", (E.xW + .031, yc), (E.xC - .0008, yc), .043)
        cita("Tezgah_cita_bati", (E.xW, ye - .012), (E.xW, yc + .0015))
        # kullanilmayan kablo/gaz deligi: siyah lastik tapa, tezgahin altina da tasar
        lathe("Tezgah_delik_tapasi", [(0, .0050), (.024, .0050), (.026, .0036), (.030, .0036), (.032, .0064), (.036, .0060), (.0395, .0030), (.040, .0006), (.0255, .0006), (.0245, -.040), (.031, -.041), (.031, -.056), (.024, -.066), (0, -.066)],
              "rubber", (hx, hy, TZ), seg=40)
    with group("Mutfak_Bulasik_Gideri"), on_wall((E.X(2.085), yS), "S"):
        # ocak/bulasik boslugunda, evye dolabinin hemen yaninda fayanstan cikan siyah gider agzi
        lathe("Gider_agzi", [(.0215, .0008), (.0215, .018), (.0245, .020), (.0275, .019), (.0285, .016), (.0285, .006), (.0330, .005), (.0345, .0006)], "rubber", (0, 0, .475), "y", 48)
        cyl("Gider_ici", (0, .0008, .475), .0212, .0014, "black_plastic", "y", 40, 0)
    with group("Mutfak_Evye"), at(ex, yS + ey):
        zf = z0 - .0006
        zu, zt = TZ - .0125, TZ - .128
        lathe("Evye_canagi", [(.200, zf - .011), (.200, zf), (.1676, zf), (.1665, zf + .002), (.1662, zu - .003), (.1645, zu), (.1625, zu - .001), (.1610, zu - .008), (.1575, zu - .040), (.1500, zu - .072), (.1380, zu - .096), (.1200, zu - .1095), (.1000, zt + .0010), (.0920, zt),
                               (.0600, zt - .0022), (.0340, zt - .0040), (.0300, zt - .0060), (.0260, zt - .0060), (.0260, zt - .0260), (.0400, zt - .0280), (.1000, zt - .0110), (.1290, zu - .1180), (.1480, zu - .1000), (.1610, zu - .0700), (.1690, zf - .011), (.200, zf - .011)], "evye_seramik", seg=96)
        zs = zt + .0040 - .0080
        lathe("Evye_suzgec", [(0, zs + .0022), (.006, zs + .0028), (.0085, zs + .0005), (.022, zs), (.0265, zs + .0022), (.034, zs + .0025), (.0365, zs + .0012)], "steel", seg=48)
        cyl("Evye_sifon", (0, 0, zf - .235), .022, zt - .027 - (zf - .235), "pvc_white", seg=32)
        lathe("Evye_sifon_govde", [(0, -.115), (.030, -.112), (.036, -.10), (.036, -.03), (.030, 0), (0, .001)], "pvc_white", (0, 0, zf - .236), seg=36)
        tube("Evye_sifon_boru", [(0, -.036, zf - .27), (0, -ey + .02, zf - .27)], .020, "pvc_white")
        lathe("Tezgah_evye_silikonu", [(.1638, zu - .0006), (.1652, zu + .0006), (.1668, zu + .0030), (.1679, zu + .0085)], "evye_derz", seg=96)
    batarya(E, ex + .010, yS + .125)


def batarya(E, x, y):
    """Tek kollu evye bataryasi: konik govde, uzun yassi gaga, ince kavisli kol."""
    m = "batarya_krom"
    with group("Mutfak_Evye_Bataryasi"), at(x, y, 0, TZ):
        lathe("Batarya_govde", [(0, .0004), (.0285, .0004), (.030, .003), (.0295, .008), (.0265, .020), (.0245, .040), (.0238, .070), (.0240, .100), (.0245, .122), (.0238, .1235), (.0225, .125), (.0236, .1265), (.0240, .130), (.0232, .143), (.019, .154), (.011, .160), (0, .1615)], m, seg=64, sx=1.12, sy=1.10)
        # gaga: govdeye alttan kavisle baglanir, uca dogru incelir
        R = []
        for i in range(17):
            t = i / 16
            yy = .006 + .142 * t
            top = .120 + .011 * t - .004 * t * t
            alt = .034 + (.1065 - .034) * (1 - (1 - min(1, t / .80)) ** 2.1)
            w = .0258 - .0060 * t
            R.append(superelips((0, yy, (top + alt) / 2), (1, 0, 0), (0, 0, 1), w, max(.0095, (top - alt) / 2), 3.2, 28))
        c = R[-1]
        cy = sum(p[1] for p in c) / len(c); cz = sum(p[2] for p in c) / len(c)
        R.append([(p[0] * .93, cy + .003, cz + (p[2] - cz) * .86) for p in c])
        loft("Batarya_gaga", R, m)
        cyl("Batarya_perlator", (0, .134, .0985), .0110, .012, "steel", "z", 28)
        R = []
        for i in range(15):
            t = i / 14
            yy = -.012 + .118 * t
            zz = .1575 + .010 * math.sin(math.pi * min(1, t * 1.15)) + .034 * t ** 1.7
            R.append(superelips((0, yy, zz), (1, 0, 0), (0, -.25 - .35 * t, 1), .0155 - .0045 * t, .0052 - .0030 * t, 2.8, 20))
        loft("Batarya_kol", R, m)
        lathe("Batarya_isaret", [(0, .0008), (.0022, .0006), (.0026, 0)], "etiket_mavi", (0, .0258, .1405), "y", 16)


# ---------------------------------------------------------------- alt dolaplar
def alt_dolaplar(E):
    f, d, zt = .606, .587, TZ - TK - .0015
    with on_wall((0, E.yS), "S"):
        with group("Mutfak_Alt_Dolap_Evye"):
            a, m, b = E.X(2.24), E.X(2.76), E.X(3.28)
            zk = .060
            karkas("Alt_evye", a, b, zk, zt, d, ust=False)
            box("Alt_evye_kusak", a + .0185, d - .06, zt - .018, b - .0185, d - .001, zt, "mutfak_suntalam", .0008, grain="x")
            for n, p, q, k in (("sag", a, m, m - .030), ("sol", m, b, m + .030)):
                kapak("Alt_evye_kapak_" + n, p, .055, q, .818, d, sw=.066, kulp_x=k, kulp_z=.722)
            for i, xx in enumerate((a + .05, m, b - .05)):
                for j, yy in enumerate((.09, d - .035)):
                    ayak(f"Alt_evye_ayak{i}{j}", xx, yy, zk)
        with group("Mutfak_Cekmeceli_Dolap"):
            a, b = E.X(1.20), E.X(1.60)
            zk = .072
            karkas("Cekmece", a, b, zk, zt, d, ust=False)
            zs = [.066, .362, .502, .662, .824]
            for i, (lo, hi, ic) in enumerate(zip(zs, zs[1:], (.135, .041, .041, .045))):
                sz = (hi - lo - ic) / 2
                kapak(f"Cekmece_on{4 - i}", a, lo, b, hi, d, sw=(b - a - .286) / 2, sz=sz, prof=DUZ, kulp_x=(a + b) / 2, kulp_z=(lo + hi) / 2, yatay=True)
            box("Cekmece_baza_on", a + .001, d - .004, .0012, b - .001, d + .0155, .0645, "mutfak_kiraz", .0015, grain="x")
            for n, xx in (("dogu", b - .034), ("bati", a + .018)):
                box("Cekmece_baza_" + n, xx, .03, .0012, xx + .016, d - .006, zk - .001, "mutfak_kiraz", .001, grain="y")
            ayak("Cekmece_ayak0", b - .022, d - .028, zk)
        with group("Mutfak_Ocak_Boslugu_Yan_Panel"):
            xp = E.xC + .006
            yy = E.yC - E.yS + .022
            box("Ocak_yan_panel", xp, .004, .0012, xp + .018, yy, zt, "mutfak_suntalam_koyu", .0008)
            box("Ocak_yan_panel_bant", xp, yy + .0002, .0012, xp + .018, yy + .0014, zt, "mutfak_kiraz", 0)


def bati_alt(E):
    d, zt = .451, TZ - TK - .0015
    y0, y1, ym, y2, yf, ye = E.yC + .005, E.Y(.62), E.Y(.91), E.Y(1.195), E.Y(1.32), E.yK - .006
    zk = .046
    with group("Mutfak_Bati_Alt_Dolap"), on_wall((E.xW, 0), "W"):
        karkas("Bati_alt", -y2, -y0, zk, zt, d, [.42], ust=False)
        kapak("Bati_alt_kor_panel", -y1, .040, -y0, .818, d, sw=.063)
        kapak("Bati_alt_kapak_sag", -y2, .040, -ym, .818, d, sw=.063, kulp_x=-ym - .029, kulp_z=.752)
        kapak("Bati_alt_kapak_sol", -ym, .040, -y1, .818, d, sw=.063, kulp_x=-ym + .029, kulp_z=.752)
        for i, yy in enumerate((y2 - .024, ym, y0 + .035)):
            for j, k in enumerate((.07, d - .026)):
                ayak(f"Bati_alt_ayak{i}{j}", -yy, k, zk)
    with group("Mutfak_Bati_Alt_Acik_Raf"), at(E.xW, 0):
        f, xk, c = d + .018, .18, "mutfak_suntalam"
        yol = yuvarla([(.013, ye), (xk, ye), (f, yf), (f, y2 + .001)], .010)
        pol = [(.0125, y2 + .0006), (f, y2 + .0006)] + yol[-2:0:-1] + [(.0125, ye)]
        zr = .062
        prism("Bati_alt_raf_orta", pol, .450, .468, c, .0006, grain="y")
        bant("Bati_alt_raf_bant_orta", yol, .450, .468)
        prism("Bati_alt_raf_alt", pol, zr - .018, zr, c, .0006, grain="y")
        bant("Bati_alt_raf_bant_alt", yol, zr - .018, zr)
        box("Bati_alt_raf_arkalik", .0018, y2 + .001, .044, .0118, ye - .001, zt, c, .0006)
        # baza yalniz pahta: rafin alnina disaridan cakilmis tahta, ustu raf ile bir hizada, yere kadar iner; on kisimda baza yok (ayak gorunur)
        dx, dy = f - xk, ye - yf
        L = math.hypot(dx, dy)
        with at(f, yf, math.degrees(math.atan2(dy, -dx)), 0):                       # yerel x pah boyunca, disari = -y
            box("Bati_alt_raf_baza_capraz", .0015, -.0175, .0012, L - .010, -.0016, zr - .0006, "mutfak_kiraz", .0012, grain="x")
            # sismis kenardan kopmus parcalar
            rnd = random.Random(11)
            for k, (u, w, dr) in enumerate(((L * .52, .015, .005), (L * .80, .042, .012), (L * .24, .010, .003))):
                q = [(u + w * (t - .5), .0002 + dr * math.sin(math.pi * t) ** .6 * rnd.uniform(.45, 1.1)) for t in [i / 9 for i in range(10)]]
                prism(f"Bati_alt_raf_kirik{k}", [(u - w * .5, -.0012), (u + w * .5, -.0012)] + q[::-1], zr - .0004, zr + .0004, "sunta_kirik", 0, grain=None)
        ayak("Bati_alt_raf_ayak", .07, ye - .06, .0435)


# ---------------------------------------------------------------- balkon kapisi + pencere (tek kasa)
def balkon_dogramasi(E):
    yb = [E.D["p0"][1], E.D["p1"][1], E.W["p0"][1], E.W["p1"][1]]
    y0, y1 = min(yb), max(yb)
    ym = (max(E.W["p0"][1], E.W["p1"][1]) + min(E.D["p0"][1], E.D["p1"][1])) / 2   # pencere / kapi siniri
    w, h, s = y1 - y0, min(E.D["height"], E.W["head"]), E.W["sill"]
    c = ym - y0
    m = "mutfak_maun"
    yo, yi = -.040, -.112                # kasa on/arka yuzu (duvar yuzeyine gore)
    mk, mu = .020, .024                  # kasa ile duvar arasinda siva payi (yan, ust)
    with group("Mutfak_Balkon_Dogramasi"), on_wall((E.xE, y0), "E"):      # yerel x: 0 = pencerenin evye tarafi .. w = kombi tarafi
        X1, Zt = w - mk, h - mu
        # sabit kasa
        box("Kasa_sag", .004, yi, s + .002, .062, yo, Zt, m, .004)
        box("Kasa_sol", X1 - .050, yi, .0012, X1, yo, Zt, m, .004)
        box("Kasa_ust", .062, yi, Zt - .062, X1 - .050, yo, Zt, m, .004, grain="x")
        box("Kasa_orta_dikme", c - .018, yi, .0012, c + .062, yo, Zt - .062, m, .004)
        box("Kasa_pencere_alt", .062, yi, s + .002, c - .018, yo, s + .060, m, .004, grain="x")
        zk = Zt - .062 - .235                                              # vasistas alti kayit ekseni
        box("Kasa_kayit", .062, yi, zk - .050, c - .018, yo + .002, zk + .030, m, .004, grain="x")
        box("Kasa_esik", c + .062, yi, .0012, X1 - .050, yo, .034, m, .004, grain="x")
        # siva / boya dolgusu
        for n, (a, b, u, v) in dict(sol=(X1 + .0005, w - .0008, .0012, h - .0008), ust=(.0008, X1, Zt + .0005, h - .0008)).items():
            box("Siva_" + n, a, yi, u, b, yo + .010, v, "siva_beyaz", .002)
        # pencere camlari
        for n, a, b, u, v, sd in (("vasistas", .062, c - .018, zk + .030, Zt - .062, 5), ("sabit", .062, c - .018, s + .060, zk - .050, 8)):
            q = .024
            frame(f"Pencere_{n}_cita", a + .001, u + .001, b - .001, v - .001, q, yo - .034, yo - .006, m, .005)
            box(f"Pencere_{n}_cam", a + q - .004, yo - .031, u + q - .004, b - q + .004, yo - .027, v - q + .004, "glass_clear", 0)
            box(f"Pencere_{n}_cam_dis", a + q - .004, yo - .047, u + q - .004, b - q + .004, yo - .043, v - q + .004, "glass_clear", 0)      # isicam: ikinci yuz yansimayi da artirir
            frame(f"Pencere_{n}_cam_cita", a + q - .0035, u + q - .0035, b - q + .0035, v - q + .0035, .009, yo - .0425, yo - .0315, "steel", 0)
            jitter_serit(f"Pencere_{n}_silikon", a + q, u + q, b - q, v - q, .011 if n == "vasistas" else .006, yo - .0268, "silikon_kirli", sd, amp=.55)
        menfez((.062 + c - .018) / 2 + .025, (zk + .030 + Zt - .062) / 2, yo - .026)
        # kapi kanadi: kombi tarafinda kol, mentese orta dikmede
        a, b, lo, hi = c + .050, X1 - .036, .040, Zt - .048
        kw_s, kw_g, kw_u, kw_a = .092, .112, .072, .090
        y2 = yo + .015
        gz = s + .100                                                      # cam alti
        box("Kapi_dikme_sag", a, yi + .012, lo, a + kw_s - .02, y2, hi, m, .005)
        box("Kapi_dikme_sol", b - kw_g, yi + .012, lo, b, y2, hi, m, .005)
        for n, u, v in (("ust", hi - kw_u, hi), ("orta", gz - .082, gz), ("alt", lo, lo + kw_a)):
            box("Kapi_kayit_" + n, a + kw_s - .02, yi + .012, u, b - kw_g, y2, v, m, .005, grain="x")
        gx0, gx1 = a + kw_s - .02, b - kw_g
        box("Kapi_alt_pano", gx0 - .004, yi + .030, lo + kw_a - .004, gx1 + .004, y2 - .006, gz - .078, m, .002)
        frame("Kapi_cam_cita", gx0 - .001, gz - .001, gx1 + .001, hi - kw_u + .001, .013, yo - .026, y2 - .004, m, .005)
        box("Kapi_cam", gx0 + .009, yo - .022, gz + .009, gx1 - .009, yo - .018, hi - kw_u - .009, "glass_clear", 0)
        box("Kapi_cam_dis", gx0 + .009, yo - .038, gz + .009, gx1 - .009, yo - .034, hi - kw_u - .009, "glass_clear", 0)
        frame("Kapi_cam_ara_cita", gx0 + .0095, gz + .0095, gx1 - .0095, hi - kw_u - .0095, .009, yo - .0335, yo - .0225, "steel", 0)
        jitter_serit("Kapi_silikon", gx0 + .012, gz + .012, gx1 - .012, hi - kw_u - .012, .005, yo - .0178, "silikon_kirli", 12, amp=.6)
        for i, z in enumerate((.26, 1.05, hi - .22)):
            cyl(f"Kapi_mentese{i}", (a - .004, y2 + .003, z - .05), .0075, .10, m)
        # beyaz kol: uzun yuvarlak uclu ayna
        kx, kz = b - kw_g * .45, 1.095
        plate("Kapi_kol_ayna", rrect(kx - .018, kz - .135, kx + .018, kz + .082, .0165, 8), y2, y2 + .008, "pvc_white", .003, 3)
        cyl("Kapi_kol_mil", (kx, y2 + .007, kz), .0095, .030, "pvc_white", "y", 28)
        R = [superelips((kx - .092 * t, y2 + .041 + .002 * math.sin(math.pi * t), kz + .001), (0, 1, 0), (0, 0, 1), .0055 - .001 * t, .0098 - .0020 * t, 2.8, 18) for t in [-.07 + 1.07 * i / 12 for i in range(13)]]
        loft("Kapi_kol", R, "pvc_white")
        cyl("Kapi_kol_barel", (kx, y2 + .0075, kz - .092), .0080, .0030, "kombi_alt", "y", 28)
        box("Kapi_kol_anahtar_yarigi", kx - .0011, y2 + .0108, kz - .098, kx + .0011, y2 + .0114, kz - .087, "black_plastic", 0)


def menfez(x, z, y):
    """Camdaki yuvarlak plastik havalandirma: dis halka, kavisli kanatlar, gobek."""
    n, r0, r1 = 14, .019, .0615
    delik = []
    for i in range(n):
        a0 = 2 * math.pi * i / n
        w = 2 * math.pi / n * .64
        ic, dis = [], []
        for k in range(7):
            t = k / 6
            r = r0 + (r1 - r0) * t
            s = a0 + .55 * t                          # kanat kivrimi
            q = w * (.55 + .45 * t)
            ic.append((x + r * math.cos(s - q / 2), z + r * math.sin(s - q / 2))); dis.append((x + r * math.cos(s + q / 2), z + r * math.sin(s + q / 2)))
        delik.append(ic + dis[::-1])
    cev = [(x + .064 * math.cos(2 * math.pi * i / 64), z + .064 * math.sin(2 * math.pi * i / 64)) for i in range(64)]
    plate("Menfez_kanatlar", cev, y + .004, y + .0085, "pvc_white", .0008, 1, holes=delik)
    lathe("Menfez_halka", [(.0635, -.001), (.0635, .010), (.066, .0125), (.072, .0135), (.081, .0125), (.0865, .009), (.0875, .004), (.0875, -.001)], "pvc_white", (x, y + .001, z), "y", 72)
    lathe("Menfez_gobek", [(0, .0145), (.008, .0142), (.015, .0125), (.018, .0085), (.018, .006)], "pvc_white", (x, y, z), "y", 32)
    cyl("Menfez_arka", (x, y - .012, z), .062, .003, "black_plastic", "y", 48, 0)


# ---------------------------------------------------------------- petek
def petek_govde(name, w, h, y0, y1, z, m="radiator_white"):
    """Panel petek govdesi: ust/alt/yan kenari duz, ortasi sig dikey oluklu on sac, arka sac, yan kapaklar, yarikli ust izgara."""
    import bmesh
    with group(name):
        n, ku, ka, ky = 21, .046, .030, .024                    # oluk sayisi, duz ust serit, alt serit, yan serit
        der, kr = .0017, .007                                   # oluk derinligi, kenar yuvarlagi
        xs = [0, kr * .3, kr, ky] + [ky + (w - 2 * ky) * i / (n * 6) for i in range(1, n * 6)] + [w - ky, w - kr, w - kr * .3, w]
        zs = [(0, 0), (kr * .3, 0), (kr, 0), (ka, 0), (ka + .008, .55), (ka + .018, 1), (h - ku - .018, 1), (h - ku - .008, .55), (h - ku, 0), (h - kr, 0), (h - kr * .3, 0), (h, 0)]

        def yy(x, zz, k):
            q = 0
            if ky < x < w - ky:
                q = der * k * (.5 - .5 * math.cos(2 * math.pi * (x - ky) / (w - 2 * ky) * n)) ** .7
            e = min(x, w - x, zz, h - zz)
            return y1 - q - (kr * (1 - math.sqrt(max(0, 1 - (1 - min(1, e / kr)) ** 2))))
        bm = bmesh.new()
        V = [[bm.verts.new((x, yy(x, zz, k), z + zz)) for x in xs] for zz, k in zs]
        for a, b in zip(V, V[1:]):
            for i in range(len(xs) - 1):
                bm.faces.new([a[i], b[i], b[i + 1], a[i + 1]])
        ar = y1 - .017
        kn = V[0] + [v[-1] for v in V[1:]] + V[-1][-2::-1] + [v[0] for v in V[-2:0:-1]]
        yan = [bm.verts.new((v.co.x, ar, v.co.z)) for v in kn]
        for i in range(len(kn)):
            j = (i + 1) % len(kn); bm.faces.new([kn[i], kn[j], yan[j], yan[i]])
        bm.faces.new(yan)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        lib._finish(name + "_on", bm, m, 0, smooth=True, grain=None)
        box(name + "_arka", .004, y0, z + .004, w - .004, y0 + .016, z + h - .004, m, .004, 3)
        box(name + "_ic", .010, y0 + .017, z + .020, w - .010, ar - .001, z + h - .030, "kombi_alt", 0)
        for nm, a, b in (("sol", -.0022, -.0004), ("sag", w + .0004, w + .0022)):
            box(f"{name}_yan_{nm}", a, y0 + .001, z + .012, b, y1 - .008, z + h + .0065, m, .0008)
        # izgara: iki sira ince yarik
        k = 13
        p = (w - .024) / k
        delik = [[(.012 + i * p + .004, a), (.012 + (i + 1) * p - .004, a), (.012 + (i + 1) * p - .004, a + .0095), (.012 + i * p + .004, a + .0095)] for i in range(k) for a in (y0 + .021, y0 + .038)]
        prism(name + "_izgara", [(.0002, y0 + .0165), (w - .0002, y0 + .0165), (w - .0002, ar - .0008), (.0002, ar - .0008)], z + h - .007, z + h - .0055, m, 0, grain=None, holes=delik)


def petek(E, ad="Mutfak_Petek", govde="Mutfak_Petek_Govde", kay=0.0):
    """kay: duvar boyunca balkon kapisina dogru kaydirma (m); yenilemede yeni birim adlariyla cagrilir (scripts/yenileme.py)."""
    w, h, z = .505, .600, .106
    y0 = min(E.W["p0"][1], E.W["p1"][1]) + .140 + kay
    with group(ad), on_wall((E.xE, y0), "E"):
        petek_govde(govde, w, h, .030, .122, z)
        yc = .070
        for nm, zz in (("ust", z + h - .040), ("alt", z + .045)):
            # sag tarafta (evye yonu): vana, yatay beyaz boru, duvara dirsek, rozet
            xe = -.225
            cyl(f"Petek_rakor_{nm}", (-.024, yc, zz), .0125, .026, "steel", "x", 6, .001)
            lathe(f"Petek_vana_{nm}", [(0, 0), (.0135, 0), (.0150, .003), (.0150, .024), (.0120, .029), (0, .029)], "steel", (-.052, yc, zz), "x", 28)
            tube(f"Petek_boru_{nm}", [(-.050, yc, zz), (xe, yc, zz), (xe, .001, zz)], .0095, "radiator_white", bend=.022)
            lathe(f"Petek_rozet_{nm}", [(.010, .009), (.016, .008), (.024, .003), (.026, .0005)], "radiator_white", (xe, 0, zz), "y", 36)
        lathe("Petek_termostat", [(0, 0), (.013, 0), (.0155, .003), (.0195, .010), (.0200, .040), (.0185, .047), (.010, .050), (0, .050)], "pvc_white", (-.038, yc + .012, z + h - .040), "y", 36)
        cyl("Petek_alt_vana_kapak", (-.038, yc + .012, z + .045), .0115, .018, "pvc_white", "y", 28, .002)
        for x in (.09, w - .09):
            box("Petek_konsol", x - .012, .0012, z + .08, x + .012, .032, z + h - .08, "radiator_white", .002)
            box("Petek_konsol_ust", x - .012, .0012, z + h - .060, x + .012, .036, z + h - .022, "radiator_white", .002)


# ---------------------------------------------------------------- kombi
KOMBI_X, KOMBI_W = .250, .400   # kombinin sag kenari - balkon duvari, genislik (foto 72 + 73, fayans derzleri cetvel)
GAZ_X = .720                    # kombi yanindaki gaz inisinin balkon duvarindan uzakligi


def kombi(E):
    xr = E.xE - KOMBI_X                      # sag (balkon) kenari
    w, d, z0, z1 = KOMBI_W, .268, E.Z(1.30), E.Z(1.972)
    with group("Mutfak_Kombi"), on_wall((xr, E.yN), "N"):           # yerel x: 0 = balkon tarafi .. w = kapi tarafi
        g = .010
        box("Kombi_arka_sac", .012, .0015, z0 + .03, w - .012, .020, z1 - .02, "flans_beyaz", .002)
        # govde: dikey on koseler genis yuvarlak
        r = .022
        pol = [(0, g), (w, g)] + [(w - r + r * math.cos(math.radians(a)), d - r + r * math.sin(math.radians(a))) for a in range(0, 91, 10)] + [(r + r * math.cos(math.radians(a)), d - r + r * math.sin(math.radians(a))) for a in range(90, 181, 10)]
        zc = z0 + .118
        prism("Kombi_govde", pol, z0 + .004, z1, "boiler_white", .004, 3, grain=None)
        # kumanda seridi yalniz on yuzde: govdeden 4 mm one cikan plastik kapak, ustunde ince golge arasi
        plate("Kombi_kumanda", rrect(.006, z0 + .0045, w - .006, zc - .0015, .007), d - .010, d + .004, "boiler_white", .003, 4)
        box("Kombi_kumanda_derz", .020, d - .001, zc - .0014, w - .020, d + .0006, zc + .0016, "panel_gri", 0, grain=None)
        yf = d + .004
        zk = z0 + .061
        # odadan bakinca: solda buyuk yuvarlak dugme, ortada kucuk gosterge, sag uctaki kucuk dugme
        for nm, xk, rr, dd in (("isitma", w * .775, .035, .020), ("su", w * .095, .016, .013)):
            lathe("Kombi_dugme_" + nm, [(rr + .006, -.0008), (rr + .006, .0014), (rr + .002, .0022), (rr, .004), (rr - .0015, dd - .003), (rr - .0045, dd), (rr * .55, dd + .0006), (0, dd + .0008)], "pvc_white", (xk, yf, zk), "y", 48)
            box("Kombi_dugme_cizgi_" + nm, xk - .0011, yf + dd - .0002, zk + rr * .35, xk + .0011, yf + dd + .0009, zk + rr * .82, "etiket_gri", 0)
        plate("Kombi_ekran", rrect(w * .465 - .021, zk - .007, w * .465 + .021, zk + .009, .003), yf - .0005, yf + .0010, "etiket_gri", .0005, 1)
        lathe("Kombi_lamba", [(0, .0022), (.0035, .0018), (.0044, 0)], "pvc_white", (w * .33, yf, zk), "y", 20)
        plate("Kombi_marka", rrect(w * .53 - .025, z1 - .117, w * .53 + .025, z1 - .087, .003), d + .0001, d + .0009, "etiket_gri", 0)
        # cikartmalar
        with tilt("Y", 13, (w * .76, 0, zc + .092)):
            plate("Kombi_etiket_enerji", rrect(w * .76 - .016, zc + .045, w * .76 + .016, zc + .139, .010), d + .0001, d + .0007, "etiket_mavi", 0)
        plate("Kombi_etiket_kare", rrect(w * .27 - .022, zc + .042, w * .27 + .022, zc + .086, .003), d + .0001, d + .0007, "etiket_lacivert", 0)
        box("Kombi_alt_sac", .012, g + .004, z0 + .001, w - .012, d - .016, z0 + .0035, "kombi_alt", 0)
        # baca: dirsek + yatay boru -> balkon duvari
        xb, yb, zb = w * .52, .172, min(z1 + .078, E.zB - .063)
        R = .055
        lathe("Kombi_baca_flans", [(.068, 0), (.068, .006), (.058, .010), (.056, .016), (.056, .030)], "flans_beyaz", (xb, yb, z1 - .001), seg=48)
        H = []
        e = .052
        for i in range(13):
            a = math.radians(90 * i / 12)
            c = Vector((xb - e + e * math.cos(a), yb, zb - e + e * math.sin(a)))
            n = Vector((math.cos(a), 0, math.sin(a)))
            H.append(superelips(c, n, (0, 1, 0), R, R, 2, 40))
        H = [superelips((xb, yb, z1 + .012), (1, 0, 0), (0, 1, 0), R, R, 2, 40)] + H
        loft("Kombi_baca_dirsek", H, "pvc_white")
        cyl("Kombi_baca_boru", (-(E.xE - xr) + .0015, yb, zb), R - .0025, xb - e + (E.xE - xr) + .003, "pvc_white", "x", 48)
        cyl("Kombi_baca_manson", (xb - e - .040, yb, zb), R + .0035, .042, "pvc_white", "x", 48, .003)
        # dirsegin sirtinda, asagidan yukari kivrilan siyah serit (iki kabugun ek yeri)
        fi, yar = math.radians(6), .0065
        halka = []
        for k in range(17):
            a = math.radians(-14 + 88 * k / 16)
            if a < 0:
                c, n = Vector((xb, yb, zb - e + a * .10)), Vector((1, 0, 0))
            else:
                c, n = Vector((xb - e + e * math.cos(a), yb, zb - e + e * math.sin(a))), Vector((math.cos(a), 0, math.sin(a)))
            r = n * math.cos(fi) + Vector((0, 1, 0)) * math.sin(fi)
            t = -n * math.sin(fi) + Vector((0, 1, 0)) * math.cos(fi)
            q = yar if 0 < k < 16 else yar * .5
            halka.append([c + r * (R - .002) - t * q, c + r * (R + .0010) - t * q, c + r * (R + .0018), c + r * (R + .0010) + t * q, c + r * (R - .002) + t * q])
        loft("Kombi_baca_siyah_conta", halka, "rubber")
        jitter = random.Random(4)
        rz = [(-(E.xE - xr) + .0012, yb + (.066 + jitter.uniform(-.006, .012)) * math.cos(2 * math.pi * i / 22), zb + (.064 + jitter.uniform(-.006, .010)) * math.sin(2 * math.pi * i / 22)) for i in range(22)]
        rz = [(p[0], p[1], min(p[2], E.zB - .004)) for p in rz]
        loft("Kombi_baca_siva_yamasi", [rz, [(p[0] + .004, yb + (p[1] - yb) * .93, zb + (p[2] - zb) * .93) for p in rz]], "siva_beyaz")
        tesisat(E, w, d, z0)


def tesisat(E, w, d, z0):
    """Kombi alti: 5 baglanti, vanalar, duvara giden beyaz borular."""
    xs = [w - .052, w - .117, w - .177, w - .237, w - .302]              # gidis, sicak su, gaz, soguk su, donus
    yb = .068
    for i, x in enumerate(xs):
        gaz = i == 2
        cyl(f"Kombi_rakor{i}", (x, yb, z0 - .022), .0145 if gaz else .0125, .024, "pirinc_kararmis", "z", 6, .001)
        cyl(f"Kombi_nipel{i}", (x, yb, z0 - .046), .0095, .026, "pirinc_kararmis", "z", 24)
    # kapi tarafindaki ilk baglanti: arasi koyu iki beyaz plastik rakor
    for n, za, zb, rr, m in (("ust", .068, .044, .0175, "pvc_white"), ("orta", .088, .066, .0150, "pirinc_kararmis"), ("alt", .112, .086, .0165, "pvc_white")):
        cyl("Kombi_plastik_rakor_" + n, (xs[0], yb, z0 - za), rr, za - zb, m, "z", 28, .002)
    for i in (4,):
        # siyah kollu kuresel vana
        cyl(f"Kombi_vana{i}", (xs[i], yb, z0 - .088), .0165, .044, "pirinc_kararmis", "z", 28, .003)
        cyl(f"Kombi_vana_mil{i}", (xs[i], yb + .012, z0 - .066), .006, .022, "pirinc_kararmis", "y", 20)
        box(f"Kombi_vana_kol{i}", xs[i] - .008, yb + .033, z0 - .074, xs[i] + .040, yb + .039, z0 - .058, "black_plastic", .003, 3)
    for i, zd in ((0, .79), (1, .80), (3, .80), (4, .79)):
        x = xs[i]
        s = "pvc_white"
        top = z0 - {0: .112, 4: .088}.get(i, .046)
        xd = x + .022                                                    # borular duvarda bir parmak kapiya dogru iniyor
        tube(f"Kombi_boru{i}", [(x, yb, top + .004), (x, yb, top - .015), (xd, .028, top - .115), (xd, .028, zd), (xd, .001, zd)], .0095, s, bend=.022)
        lathe(f"Kombi_boru_rozet{i}", [(.0098, .008), (.016, .007), (.022, .003), (.024, .0005)], s, (xd, 0, zd), "y", 32)
        cyl(f"Kombi_boru_kelepce{i}", (xd, .028, 1.02), .0125, .012, s, "z", 24, .001)
    # gaz: sayac tarafindan gelen siyah borunun kombiye girisi (dogalgaz() ile ayni kotta)
    zg = z0 - .078
    xg = GAZ_X - KOMBI_X                                                 # gaz inisinin yerel x'i
    tube("Kombi_gaz_girisi", [(xg, .030, zg), (xs[2] + .035, .030, zg), (xs[2], yb, zg), (xs[2], yb, z0 - .044)], .0150, "black_paint", bend=.02)
    cyl("Kombi_gaz_vanasi", ((xg + xs[2]) / 2 - .02, .030, zg), .0215, .040, "pirinc_kararmis", "x", 28, .003)
    for s in (-1, 1):
        cyl(f"Kombi_gaz_vana_somun{s}", ((xg + xs[2]) / 2 + s * .026 - .006, .030, zg), .0235, .012, "pirinc_kararmis", "x", 6, .0015)
    box("Kombi_gaz_vana_kol", (xg + xs[2]) / 2 - .012, .0545, zg - .007, (xg + xs[2]) / 2 + .040, .0605, zg + .007, "black_plastic", .003, 3)
    cyl("Kombi_gaz_vana_mil", ((xg + xs[2]) / 2 + .003, .048, zg), .006, .009, "nickel", "y", 20)
    # kucuk sirkulasyon/filtre govdesi (altta koyu gorunen kisim)
    cyl("Kombi_filtre", (xs[3] + .02, yb + .012, z0 - .062), .019, .052, "black_plastic", "z", 28, .003)


# ---------------------------------------------------------------- dogal gaz hatti
def dogalgaz(E):
    r, o = .0165, .031
    z = E.Z(2.085)
    zu = min(E.Z(2.058), E.zB - .040)             # kirisin altindan gecen kisim: boru ile kiris arasinda fayans gorunuyor
    xW, yB, yN = E.xW, E.yQ, E.yN
    x1, x2 = E.xQ + .058, E.xQ + .118             # S donusu: kolonun kosesini doner donmez arka duvara geciyor
    xk = E.xE - GAZ_X                            # kombi inisi
    zg = E.Z(1.30) - .078
    m = "black_paint"
    with group("Mutfak_Dogalgaz_Hatti"):
        xd = E.xC + .0215
        # 1) tezgah kosesindeki inis -> davlumbaz arkasindan yukari -> kolonun iki yuzu -> giris duvari -> kapi ustu -> kiris yuzu
        tube("Gaz_tezgah_inisi", [(xd, E.yS + .040, TZ + .003), (xd, E.yS + .040, z - .060)], .0132, m)
        boru_manson("Gaz_reduksiyon", (xd, E.yS + .040, z - .062), "z")
        tube("Gaz_hatti_1", [(xd, E.yS + .040, z - .070), (xd, E.yS + .040, z), (xd, E.yC + o, z), (xW + o, E.yC + o, z), (xW + o, yB - o, z), (x1, yB - o, z)], r, m, bend=.030)
        # 2) S donusu + kiris altinda kombiye dogru + inis
        tube("Gaz_hatti_2", [(x1 - .002, yB - o, z), (x1 + .02, yB - o, z), (x2, yN - o, zu), (xk, yN - o, zu), (xk, yN - .030, zg), (xk + .03, yN - .030, zg)], r, m, bend=.032)
        for n, p, a in (("a", (xd, E.yC + o - .062, z), "y"), ("c", (xW + o, yB - o - .045, z), "y"), ("c2", (xW + o, yB - o - .125, z), "y"),
                        ("d", (xW + o + .045, yB - o, z), "x"), ("e", (xk - .045, yN - o, zu), "x"), ("f", (xk, yN - o, zu - .045), "z"), ("g", (xk, yN - .030, zg + .045), "z")):
            boru_manson("Gaz_manson_" + n, p, a)
        cyl("Gaz_rakor", (xW + o, yB - o - .112, z), .0245, .030, m, "y", 6, .002)
        # kelepceler: iki parca halka + duvar ayagi
        def kelepce(n, p, ek, duvar):
            q = list(p); q["xyz".index(ek)] -= .008
            cyl("Gaz_kelepce_" + n, tuple(q), r + .0022, .016, m, ek, 32, .001)
            a, b = Vector(p), Vector(duvar)
            t = (b - a).normalized()
            tube("Gaz_kelepce_ayak_" + n, [a + t * r, b], .005, m)
            u = Vector((0, 0, 1)) if ek != "z" else Vector((1, 0, 0))
            c = a + u * (r + .008)
            box("Gaz_kelepce_kulak_" + n, c.x - .006, c.y - .006, c.z - .006, c.x + .006, c.y + .006, c.z + .006, m, .002)
        kelepce("1", (E.xQ + .335, yN - o, zu), "x", (E.xQ + .335, yN - .001, zu))
        kelepce("2", (xk - .30, yN - o, zu), "x", (xk - .30, yN - .001, zu))
        # davlumbazin hemen altindaki kucuk kesme vanasi (kararmis pirinc, kelebek kol)
        zv = E.Z(1.425)
        cyl("Gaz_kesme_vanasi", (xd, E.yS + .040, zv - .016), .0165, .032, "pirinc_koyu", "z", 32, .004)
        for s in (-1, 1):
            cyl(f"Gaz_kesme_somun{s}", (xd, E.yS + .040, zv - .006 + s * .021), .0172, .012, "pirinc_koyu", "z", 6, .0015)
        cyl("Gaz_kesme_mil", (xd, E.yS + .055, zv), .0055, .021, "pirinc_koyu", "y", 20)
        with at(xd, E.yS + .076, 0, zv), tilt("Y", 14):
            box("Gaz_kesme_kol", -.021, -.003, -.0055, .021, .003, .0055, "pirinc_koyu", .0022, 3)


# ---------------------------------------------------------------- kombi duvarindaki elektrik
def elektrik(E):
    zc = E.Z(1.370)
    L = E.xE - E.xW
    xa, xb = E.xW + L * .594, E.xW + L * .705                           # beyaz kutu, krem kapak
    xs = E.xE - .820                                                     # sigorta kutusu
    with group("Mutfak_Elektrik_Kombi_Duvari"), on_wall((0, E.yN), "N"):  # yerel x = -dunya x
        with group("Mutfak_Buat_Beyaz"):
            plate("Buat_beyaz_govde", rrect(-xa - .042, zc - .042, -xa + .042, zc + .042, .006), .0005, .024, "pvc_white", .003, 3)
            plate("Buat_beyaz_kapak", rrect(-xa - .037, zc - .037, -xa + .037, zc + .037, .005), .0242, .0262, "pvc_white", .0012, 2)
        with group("Mutfak_Buat_Krem"):
            plate("Buat_krem_cerceve", rrect(-xb - .041, zc - .034, -xb + .041, zc + .048, .006), .0005, .010, "krem_plastik", .0025, 3)
            plate("Buat_krem_kapak", rrect(-xb - .029, zc - .022, -xb + .029, zc + .036, .004), .0102, .0135, "krem_plastik", .0015, 2)
        with group("Mutfak_Sigorta_Kutusu"):
            zk = E.Z(1.480)
            ds = .056                                                    # govde derinligi
            box("Sigorta_taban", -xs - .054, .0006, zk - .066, -xs + .054, .012, zk + .066, "krem_plastik", .003, 2)
            box("Sigorta_govde", -xs - .052, .0122, zk - .064, -xs + .052, ds, zk + .064, "krem_plastik", .006, 3)
            box("Sigorta_pencere", -xs - .010, ds + .0001, zk - .030, -xs + .026, ds + .0010, zk + .034, "pvc_cream", .0004)
            box("Sigorta_salter", -xs - .002, ds + .0011, zk - .014, -xs + .018, ds + .0075, zk + .018, "black_plastic", .001)
            box("Sigorta_salter_kol", -xs + .002, ds + .0076, zk + .000, -xs + .014, ds + .0190, zk + .010, "black_plastic", .0015)
            for s in (-1, 1):
                cyl("Sigorta_vida", (-xs + s * .040, ds - .0005, zk + s * .052), .004, .0012, "nickel", "y", 16, 0)
        # beyaz kablo: buattan sarkip kutuya; siyah kablo: kutudan kombi altina
        q = lambda x, z, y=.0065: (-x, y, z)
        tube("Kablo_beyaz", [q(xa + .038, zc - .008), q(xa + .080, zc - .015), q(xa + .165, zc - .078), q(xa + .250, zc - .120), q(xa + .340, zc - .137), q(xa + .448, zc - .116), q(xa + .550, zc - .066), q(xa + .660, zc - .058),
                             q(xs - .07, zc - .060), q(xs - .028, zc - .048), q(xs - .022, zk - .062)], .0036, "pvc_white", bend=.05)
        z0 = E.Z(1.30)
        tube("Kablo_siyah", [q(xs - .002, zk - .058, .020), q(xs + .002, zk - .098, .014), q(xs + .032, zk - .142, .012), q(xs + .068, z0 - .004, .034), q(xs + .100, z0 - .022, .058), q(xs + .175, z0 - .026, .084), q(xs + .228, z0 - .012, .10), q(xs + .235, z0 + .012, .11)], .0042, "black_plastic", bend=.04)
    with group("Mutfak_Kiris_Kor_Kapak"), on_wall((0, E.yB), "N"):
        lathe("Kiris_kor_kapak", [(0, .0065), (.030, .006), (.037, .0045), (.040, .0005)], "pvc_white", (-(E.xW + L * .594), 0, E.zB + .150), "y", 48)


# ---------------------------------------------------------------- alci, trim, isik
def alci(E):
    """Kartonpiyer: kiris yuzu, giris duvari, kolon, evye duvari ve balkon tarafindaki alcak kutuyu dolasir."""
    H = E.H
    kut = .140
    xB = E.xE - kut
    s = .120
    with group("Mutfak_Kartonpiyer"):
        def kav(cd, cz, r, a0, a1, n):
            return [(cd + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        # duvardan tavana: iki ince fitil, duz ic bukey, golge kanali, iki kademeli dolgun ust silme
        p = [(.0005, -.1250), (.0050, -.1250)] + kav(.0050, -.1215, .0035, -90, 90, 6) + [(.0060, -.1165)] + kav(.0075, -.1125, .0042, -80, 90, 6) + [(.0100, -.1060)]
        p += [(.0100 + .052 * (1 - math.cos(math.radians(a))), -.1060 + .0560 * math.sin(math.radians(a))) for a in range(0, 91, 9)]
        p += [(.0640, -.0500), (.0640, -.0420), (.0690, -.0400)]
        p += [(.0690 + .030 * math.sin(math.radians(a)), -.0120 - .028 * math.cos(math.radians(a))) for a in range(8, 91, 9)]
        p += [(.0990, -.0100), (.1040, -.0100), (.1080, -.0085), (.1090, -.0060), (.1200, -.0045), (.1200, -.0004)]
        yol = [(xB, E.yB), (E.xW, E.yB), (E.xW, E.yC), (E.xC, E.yC), (E.xC, E.yS), (xB, E.yS)]
        sweep("Kartonpiyer", yol, [(d * s / .12, H + z) for d, z in p], "gypsum", True, smooth=True)
        box("Balkon_duvari_alci_kutu", xB - .0004, E.yS + .0006, H - .1262, E.xE - .0006, E.yB - .0006, H - .0006, "gypsum", .0015, grain=None)
        box("Balkon_duvari_alci_kutu_alti", xB + .004, E.yS + .001, H - .1276, E.xE - .001, E.yB - .001, H - .1264, "alci_golgeli", 0, grain=None)
    with group("Mutfak_Fayans_Kose_Citalari"):
        # fayans dis koselerindeki beyaz PVC ceyrek yuvarlak citalar
        def cita(n, x, y, z0, z1, sx, sy, r=.0075):
            pts = [(0, 0)] + [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 91, 15)]
            pts = [(x - sx * r * .72 + sx * px, y - sy * r * .72 + sy * py) for px, py in pts]
            prism(n, pts, z0, z1, "pvc_white", 0, grain=None)
        cita("Cita_kolon", E.xC, E.yC, TZ + .044, H - .1255, 1, 1)
        cita("Cita_kolon_alt", E.xC, E.yC, .0012, TZ - TK - .001, 1, 1)
        if E.xP < E.xE - .01:
            cita("Cita_plastir", E.xP, E.yP, .0012, H - .1270, -1, 1)
        yb = [E.D["p0"][1], E.D["p1"][1], E.W["p0"][1], E.W["p1"][1]]
        y0, y1 = min(yb), max(yb)
        ym = max(E.W["p0"][1], E.W["p1"][1])
        s0, hh = E.W["sill"], E.W["head"]
        with on_wall((E.xE, 0), "E"):                                   # aciklik kenarlari
            t, k = .0022, .0055
            box("Cita_aciklik_sol", y1 - .001, -.026, .0012, y1 + k, t, hh + .001, "pvc_white", .0015)
            box("Cita_aciklik_sag", y0 - k, -.026, s0, y0 + .001, t, hh + .001, "pvc_white", .0015)
            box("Cita_aciklik_ust", y0 - k, -.026, hh + .0012, y1 + k, t, hh + .010, "pvc_white", .0015, grain="x")
            box("Cita_parapet_ust", y0 - k, -.036, s0 - .0085, ym + .001, t, s0 + .0012, "pvc_white", .0015, grain="x")
            box("Cita_parapet_yan", ym - k, -.036, .0012, ym + .001, t, s0 - .0090, "pvc_white", .0015)
    with group("Mutfak_Duvar_Civisi"), on_wall((E.xW, 0), "W"):
        cyl("Kapi_ustu_civi", (-(E.yK + .43), -.002, E.Z(2.445)), .0018, .020, "steel", "y", 10, 0)


def isik(E):
    """Tavan ortasinda kare beyaz sivaustu LED armatur; duvarlara gore hafif donuk."""
    xc, yc = E.xW + (E.xE - E.xW) * .515, (E.yS + E.yB) / 2 + .02
    with group("Isik_mutfak"), at(xc, yc, 28, E.H):
        a = .125
        prism("Tavan_armatur_govde", rrect(-a, -a, a, a, .012, 6), -.016, -.0006, "lamba_govde", .003, 3, grain=None)
        o = prism("Tavan_armatur_akrilik", rrect(-a + .006, -a + .006, a - .006, a - .006, .016, 6), -.046, -.0165, "lamba_akrilik", .012, 4, grain=None)
        o.visible_shadow = False
        # armatur yanlara da isik verir (kartonpiyer aydinlik, tavan ve kutu alti los): kucuk yumusak kure
        li = bpy.data.lights.new("Mutfak_tavan_isik", "POINT")
        li.shadow_soft_size = .045; li.energy = 54; li.color = (.90, .95, 1.0)
        lo = bpy.data.objects.new("Mutfak_tavan_isik", li)
        lo.matrix_world = lib._stack[-1] @ Matrix.Translation((0, 0, -.066))
        lib._coll[-1].objects.link(lo)


def build(h):
    E = Eksen(h)
    mats(E)
    ust_dolaplar(E)
    davlumbaz(E)
    bati_ust(E)
    tezgah(E)
    alt_dolaplar(E)
    bati_alt(E)
    balkon_dogramasi(E)
    petek(E)
    kombi(E)
    dogalgaz(E)
    elektrik(E)
    alci(E)
    isik(E)
