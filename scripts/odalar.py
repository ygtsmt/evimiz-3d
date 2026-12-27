"""Salon + uc yatak odasi (oda1 balkonlu, oda2 orta, oda3 giris yani).
Tum yerler house.json'dan turetilir (oda konturu, kapi/pencere uclari); buradaki sayilar yalniz boyut ve ofset.
Yerel eksen (on_wall): x=0 duvara BAKAN kisinin SAG ucu, +x sola; y=0 duvar yuzeyi, +y oda; u = sol uctan mesafe.
"""
import math
import random

import bmesh
import bpy

import lib
from lib import *
from fixtures import *

import os
ODA_ISIK = os.environ.get('ODA_ISIK') == '1'      # yatak odalarinin ampulleri fotograflarda sonuk; True -> isiklar yanar
SALON_W = 9           # avizenin her ampulu (W)
DOGRAMA = "dograma"   # pencere + balkon kapisi ahsabi; "mahogany" yapilirsa ortak palete doner
PERVAZ = .055         # ic kapi pervazinin bosluktan disari tasmasi (fixtures.door_frame)


# ---------------------------------------------------------------- malzemeler
def _mats_kur():
    mat("silikon", "#e9e7e2", .45)
    # renk: foto 2, 4, 5, 9, 93'te ahsap/duvar orani; foto 93'te duvar yansimasi rengi soldurmuyor -> parlaklik dusuk
    b = wood_mat("dograma", "oak_veneer_01", "#633429", 1.6, rough=(.36, .52), coat=.05, contrast=.55, nor=.22).node_tree.nodes
    next(n for n in b if n.type == "BSDF_PRINCIPLED").inputs["Specular IOR Level"].default_value = .32
    mat("petek_ic", "#1f211d", .85)
    mat("pirinc_donuk", "#8c7c60", .42, metal=1.0)       # balkon kapisi ve pencere kollari: eskimis pirinc (foto 2, 4, 9)
    mat("vana_gri", "#a2a4a4", .42, metal=.25)
    wood_mat("supurgelik_acik", "oak_veneer_01", "#ccaf93", 1.3, rough=(.3, .45), contrast=.5, nor=.10)
    tile_mat("denizlik_gri", "sill_marble", tint="#dedddb")
    mat("kablo_krem", "#ded4be", .45)
    mat("kablo_gri", "#cbc5b8", .45)
    mat("kablo_koyu", "#4b4743", .5)
    mat("priz_eski", "#cbc8bf", .38)
    mat("ampul_led", "#f3f7ff", .5, emit=110)
    mat("buat_kapak", "#d6d3cd", .5)
    mat("priz_siyah", "#101011", .8)
    mat("duy_koyu", "#80756e", .5)
    mat("mentese_koyu", "#3b2a22", .4, metal=.6)
    glass("avize_cam", rough=.03, tint="#f3f9ff")
    glass("avize_buzlu", rough=.20, tint="#eef6fb")
    wood_mat("esik_ahsap", "oak_veneer_01", "#d6b083", 1.3, rough=(.3, .45), contrast=.55, nor=.12)


# ---------------------------------------------------------------- olcu yardimcilari
def oda(h, rid):
    return next(r for r in h["rooms"] if r["id"] == rid)


def bul(h, tip, oid):
    return next(d for d in h[tip] if d["id"] == oid)


def yuz(h, rid, wall, t):
    """Odanin 'wall' yonundeki duvarinin, t koordinatindaki (N/S icin x, E/W icin y) yuzey konumu."""
    P = oda(h, rid)["polygon"]
    a = 0 if wall in "EW" else 1
    c = [p[a] for p, q in zip(P, P[1:] + P[:1]) if abs(p[a] - q[a]) < 1e-6 and min(p[1 - a], q[1 - a]) - 1e-6 <= t <= max(p[1 - a], q[1 - a]) + 1e-6]
    return max(c) if wall in "EN" else min(c)


def duvarda(h, rid, wall, t, z=0):
    v = yuz(h, rid, wall, t)
    return on_wall((v, t) if wall in "EW" else (t, v), wall, z)


def yon(h, rid, o):
    P = oda(h, rid)["polygon"]
    cx, cy = (sum(p[i] for p in P) / len(P) for i in (0, 1))
    (x0, y0), (x1, y1) = o["p0"], o["p1"]
    if abs(x0 - x1) < 1e-6:
        return "E" if x0 > cx else "W"
    return "N" if y0 > cy else "S"


def aciklik(o, wall):
    """Yerel baslangic (bakan kisinin sag ucu) ve genislik."""
    (x0, y0), (x1, y1) = o["p0"], o["p1"]
    w = math.hypot(x1 - x0, y1 - y0)
    p = {"N": (max(x0, x1), y0), "S": (min(x0, x1), y0), "E": (x0, min(y0, y1)), "W": (x0, max(y0, y1))}[wall]
    return p, w


# iskelette olmayan ama fotograflarda net gorulen parcalar (92, 91, 53, 50, 31, 6)
O2_AYAK, O3_AYAK = .488, .560      # kapi arkasindaki sig ayagin x boyu
KUTU = (.07, .08)                  # oda1 kose boru kutusu


def kiris(h, rid):
    return next(b for b in h["beams"] if b["room"] == rid)


def kontur(h, rid):
    """Supurgeligin izledigi gercek ic kontur (ek ayaklar dahil), saat yonu tersi."""
    P = [tuple(p) for p in oda(h, rid)["polygon"]]
    if rid in ("oda2", "oda3"):
        xe = max(p[0] for p in P); yn = max(p[1] for p in P); yb = kiris(h, rid)["min"][1]
        w = O2_AYAK if rid == "oda2" else O3_AYAK
        i = P.index((xe, yn))
        P[i:i + 1] = [(xe, yb), (xe - w, yb), (xe - w, yn)]
    if rid == "oda1":
        xe = max(p[0] for p in P); y = max(p[1] for p in P if p[0] == xe)
        i = P.index((xe, y))
        P[i:i + 1] = [(xe, y - KUTU[1]), (xe - KUTU[0], y - KUTU[1]), (xe - KUTU[0], y)]
    return P


def ek_yapi(h):
    e = .012
    # salon kapi nisi ustundeki lento: yuzu uzun bati duvariyla ayni duzlemde
    P = oda(h, "salon")["polygon"]; H = oda(h, "salon")["ceiling_h"]
    x0 = min(p[0] for p in P); x1 = sorted({p[0] for p in P})[1]; y0 = min(p[1] for p in P)
    y1 = max(p[1] for p in P if p[0] == x0)
    with group("Salon_Kapi_Nisi_Lentosu"):
        z = 2.110
        plate("Salon_Lento", [(x0 - e, z), (x1 - .004, z), (x1, z + .004), (x1, H + e), (x0 - e, H + e)], y0, y1, "wall_paint", 0, grain=None)
    for rid, z, cik in (("oda2", 2.175, .06), ("oda3", 2.1412, None)):
        P = oda(h, rid)["polygon"]; H = oda(h, rid)["ceiling_h"]; b = kiris(h, rid)
        xe = max(p[0] for p in P); yn = max(p[1] for p in P); yb = b["min"][1]
        w = O2_AYAK if rid == "oda2" else O3_AYAK
        ad = rid.capitalize()
        with group(ad + "_Kapi_Ayagi"):
            box(ad + "_Ayak", xe - w, yb, -.01, xe + e, yn + e, b["z0"] + .002, "wall_paint", 0, grain=None)
        with group(ad + "_Kapi_Duvari_Kirisi"):
            if cik is None:   # oda3: kapi duvari y=0'in guneyinde disari cikiyor, kiris o yuzle ayni hizada
                xf = sorted({p[0] for p in P})[-2]; ys = min(p[1] for p in P if p[0] == xe)
            else:             # oda2: SE kolonundan baslar
                xf = xe - cik; ys = min(p[1] for p in P if p[0] == xe)
            plate(ad + "_Kiris_Kapi", [(xf + .004, z), (xe + e, z), (xe + e, H + e), (xf, H + e), (xf, z + .004)], ys, yb + e, "wall_paint", 0, grain=None)
    P = oda(h, "oda1")["polygon"]; H = oda(h, "oda1")["ceiling_h"]
    xe = max(p[0] for p in P); y = max(p[1] for p in P if p[0] == xe)
    with group("Oda1_Kose_Boru_Kutusu"):
        prism("Oda1_Boru_Kutusu", [(xe - KUTU[0], y + e), (xe - KUTU[0], y - KUTU[1] + .003), (xe - KUTU[0] + .003, y - KUTU[1]), (xe + e, y - KUTU[1]), (xe + e, y + e)], -.01, H + .01, "wall_paint", 0, grain=None)


# ---------------------------------------------------------------- supurgelik
def _sup():
    """5.4 cm, uc yuvarlak fitilli profil (foto 95); ustte duvarla arasinda 1.5 mm koyu aralik kalir."""
    p = [(0, 0), (.0135, 0)]
    for z0, z1 in ((.0012, .0118), (.0142, .0248), (.0272, .0378)):          # fitiller
        c, r = (z0 + z1) / 2, (z1 - z0) / 2
        p += [(.0118 + .0034 * math.cos(math.radians(a)), c + r * math.sin(math.radians(a))) for a in range(-90, 91, 30)]
    return p + [(.0112, .0392), (.0118, .0415), (.0112, .0450), (.0092, .0490), (.0066, .0522), (.0044, .0538), (.0026, .0541), (.0016, .0534), (.0014, .0440), (0, .0438)]


SUP = _sup()


def supurgelik(h, rid):
    P = kontur(h, rid)
    gaps = []
    for d in h["doors"]:
        if rid in d["between"]:
            e = 0 if d["id"].startswith("D_balkon") else PERVAZ
            gaps.append((d["p0"], d["p1"], e))
    segs = []
    n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        k = 1 if abs(a[0] - b[0]) < 1e-6 else 0
        lo, hi = sorted((a[k], b[k])); keep = [(lo, hi)]
        for p, q, e in gaps:
            if abs(p[1 - k] - q[1 - k]) < 1e-6 and abs(p[1 - k] - a[1 - k]) < .25:
                g0, g1 = min(p[k], q[k]) - e, max(p[k], q[k]) + e
                keep = [s for l, r in keep for s in ((l, min(r, g0)), (max(l, g1), r)) if s[1] - s[0] > .004]
        if b[k] < a[k]:
            keep = [(r, l) for l, r in keep[::-1]]
        for s, t in keep:
            f = lambda v: (a[0], v) if k else (v, a[1])
            segs.append([f(s), f(t)])
    ch = []
    for s in segs:
        if ch and math.dist(ch[-1][-1], s[0]) < 1e-6:
            ch[-1].append(s[1])
        else:
            ch.append(list(s))
    if len(ch) > 1 and math.dist(ch[-1][-1], ch[0][0]) < 1e-6:
        ch[0] = ch.pop() + ch[0][1:]
    ad = rid.capitalize()
    with group(ad + "_Supurgelik"):
        for i, c in enumerate(ch):
            sweep(f"{ad}_Supurgelik_{i}", c, SUP, "supurgelik_acik", grain="x", smooth=False)


# ---------------------------------------------------------------- kartonpiyer
def _kavis(cx, cz, r, a0, a1, n=5):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def perdelik(name, path, H, drop=.135, d=.20):
    """Dis duvarlardaki alci perdelik: onu iki kademeli silmeli, arkasi bos (perde rayi icin). path duvar yuzeyinde, oda solda."""
    # foto 2, 9, 93'un parlaklik kesiti: altta ~8.5 cm bombeli bant, ustunde golgeli cukur, sonra tavana acilan kavisli bant
    k = (drop - .085) / .065
    alt = [(-.010, -.0002), (-.003, .0008), (.0015, .005), (.0045, .013), (.0058, .024), (.0058, .036), (.0045, .049), (.0010, .062), (-.0045, .073), (-.0105, .080), (-.0125, .0835)]
    ust = [(-.0125, .0), (-.0118, .006), (-.0085, .014), (-.002, .0215), (.0065, .027), (.0125, .0290), (.0140, .0295), (.0140, .0355), (.0180, .0365), (.0235, .0400), (.0275, .0460), (.0290, .0540), (.0290, .067)]
    on = [(a, -drop + b) for a, b in alt] + [(a, -drop + .085 + b * k) for a, b in ust]
    prof = [(d - .036, H + .002), (d - .036, H - drop + .003), (d - .033, H - drop)] + [(d + a, min(H + b, H + .002)) for a, b in on]
    return sweep(name, path, prof, "gypsum", smooth=True)


def kornis(name, path, H, s=.13):
    """Salonun ic duvarlarindaki ayni takimdan cok kademeli kartonpiyer."""
    k = s / .13
    p = [(0, -.130), (.010, -.1296), (.0160, -.124), (.0195, -.113), (.0205, -.099), (.0190, -.085), (.0150, -.073), (.0105, -.066), (.0092, -.0625)] \
        + [(.0100, -.057), (.0145, -.0485), (.0235, -.0405), (.0360, -.0345), (.0490, -.0315), (.0535, -.0310), (.0540, -.0245), (.0600, -.0235)] \
        + [(.0720, -.0190), (.0810, -.0110), (.0850, -.0020), (.0852, .002), (0, .002)]
    return sweep(name, path, [(a * k, H + b * k if b < 0 else H + .002) for a, b in p], "gypsum", smooth=True)


# ---------------------------------------------------------------- dograma
def _cerceve(ad, w, u0, z0, u1, z1, k, y0, y1, m, bev, kb=None, kt=None):
    """u: sol uctan. Yanlar boydan boya; ust/alt parca dikmenin pahinin icine girer, gecme yalniz kil payi cizgi olarak gorunur."""
    x0, x1 = w - u1, w - u0
    kb, kt, g = kb or k, kt or k, 2 * bev + .001
    box(ad + "_sag", x0, y0, z0, x0 + k, y1, z1, m, bev, 3)
    box(ad + "_sol", x1 - k, y0, z0, x1, y1, z1, m, bev, 3)
    box(ad + "_ust", x0 + k - g, y0 + .001, z1 - kt, x1 - k + g, y1 - .0010, z1 - .0003, m, bev, 3, grain="x")
    box(ad + "_alt", x0 + k - g, y0 + .001, z0 + .0003, x1 - k + g, y1 - .0010, z0 + kb, m, bev, 3, grain="x")


def _halka(ad, x0, z0, x1, z1, yf, q, m):
    """Gonyeli dortgen cita: q = [(iceri mesafe, one kot)] kesiti; damar her kenarin kendi boyunca."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
    R = [[bm.verts.new((x, yf + y, z)) for x, z in ((x0 + a, z0 + a), (x1 - a, z0 + a), (x1 - a, z1 - a), (x0 + a, z1 - a))] for a, y in q]
    t = [0]
    for (a, b), (c, d) in zip(q, q[1:]):
        t.append(t[-1] + math.hypot(c - a, d - b))
    for k, (r, s) in enumerate(zip(R, R[1:])):
        for i in range(4):
            j = (i + 1) % 4
            f = bm.faces.new((r[i], r[j], s[j], s[i]))
            for l, e in zip(f.loops, (k, k, k + 1, k + 1)):
                l[uv].uv = (t[e] + .37 * i + x0, (l.vert.co.x if i % 2 == 0 else l.vert.co.z) + .21 * i)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.y * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return lib._finish(ad, bm, m, 0, smooth=True, uv=False)


def _camlik(ad, w, u0, z0, u1, z1, yf, m, c=.017, cam="glass_clear"):
    """Cam citasi + cam. u/z: cita dis siniri; yf: cerceve on yuzu."""
    x0, x1 = w - u1, w - u0
    q = [(a * c / .017, y) for a, y in ((-.0015, -.034), (-.0015, -.0055), (.0002, -.0020), (.0014, -.0006), (.0055, -.0010), (.0098, -.0050), (.0138, -.0120), (.0166, -.0195), (.017, -.022), (.017, -.034))]
    _halka(ad + "_cita", x0, z0, x1, z1, yf, q, m)
    box(ad + "_cam", x0 + c - .003, yf - .030, z0 + c - .003, x1 - c + .003, yf - .026, z1 - c + .003, cam, 0)


def pencere(h, oid, kulak=(.05, .05), cikma=.045, kalin=.050, kol_z=.500):
    """3 bolmeli kasali pencere: yan sabit camlar, ortada one cikan acilir kanat, ustte 3 vasistas cami; mermer denizlik."""
    o = bul(h, "windows", oid); wall = yon(h, o["room"], o); p, w = aciklik(o, wall); H = o["head"] - o["sill"]
    ad = oid.replace("W_", "Pencere_"); m = DOGRAMA
    s, dr = .095, .070
    # olculer: foto 93, 95 ve 4 pencere duzlemine dik izdusurulup okundu
    F, Ft, Fb, zb = .071, .077, .058, .0045    # kasa yuzu yan/ust/alt, denizlik ust kotu
    c1, c2, hm = .310 * w, .690 * w, .0285     # dikme eksenleri, yari genislik
    zt, ht = .7545 * H, .0255                  # yatay kayit
    with on_wall(p, wall, o["sill"]):
        with group(ad):
            _cerceve(ad + "_kasa", w, .0015, zb, w - .0015, H - .0015, F, -s - dr, -s, m, .004, Fb, Ft)
            box(ad + "_kayit", F - .009, -s - dr + .002, zt - ht, w - F + .009, -s - .0010, zt + ht, m, .004, 3, grain="x")
            for i, c in enumerate((c1, c2)):
                for k, a, b in (("alt", Fb + zb - .009, zt - ht + .009), ("ust", zt + ht - .009, H - Ft + .008)):
                    box(f"{ad}_dikme{i}_{k}", w - c - hm, -s - dr + .004, a, w - c + hm, -s - .0020, b, m, .004, 3)
            for i, (a, b) in enumerate(((F, c1 - hm), (c1 + hm, c2 - hm), (c2 + hm, w - F))):
                _camlik(f"{ad}_ust{i}", w, a, zt + ht, b, H - Ft - .0015, -s - .0016, m)
                if i != 1:
                    _camlik(f"{ad}_sabit{i}", w, a, Fb + zb, b, zt - ht, -s - .0016, m)
            with group(ad + "_Kanat"):
                a, b, z0, z1 = c1 + .025, c2 - .004, .051, zt - .014
                yf, k, kb = -s + .021, .050, .062
                _cerceve(ad + "_kanat", w, a, z0, b, z1, k, -s - .018, yf, m, .005, kb)
                _camlik(ad + "_kanat", w, a + k, z0 + kb, b - k, z1 - k, yf - .0010, m, .015)
                # kol: sol kayitta; T bicimli eski pirinc kol (foto 4 ve 5)
                x, zk = w - a - k * .5, kol_z
                plate(ad + "_kol_ayna", rrect(x - .0125, zk - .031, x + .0125, zk + .031, .007), yf - .001, yf + .007, "pirinc_donuk", .003, 3)
                lathe(ad + "_kol_mil", [(0, .006), (.0112, .006), (.0112, .009), (.0088, .013), (.0072, .022), (.0074, .034), (.0088, .042), (.0060, .047), (0, .048)], "pirinc_donuk", (x, yf, zk), "y", 28)
                tube(ad + "_kol", [(x, yf + .0385, zk + .032), (x, yf + .0430, zk + .012), (x, yf + .0430, zk - .016), (x, yf + .0385, zk - .050)], .0056, "pirinc_donuk", bend=.03)
                for j, (z, r) in enumerate(((zk + .032, .0061), (zk - .050, .0066))):
                    lathe(f"{ad}_kol_uc{j}", [(0, -r)] + [(r * math.sin(math.radians(t)), -r * math.cos(math.radians(t))) for t in range(20, 180, 20)] + [(0, r)], "pirinc_donuk", (x, yf + .0382, z), "z", 20)
                for j, z in enumerate((z0 + .13, z1 - .13)):
                    cyl(f"{ad}_mentese{j}", (w - b - .004, yf - .003, z - .035), .0065, .07, "mentese_koyu", seg=20)
            # dograma ile siva arasindaki beyaz silikon/macun hatti
            for n, a in (("sag", (0, zb, .0055, H)), ("sol", (w - .0055, zb, w, H)), ("ust", (.0055, H - .0055, w - .0055, H))):
                box(f"{ad}_silikon_{n}", a[0] - .002 * (n == "sag"), -s - .002, a[1], a[2] + .002 * (n == "sol"), -s + .005, a[3] + .002 * (n == "ust"), "silikon", .002, 2)
        with group(ad + "_Denizlik"):
            box(ad + "_denizlik", -kulak[1], -s - .012, -kalin + .004, w + kulak[0], cikma, .004, "denizlik_gri", .004, 3, grain=None)
        with group(ad + "_Kose_Profili"):
            kose(ad, w, H, .004)


def kose(ad, w, h, z0):
    """Pencere/kapi boslugu etrafinda ince siva kose profili."""
    a, b = .011, .0028
    box(ad + "_kose_sag", -a, -.004, z0, .0020, b, h + a, "wall_paint", .0018, 2, grain=None)
    box(ad + "_kose_sol", w - .0020, -.004, z0, w + a, b, h + a, "wall_paint", .0018, 2, grain=None)
    box(ad + "_kose_ust", .0020, -.004, h - .0020, w - .0020, b, h + a, "wall_paint", .0018, 2, grain=None)


def balkon_kapi(h, oid, rid, kol="pirinc_donuk"):
    """Balkon kapisi: kasa + one cikan kanat, ustte cam, altta lambri tabla. Kol bakan kisinin saginda (iki kapida da)."""
    o = bul(h, "doors", oid); wall = yon(h, rid, o); p, w = aciklik(o, wall); H = o["height"]
    ad = oid.replace("D_balkon_", "Balkon_Kapisi_"); m = DOGRAMA
    s, dr, esik = .105, .070, .046
    with on_wall(p, wall):
        with group(ad):
            # foto 2 ve 9: kasa yuzu ~8 cm, sonra koyu derz, sonra ~7.5 cm kanat dikmesi; kanat kasayla ayni hizada
            f, ft, g = .081, .076, .0045
            _cerceve(ad + "_kasa", w, .0015, .002, w - .0015, H - .0015, f, -s - dr, -s, m, .004, kb=esik + .010, kt=ft)
            _cerceve(ad + "_binidi", w, f - .010, .010, w - f + .010, H - ft + .008, .028, -s - dr + .003, -s - .040, m, .001, kb=.076, kt=.026)
            yf, k, kt, kb = -s - .0015, .060, .068, .070
            a, b, z0, z1 = f + g, w - f - .0025, esik + .010 + g, H - .0015 - ft - g      # kol tarafinda derz daha dar (foto 2)
            zr0, zr1, bv = .893, .970, .005
            for n, x0, x1 in (("sag", w - b, w - b + k), ("sol", w - a - k, w - a)):
                box(f"{ad}_kanat_{n}", x0, -s - .039, z0, x1, yf, z1, m, bv, 3)
            for n, za, zb in (("ust", z1 - kt, z1 - .0003), ("orta", zr0, zr1), ("alt", z0 + .0003, z0 + kb)):
                box(f"{ad}_kanat_{n}", w - b + k - .011, -s - .038, za, w - a - k + .011, yf - .0010, zb, m, bv, 3, grain="x")
            _camlik(ad + "_kanat", w, a + k, zr1, b - k, z1 - kt, yf - .0010, m, .017)
            # alt tabla: lambri tahtalari + cita
            ta, tb, zc, zd = w - b + k, w - a - k, z0 + kb, zr0
            n = max(3, round((tb - ta) / .0625)); q = (tb - ta) / n
            for i in range(n):
                box(f"{ad}_lambri{i}", ta + i * q - .003 * (i == 0), yf - .034, zc - .004, ta + (i + 1) * q + .003 * (i == n - 1), yf - .013, zd + .004, m, .0018, 2)
            _tabla_cita(ad, ta, zc, tb, zd, yf, m)
            lever(ad + "_kol", w - b + k * .50, 1.06, yf, kol, 1, 1)
            for i, z in enumerate((.26, 1.08, H - .30)):
                cyl(f"{ad}_mentese{i}", (w - a + g / 2, yf + .0015, z - .040), .0055, .08, "mentese_koyu", seg=20)
            for n, c in (("sag", (0, esik, .0055, H)), ("sol", (w - .0055, esik, w, H)), ("ust", (.0055, H - .0055, w - .0055, H))):
                box(f"{ad}_silikon_{n}", c[0] - .002 * (n == "sag"), -s - .002, c[1], c[2] + .002 * (n == "sol"), -s + .005, c[3] + .002 * (n == "ust"), "silikon", .002, 2)
        with group(ad + "_Esik"):
            box(ad + "_esik_citasi", .0005, -s - .010, .0005, w - .0005, -s + .016, .046, "esik_ahsap", .003, 3, grain="x")
            box(ad + "_esik_laminat", .0005, -s, -.008, w - .0005, .0005, .0009, "laminate", 0, grain="y")
        with group(ad + "_Kose_Profili"):
            kose(ad, w, H, .054)


def _tabla_cita(ad, x0, z0, x1, z1, yf, m):
    c = .018
    q = [(0, -.030), (0, -.003), (.005, -.0025), (.010, -.005), (c - .002, -.0105), (c, -.016)]
    _halka(ad + "_tabla_cita", x0, z0, x1, z1, yf, q, m)


# ---------------------------------------------------------------- petek
def petek(name, w, vana, z=.12, h=.60, off=.035, d=.100):
    """Panel petek. x: 0..w (0 = bakan kisinin sagi). vana: 'R'/'L' bakan kisiye gore. On yuz presli dikey kanalli tek sac."""
    m = "radiator_white"
    y0, y1 = off, off + d
    with group(name), at(z=z):
        nr = max(6, round((w - .044) / .025)); p = (w - .044) / nr      # kanal adimi foto 4 ve 95'ten 25 mm
        X = [0, .002, .005, .009, .020]
        for i in range(nr):
            X += [.022 + (i + t) * p for t in (0, .10, .20, .30, .42, .58, .70, .80, .90)]
        X += [w - .022, w - .020, w - .009, w - .005, w - .002, w]
        X = sorted(set(round(x, 5) for x in X))
        Z = [0, .002, .005, .009, .030, .036, .043, .050, .056]
        Z = Z + [h - v for v in Z[::-1]]

        def kenar(t):
            return .008 * (1 - min(t / .009, 1)) ** 2

        def kanal(x):
            t = (x - .022) / p
            if t < 0 or t > nr:
                return 0
            t = t % 1
            t = min(t, 1 - t)           # 0: kanal ortasi, .5: sirt
            return .5 * (1 + math.cos(math.pi * min(t / .30, 1)))

        def solma(v):
            v = min(v, h - v)
            t = max(0, min(1, (v - .030) / .026))
            return t * t * (3 - 2 * t)
        bm = bmesh.new()
        G = [[bm.verts.new((x, y1 - .0065 * kanal(x) * solma(v) - max(kenar(min(x, w - x)), kenar(min(v, h - v))), v)) for x in X] for v in Z]
        for r, s in zip(G, G[1:]):
            for i in range(len(X) - 1):
                bm.faces.new((r[i], s[i], s[i + 1], r[i + 1]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if sum(f.normal.y for f in bm.faces) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        lib._finish(name + "_on_sac", bm, m, 0, smooth=True)
        ye = y1 - .0078
        box(name + "_yan_sag", 0, y0, .006, .0016, ye, h - .001, m, .0006, 2)
        box(name + "_yan_sol", w - .0016, y0, .006, w, ye, h - .001, m, .0006, 2)
        box(name + "_arka_sac", .004, y0, .004, w - .004, y0 + .014, h - .026, m, .004, 3)
        box(name + "_alt_kivrim", .002, ye - .014, .0002, w - .002, ye, .0016, m, 0)
        box(name + "_ic", .004, y0 + .0145, .02, w - .004, ye - .003, h - .020, "petek_ic", 0)
        # ust izgara: foto 4 ve 54 -> tek sira lamel, 10.4 mm adim, iki uc 22 mm kapali; lamel ince ve sig, arasi karanlik
        e = .022
        box(name + "_izgara_on", .0018, ye - .0040, h - .010, w - .0018, ye - .0002, h - .0008, m, .0015, 2)
        box(name + "_izgara_arka", .0018, y0 + .001, h - .010, w - .0018, y0 + .0075, h - .0008, m, .002, 2)
        for n, x0, x1 in (("sag", .0018, e), ("sol", w - e, w - .0018)):
            box(f"{name}_izgara_{n}", x0, y0 + .007, h - .010, x1, ye - .0036, h - .0014, m, .0008, 1)
        k = round((w - 2 * e) / .0104)
        bm = bmesh.new()          # tum lameller tek nesne
        for i in range(1, k):
            x = e + i * (w - 2 * e) / k
            bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((x, (y0 + ye) / 2 + .0017, h - .0050)) @ Matrix.Diagonal((.0015, ye - y0 - .0106, .0048, 1)))
        lib._finish(name + "_izgara_lamel", bm, m, 0)
        # vanalar: kose vana; boru duvardan gelir, rakor petege, volan ODAYA bakar (foto 4 ve 95'te govdeden ~7 cm onde gri volan)
        s = -1 if vana == "R" else 1
        x = 0 if vana == "R" else w
        yc = y0 + .042; xv = x + s * .036; za = .027       # baglanti ekseni uclardan 27 mm
        for zz, ust in ((h - za, True), (za, False)):
            n = name + ("_vana_ust" if ust else "_vana_alt")
            cyl(n + "_nipel", (x - s * .003, yc, zz), .0100, s * .012, "chrome", "x", 24)
            cyl(n + "_somun", (x + s * .008, yc, zz), .0148, s * .014, "chrome", "x", 6, bevel=.0014)
            cyl(n + "_govde", (x + s * .021, yc, zz), .0112, s * .018, "chrome", "x", 28)
            lathe(n + "_govde_y", [(0, -.021), (.0118, -.021), (.0126, -.019), (.0126, .012), (.0115, .015), (.0088, .017), (.0088, .028), (0, .028)], "chrome", (xv, yc, zz), "y", 32)
            cyl(n + "_somun2", (xv, yc - .020, zz), .0135, -.012, "chrome", "y", 6, bevel=.0014)
            cyl(n + "_kuyruk", (xv, yc - .031, zz), .0078, -(yc - .031) - .004, m, "y", 20)
            lathe(n + "_rozet", [(0, .0060), (.012, .0060), (.0165, .0052), (.0205, .0028), (.0215, .0004), (0, .0004)], m, (xv, 0, zz), "y", 40)
            k = 1 if ust else .86
            pr = [(0, .024), (.0125, .024), (.0142, .026), (.0150, .032), (.0166, .040), (.0170, .050), (.0166, .058), (.0145, .0625), (.0090, .0645), (0, .0650)]
            lathe(n + "_volan", [(r * k, .024 + (t - .024) * k) for r, t in pr], "vana_gri", (xv, yc, zz), "y", 40)
            for i in range(10):          # volanin tutma cikintilari
                t = 2 * math.pi * (i + .5) / 10; q = .0162 * k
                cyl(f"{n}_volan_dis{i}", (xv + q * math.cos(t), yc + .037 * k + .003, zz + q * math.sin(t)), .0019, .018 * k, "vana_gri", "y", 10, bevel=.0012)
        xo = w if vana == "R" else 0
        for zz, ust in ((h - za, True), (za, False)):      # karsi uc: ustte hava purjoru, altta kor tapa (foto 5)
            n = name + ("_purjor" if ust else "_tapa")
            cyl(n, (xo, yc, zz), .0170, -s * .0045, "vana_gri", "x", 36, bevel=.0012)
            cyl(n + "_alti", (xo - s * .004, yc, zz), .0112, -s * .0050, "vana_gri", "x", 6, bevel=.0010)
            if ust:
                cyl(n + "_vida", (xo - s * .0085, yc, zz), .0052, -s * .0050, "chrome", "x", 20, bevel=.0006)
        # duvar askilari
        for i, x in enumerate((w * .18, w * .82)):
            box(f"{name}_aski{i}", x - .015, .0005, .08, x + .015, y0 + .001, h - .06, m, .001)


# ---------------------------------------------------------------- elektrik
def kapak(name, x, z, tip, egim=0, dy=0):
    """tip: tv | tel | anahtar | priz | kor"""
    if tip in ("anahtar", "priz"):
        switch(name, x, z, "switch" if tip == "anahtar" else "socket", "priz_eski"); return
    m = "priz_eski"
    with group(name), at(x, dy, 0, z), tilt("Y", egim):
        if dy:   # gevsemis kapagin arkasindaki kasa
            box(name + "_arka", -.030, -dy + .0004, -.030, .030, .001, .030, "pvc_cream", .002)
        plate(name + "_cerceve", rrect(-.041, -.041, .041, .041, .007), 0, .009, m, .0025, 3)
        plate(name + "_gobek", rrect(-.029, -.029, .029, .029, .003), .009, .0115, m, .0015, 2)
        if tip == "tv":
            for i, x in enumerate((-.0125, .0125)):
                cyl(f"{name}_halka{i}", (x, .011, .0), .0072, .0035, "nickel", "y", 28)
                cyl(f"{name}_yuva{i}", (x, .0142, .0), .0045, .0006, "priz_siyah", "y", 20, bevel=0)
        elif tip == "tel":
            box(name + "_yuva", -.0065, .0110, -.010, .0065, .0122, .002, "priz_siyah", 0)
            box(name + "_yuva2", -.0035, .0110, -.013, .0035, .0121, -.0095, "priz_siyah", 0)


def yuvarlak_kapak(name, x, z, r=.040):
    with group(name):
        lathe(name + "_kapak", [(0, .0042), (r - .010, .0042), (r - .004, .0036), (r - .0008, .002), (r, .0002)], "buat_kapak", (x, 0, z), "y", 56)


def egri(name, pts, r, m, res=3):
    """Serbest kablo: noktalardan Catmull-Rom."""
    P = [Vector(p) for p in pts]; P = [P[0]] + P + [P[-1]]
    out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(6):
            t = i / 6
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-1])
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(out) - 1)
    for q, v in zip(sp.points, out):
        q.co = (*v, 1)
    sp.use_smooth = True
    o = bpy.data.objects.new(name, cu); lib._coll[-1].objects.link(o); o.matrix_world = lib._stack[-1].copy()
    cu.materials.append(M(m))
    return o


def yumak(rnd, R, tur, basik=.8, yuk=.05, egim=(0, 0), ic=.45, r=.0026, n=16):
    """Dagilmis kablo yumagi: her tur kendi capinda, kaymis ve egik; yaricap yumusak dalgalanir, uste binen turlar yukselir.
    egim=(yon derece, yatiklik derece): yumak duvara yaslaniyorsa."""
    f1, f2, f3 = (rnd.uniform(0, 6.28) for _ in range(3))
    tp = [(ic + (1 - ic) * rnd.random() ** .6, rnd.uniform(-.16, .16) * R, rnd.uniform(-.16, .16) * R, rnd.uniform(0, 6.28), rnd.uniform(.05, .32), rnd.random()) for _ in range(tur + 2)]
    yn, ey = math.radians(egim[0]), math.radians(egim[1])
    pts = []
    for i in range(tur * n + 1):
        t = i / n; k = int(t); u = t - k; u = u * u * (3 - 2 * u)
        kr, cx, cy, fz, eg, h0 = (a + (b - a) * u for a, b in zip(tp[k], tp[k + 1]))
        a = 2 * math.pi * t
        q = R * kr * (1 + .10 * math.sin(2 * a * .93 + f1) + .06 * math.sin(3 * a * 1.07 + f2))
        x, y = cx + q * math.cos(a), basik * (cy + q * math.sin(a))
        z = yuk * (.25 + .75 * h0) * (.5 + .5 * math.sin(a + fz)) + R * eg * .10 * (1 + math.sin(2.3 * a + f3))
        if egim[1]:       # duvara yaslanan yumak: egim yonunde yuksel
            d = x * math.cos(yn) + y * math.sin(yn) + R
            x -= math.cos(yn) * d * (1 - math.cos(ey)); y -= math.sin(yn) * d * (1 - math.cos(ey)); z = z * .5 + d * math.sin(ey)
        pts.append((x, y, z + r + .0006))
    return pts


# ---------------------------------------------------------------- tavan
def sekizgen_gobek(name, H, r=.215):
    """Kademeli sekizgen alci tavan gobegi, kenarlari duvarlara paralel."""
    k = 1 / math.cos(math.radians(22.5))
    pr = [(r, .002), (r, -.007), (r - .004, -.011), (r - .012, -.013), (r - .020, -.013), (r - .026, -.019), (r - .060, -.021), (r - .066, -.021),
          (r - .072, -.028), (r - .108, -.030), (r - .114, -.030), (r - .120, -.036), (r - .150, -.038), (r - .155, -.041), (0, -.042)]
    with at(rot=22.5):
        o = lathe(name + "_gobek", [(a * k, H + z) for a, z in pr], "gypsum", seg=8)
    for q in o.data.polygons:
        q.use_smooth = False
    return o


def sarkit(h, rid, dx=0, dy=0):
    """Yatak odasi: sekizgen gobek + konik kapak + kordon + duy (ampul yok/sonuk)."""
    R = oda(h, rid); P = R["polygon"]; H = R["ceiling_h"]; ad = rid.capitalize()
    x = (min(p[0] for p in P) + max(p[0] for p in P)) / 2 + dx; y = (min(p[1] for p in P) + max(p[1] for p in P)) / 2 + dy
    with at(x, y):
        with group(ad + "_Tavan_Gobegi"):
            sekizgen_gobek(ad, H)
        with group(ad + "_Sarkit"):
            b = H - .041
            lathe(ad + "_kapak", [(0, b), (.040, b), (.043, b - .005), (.0425, b - .018), (.0375, b - .048), (.029, b - .078), (.0235, b - .096), (.020, b - .101), (.004, b - .102)], "duy_koyu", seg=40)
            cyl(ad + "_kordon", (0, 0, b - .235), .0032, .234, "duy_koyu", seg=12, bevel=0)
            z = b - .229
            lathe(ad + "_duy", [(0, z + .006), (.007, z + .005), (.010, z), (.0165, z - .006), (.0195, z - .014), (.020, z - .034), (.0215, z - .036), (.0215, z - .048), (.0205, z - .062),
                                (.019, z - .068), (.0165, z - .068), (.0160, z - .050), (0, z - .048)], "duy_koyu", seg=40)
        with group("Isik_" + rid):
            z = b - .229 - .066
            bl = lathe(ad + "_Ampul", [(0, z - .085), (.012, z - .083), (.022, z - .075), (.029, z - .060), (.030, z - .048), (.026, z - .032), (.017, z - .016), (.0135, z - .004), (.0135, z + .010)], "lamp_white", seg=32)
            bl.visible_shadow = False
            li = bpy.data.lights.new(ad + "_Isik", "POINT"); li.energy = 70; li.color = (.88, .94, 1); li.shadow_soft_size = .035
            o = bpy.data.objects.new(ad + "_Isik", li); o.matrix_world = lib._stack[-1] @ Matrix.Translation((0, 0, z - .055))
            lib._coll[-1].objects.link(o)
            for q in (bl, o):
                q.hide_render = q.hide_viewport = not ODA_ISIK


def yaprak(name, yol, gen, t, m):
    """Bombeli kristal yaprak: yol [(r,z)], gen: her noktada yari genislik."""
    def yumusat(P):
        P = [P[0]] + list(P) + [P[-1]]
        o = [.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(P, P[1:], P[2:], P[3:]) for t in (0, .25, .5, .75)]
        return o + [P[-1]]
    yol = list(zip(yumusat([q[0] for q in yol]), yumusat([q[1] for q in yol]))); gen = yumusat(gen)
    bm = bmesh.new(); R = []
    n = len(yol)
    for i, ((r, z), g) in enumerate(zip(yol, gen)):
        a, b = yol[max(0, i - 1)], yol[min(n - 1, i + 1)]
        d = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized(); nr = Vector((-d.z, 0, d.x))
        c = Vector((r, 0, z))
        R.append([bm.verts.new(c + nr * (k * t) + Vector((0, s * g, 0))) for s, k in ((-1, 0), (-.55, .55), (0, 1), (.55, .55), (1, 0), (.55, -.35), (0, -.5), (-.55, -.35))])
    for p, q in zip(R, R[1:]):
        for i in range(8):
            j = (i + 1) % 8
            bm.faces.new((p[i], p[j], q[j], q[i]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return lib._finish(name, bm, m, 0, smooth=True)


def avize(h):
    """Salon avizesi: krom govde, iki sira bombeli kristal yaprak, altta uzun damlalar, 6 soguk beyaz ampul."""
    R = oda(h, "salon"); P = R["polygon"]; H = R["ceiling_h"]
    x = (sorted({p[0] for p in P})[1] + max(p[0] for p in P)) / 2; y = (min(p[1] for p in P) + max(p[1] for p in P)) / 2 + .07
    dz = H - 2.66; H = 2.66                    # govde kotlari 2.66 m tavana gore yazili; tavan degisirse avize birlikte kayar
    with at(x, y, 0, dz):
        with group("Salon_Avize"):
            lathe("Avize_tavan_kapagi", [(0, H), (.062, H), (.066, H - .004), (.064, H - .016), (.050, H - .026), (.018, H - .032), (.012, H - .040), (0, H - .040)], "chrome")
            cyl("Avize_boru", (0, 0, 2.372), .0085, H - .036 - 2.372, "chrome", seg=24)
            lathe("Avize_govde", [(0, 2.402), (.020, 2.402), (.030, 2.394), (.150, 2.388), (.168, 2.384), (.171, 2.378), (.168, 2.372), (.060, 2.366), (.040, 2.350), (.022, 2.330), (0, 2.326)], "chrome")
            for r, z in ((.160, 2.372), (.112, 2.150)):
                lathe("Avize_halka", [(r + .004 * math.cos(a), z + .004 * math.sin(a)) for a in [i * math.pi / 4 for i in range(9)]], "chrome", seg=72)
            cyl("Avize_mil", (0, 0, 2.150), .005, .19, "chrome", seg=16)
            for i in range(3):
                with at(rot=60 * i):
                    cyl("Avize_kol", (-.112, 0, 2.150), .003, .224, "chrome", "x", 12, bevel=0)
            ust = ([(.158, 2.388), (.190, 2.384), (.222, 2.362), (.244, 2.330), (.252, 2.296), (.247, 2.266)], [.012, .022, .028, .027, .020, .006])
            alt = ([(.160, 2.368), (.196, 2.340), (.214, 2.296), (.212, 2.246), (.190, 2.196), (.152, 2.158), (.112, 2.146)], [.010, .024, .031, .031, .026, .018, .008])
            n = 16
            for i in range(n):
                with at(rot=360 / n * i):
                    yaprak("Avize_yaprak_ust", *ust, .0055, "avize_cam")
                with at(rot=360 / n * (i + .5)):
                    yaprak("Avize_yaprak_alt", *alt, .005, "avize_buzlu")
            for i in range(6):
                a = math.radians(60 * i + 12)
                with at(.112 * math.cos(a), .112 * math.sin(a)):
                    z = 2.146
                    cyl("Avize_damla_teli", (0, 0, z - .058), .0011, .058, "chrome", seg=8, bevel=0)
                    for j, (d, q) in enumerate(((.010, .0060), (.0235, .0072), (.0385, .0082))):
                        lathe(f"Avize_boncuk{j}", [(0, z - d + q), (q * .70, z - d + q * .62), (q, z - d), (q * .70, z - d - q * .62), (0, z - d - q)], "avize_cam", seg=8)
                    lathe("Avize_damla", [(0, z - .048), (.0040, z - .0495), (.0075, z - .057), (.0125, z - .068), (.0172, z - .080), (.0195, z - .091), (.0190, z - .099), (.0150, z - .107), (.0080, z - .1125), (0, z - .114)], "avize_cam", seg=12)
        with group("Isik_salon"):
            for i in range(6):
                a = math.radians(60 * i + 30)
                with at(.092 * math.cos(a), .092 * math.sin(a)):
                    cyl("Avize_duy", (0, 0, 2.325), .014, .048, "chrome", seg=24)
                    b = lathe("Avize_ampul", [(0, 2.232), (.010, 2.234), (.018, 2.242), (.0215, 2.256), (.020, 2.275), (.015, 2.296), (.012, 2.312), (.012, 2.326)], "ampul_led", seg=28)
                    b.visible_shadow = False
                    li = bpy.data.lights.new("Avize_isik", "POINT"); li.energy = SALON_W; li.color = (.84, .92, 1); li.shadow_soft_size = .022
                    o = bpy.data.objects.new("Avize_isik", li); o.matrix_world = lib._stack[-1] @ Matrix.Translation((0, 0, 2.258))
                    lib._coll[-1].objects.link(o)


# ---------------------------------------------------------------- odalar
def salon(h):
    R = oda(h, "salon"); P = R["polygon"]; H = R["ceiling_h"]
    xs = sorted({p[0] for p in P}); ys = sorted({p[1] for p in P})
    xw, xn, xe = xs[0], xs[1], xs[-1]           # nis arka duvari, uzun bati duvari, dogu duvari
    y0, y1 = ys[0], ys[-1]; yn = max(p[1] for p in P if p[0] == xw)
    pencere(h, "W_salon_N", (.030, .075), .048, .056, .455)
    pencere(h, "W_salon_E", (.028, .085), .055, .056, .492)
    balkon_kapi(h, "D_balkon_salon", "salon")
    N, E = bul(h, "windows", "W_salon_N"), bul(h, "windows", "W_salon_E")
    # petekler: kuzey -> pencerenin bati ucundan, dogu -> pencerenin guney ucundan
    w = .885; a = min(N["p0"][0], N["p1"][0]) - .020
    with duvarda(h, "salon", "N", a + w):
        petek("Salon_Petek_Kuzey", w, "L", z=.112)
    w = .905; a = min(E["p0"][1], E["p1"][1]) + .015
    with duvarda(h, "salon", "E", a):
        petek("Salon_Petek_Dogu", w, "R", z=.122)
    # kartonpiyer: dis duvarlarda perdelik, ic duvarlarda kademeli silme
    dx = .20
    with group("Salon_Perdelik_Dogu_Kuzey"):
        perdelik("Salon_perdelik", [(xs[-2], y0), (xs[-2], y1), (xn, y1)], H, .150, dx)
    with group("Salon_Kartonpiyer_Bati_Guney"):
        kornis("Salon_kartonpiyer", [(xn, y1 - dx + .025), (xn, y0), (xs[-2] - dx + .025, y0)], H)
    supurgelik(h, "salon")
    # bati duvari: nis kosesinden itibaren
    with duvarda(h, "salon", "W", yn + .290):
        kapak("Salon_Anahtar", 0, 1.366, "anahtar")
    zp = .587
    for i, (d, tip) in enumerate(((2.006, "tv"), (2.148, "tel"))):
        with duvarda(h, "salon", "W", yn + d):
            kapak(f"Salon_Priz_{tip.upper()}", 0, zp, tip, 0 if i == 0 else 3, 0 if i == 0 else .012)
    yb = yn + 2.300
    with duvarda(h, "salon", "W", yb), group("Salon_Acik_Buat"):
        lathe("Salon_buat_kenar", [(.0295, .0006), (.0300, .0030), (.0340, .0032), (.0350, .0022), (.0352, .0003)], "black_plastic", (0, 0, zp + .004), "y", 48)
        cyl("Salon_buat_ici", (0, .0004, zp + .004), .0300, .0006, "priz_siyah", "y", 48, bevel=0)
        for i, (mm, a) in enumerate((("kablo_krem", 20), ("kablo_gri", 140), ("kablo_koyu", 250))):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            egri(f"Salon_buat_tel{i}", [(c * .018, .001, zp + s * .018), (c * .012, .012, zp + s * .010), (c * -.004, .016, zp - s * .004), (c * -.014, .008, zp - .012 * s)], .0014, mm, 2)
    for i, (d, z) in enumerate(((-1.34, 1.392), (-1.764, .586))):
        with duvarda(h, "salon", "S", xe + d):
            kapak(("Salon_Anahtar_Guney", "Salon_Priz_Guney")[i], 0, z, ("kor", "priz")[i])
    # duvardan cikan bosta kablolar (foto 3, 5, 6): duvara yakin tonda ince kablolar, yerde bir dagilmis, bir de duvara yaslanmis yumak
    rnd = random.Random(11)
    y2 = yn + 2.148
    zs = SUP[-1][1] + .0108           # supurgelik ustu
    with group("Salon_Kablolar"), at(xn, 0):
        egri("Kablo_telefon", [(.012, y2 + .020, zp - .036), (.009, y2 + .022, zp - .075), (.004, y2 + .012, zp - .16), (.004, y2 + .004, zp - .28), (.005, y2 + .002, .17), (.010, y2 - .024, .085),
                               (.020, y2 - .050, .054), (.026, y2 - .060, .020), (.050, y2 - .070, .0035), (.120, y2 - .085, .0035), (.190, y2 - .060, .004)]
             + [(.315 + a, y2 - .045 + b, c) for a, b, c in yumak(rnd, .165, 3, .86, .010, ic=.90)] + [(.46, y2 + .10, .004), (.54, y2 + .17, .0035), (.60, y2 + .12, .0035)], .0023, "kablo_krem")
        egri("Kablo_telefon_yumak", [(.315 + a, y2 - .040 + b, c + .003) for a, b, c in yumak(rnd, .118, 15, .84, .055, ic=.42, n=14)] + [(.37, y2 + .055, .020), (.40, y2 + .10, .004), (.36, y2 + .13, .0035)], .0024, "kablo_gri")
        egri("Kablo_buat", [(.010, yb - .004, zp - .012), (.014, yb, zp - .045), (.005, yb + .004, zp - .10), (.004, yb + .002, .30), (.004, yb - .006, .13), (.012, yb - .030, .105), (.018, yb - .045, .080), (.016, yb - .015, zs + .003), (.0100, yb + .06, zs),
                            (.0095, yb + .25, zs + .0004), (.0090, yb + .42, zs), (.0095, yb + .58, zs + .0004), (.012, yb + .66, zs + .012), (.018, yb + .70, zs + .040), (.026, yb + .73, zs + .050)]
             + [(.088 + a, yb + .80 + b, c) for a, b, c in yumak(rnd, .066, 11, 1.05, .035, egim=(180, 42), ic=.55, r=.0024)] + [(.030, yb + .72, .090), (.016, yb + .66, .125), (.013, yb + .61, .100), (.016, yb + .60, .062)], .0024, "kablo_gri")
        egri("Kablo_buat_halka", [(.0005, yb - .010, zp + .016), (.016, yb - .022, zp + .018), (.024, yb - .034, zp + .004), (.022, yb - .034, zp - .012), (.012, yb - .022, zp - .020), (.0005, yb - .008, zp - .012)], .0016, "priz_siyah")
    avize(h)


def yatak(h, rid, wid, petek_ofs, petek_w, vana, petek_z=.128):
    """Ortak: pencere, petek (sag uctan ofsetle), sarkit, supurgelik."""
    o = bul(h, "windows", wid); wall = yon(h, rid, o); p, w = aciklik(o, wall)
    pencere(h, wid)
    with on_wall(p, wall), at(petek_ofs):
        petek(f"{rid.capitalize()}_Petek", petek_w, vana, z=petek_z)
    supurgelik(h, rid)


def oda1(h):
    R = oda(h, "oda1"); P = R["polygon"]; H = R["ceiling_h"]
    xw, xp = sorted({p[0] for p in P})[:2]; xc = sorted({p[0] for p in P})[2]; xe = max(p[0] for p in P)
    y0, y1 = min(p[1] for p in P), max(p[1] for p in P); yp = max(p[1] for p in P if p[0] == xw)
    yatak(h, "oda1", "W_oda1", .345, 1.240, "R")
    balkon_kapi(h, "D_balkon_oda1", "oda1")
    with group("Oda1_Perdelik_Bati"):
        perdelik("Oda1_perdelik_bati", [(xw, y0 + 1.70), (xw, y0)], H, .155)   # foto 10 ve 40: kapinin 0.84 m otesinde biter
    with group("Oda1_Perdelik_Kuzey"):
        perdelik("Oda1_perdelik_kuzey", [(xc, y1), (xp, y1)], H, .155)
    d = bul(h, "doors", "D_oda1"); yk = max(d["p0"][1], d["p1"][1])
    with duvarda(h, "oda1", "E", yk + .330):
        kapak("Oda1_Anahtar", 0, 1.392, "anahtar")
    with duvarda(h, "oda1", "E", yk + 1.090):
        kapak("Oda1_Priz", 0, .612, "priz")
    # guney duvari dibinde supurgelikten cikan kivrik kablo ucu
    with at(xw + 1.19, y0), group("Oda1_Kablo_Ucu"):
        egri("Oda1_kablo", [(-.05, .004, .056), (-.03, .015, .062), (0, .030, .058), (.030, .046, .040), (.040, .056, .018), (.022, .064, .006), (-.012, .066, .0045), (-.032, .056, .010), (-.026, .044, .022), (-.004, .042, .030)], .0032, "kablo_koyu")
    sarkit(h, "oda1", .170, -.150)


def oda2(h):
    R = oda(h, "oda2"); P = R["polygon"]; H = R["ceiling_h"]
    xw = min(p[0] for p in P); y0 = min(p[1] for p in P); yk = max(p[1] for p in P if p[0] == xw)
    yatak(h, "oda2", "W_oda2", .055, 1.085, "R")
    with group("Oda2_Perdelik"):
        perdelik("Oda2_perdelik", [(xw, yk), (xw, y0)], H, .150)
    d = bul(h, "doors", "D_oda2"); y = min(d["p0"][1], d["p1"][1])
    with duvarda(h, "oda2", "E", y - .295):
        kapak("Oda2_Anahtar", 0, 1.434, "anahtar")
    for o, tip in ((.733, "priz"), (.912, "tv"), (1.100, "tel")):
        with duvarda(h, "oda2", "E", y - o):
            kapak({"priz": "Oda2_Priz", "tv": "Oda2_Priz_TV", "tel": "Oda2_Priz_Telefon"}[tip], 0, .594, tip)
    sarkit(h, "oda2", .28, .10)


def oda3(h):
    R = oda(h, "oda3"); P = R["polygon"]; H = R["ceiling_h"]
    xs = sorted({p[0] for p in P}); xw, xe, xb = xs[0], xs[-1], xs[-2]
    yk = max(p[1] for p in P if p[0] == xw); y0 = min(p[1] for p in P if p[0] == xw)
    yatak(h, "oda3", "W_oda3", -.010, .885, "R", .132)
    with group("Oda3_Perdelik"):
        perdelik("Oda3_perdelik", [(xw, yk), (xw, y0)], H)
    d = bul(h, "doors", "D_oda3"); y = min(d["p0"][1], d["p1"][1])
    with duvarda(h, "oda3", "E", y - .311):
        kapak("Oda3_Anahtar", 0, 1.396, "anahtar")
    with duvarda(h, "oda3", "E", y - .580):
        kapak("Oda3_Priz", 0, .610, "priz")
    # kapi ustu kirisinde iki kor buat kapagi
    for i, o in enumerate((-.035, -.410)):
        with on_wall((xb, y + o), "E"):
            yuvarlak_kapak(f"Oda3_Buat_Kapagi_{i + 1}", 0, 2.291)
    # pencere tarafi kolonunda iki civi
    xk = sorted({p[0] for p in P if p[1] == yk and p[0] > xw})[0]
    with on_wall((xk, yk + .018), "W"), group("Oda3_Kolon_Civileri"):
        for z in (1.114, .760):
            cyl("Oda3_civi", (0, .0003, z), .0030, .009, "mentese_koyu", "y", 12, bevel=.0005)
    sarkit(h, "oda3")


def build(h):
    _mats_kur()
    ek_yapi(h)
    with group("Salon"):
        salon(h)
    for f, ad in ((oda1, "Oda1"), (oda2, "Oda2"), (oda3, "Oda3")):
        with group(ad):
            f(h)
