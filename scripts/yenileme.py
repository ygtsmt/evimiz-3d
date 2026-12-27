"""Yenileme (27 Aralik 2026): beyaz duz supurgelik, sade ic bukey kartonpiyer, parkenin kapidan kesintisiz gectigi esikler, parke-fayans gecis citasi.
Eski parcalar silinmez: sayfa ya yenileri ya eskileri gosterir ("Tadilatsiz hali"). Yeni birimlerin adi '_Yeni' ile biter, eskiler data/yenileme.json 'eski'.
Parkenin kendisi, kapilar ve parke dosenen yuzeyler: data/yenileme.json (sayfa uygular). Olculer fotograftan tahmindir.
"""
import json
import math
from pathlib import Path

import lib as _L
from lib import *

import hol
import odalar
from mutfak import Eksen

R = Path(__file__).resolve().parent.parent
Y = json.loads((R / "data/yenileme.json").read_text())
PERVAZ = Y["kapi_pervaz"]     # yeni kapi kasasinin acikliktan disari tasmasi: supurgelik orada biter
SUP_H, SUP_T = .100, .016     # supurgelik yuksekligi, kalinligi
KP_S = .120                   # kartonpiyer: duvardan .12, tavandan .12
CITA = .010                   # parke-fayans citasinin eni


def _mats():
    mat("supurgelik_beyaz", "#efeee9", .36)
    mat("kartonpiyer_beyaz", "#f0efeb", .55)
    mat("cita_gumus", "#d3d4d3", .30, metal=.85)


# ---------------------------------------------------------------- kesitler (d: duvardan odaya, z)
def _sup():
    """Duz, ustu hafif egimli: on yuz 9 cm, ust kenar duvara dogru 1 cm yukselir."""
    T, H = SUP_T, SUP_H
    return [(.0005, 0), (T, 0), (T, H - .0105), (T - .0004, H - .0092), (T - .0014, H - .0083), (.003, H - .0006), (.0016, H), (.0005, H)]


def _kartonpiyer(H, s=KP_S):
    """Sade, ic bukey (kavisli) kartonpiyer: altta ve ustte ince duz bant, arada ceyrek daire."""
    a, b = .008, .006                       # bantlarin cikintisi ve yuksekligi
    r = s - a - b; cx, cz = a + r, H - s + b
    arc = [(cx + r * math.cos(math.radians(180 - 90 * i / 16)), cz + r * math.sin(math.radians(180 - 90 * i / 16))) for i in range(17)]
    return [(.0005, H - s), (a, H - s), (a, H - s + b)] + arc[1:] + [(s, H - b), (s, H + .002), (.0005, H + .002)]


# ---------------------------------------------------------------- yol yardimcilari
def _zincir(P, gaps):
    """Kapali kontur (saat yonu tersi) -> kapi bosluklarinda kesilmis acik zincirler. gaps: [(p0, p1, pay)]."""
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
    if len(ch) == 1 and math.dist(ch[0][-1], ch[0][0]) < 1e-6:
        return [], ch[0][:-1]                # hic kapi yok: kapali halka
    return ch, None


def _ic(P, x, y):
    c = False; j = len(P) - 1
    for i in range(len(P)):
        (a, b), (d, e) = P[i], P[j]
        if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a:
            c = not c
        j = i
    return c


def tavan_konturu(polys, cut):
    """Dik acili odalarin birlesimi eksi dikdortgenler (kirisler, tavana kadar cikan kutular) -> saat yonu tersi halkalar.
    Kartonpiyer tavanla duvarin (ya da kiris yuzunun) birlestigi cizgiyi izler. 4 mm'den yakin koordinatlar birlesir."""
    kx, ky = [], []

    def sn(v, L):
        for u in L:
            if abs(u - v) < .004:
                return u
        L.append(v); return v
    polys = [[(sn(x, kx), sn(y, ky)) for x, y in P] for P in polys]
    cut = [(sn(a, kx), sn(b, ky), sn(c, kx), sn(d, ky)) for a, b, c, d in cut]
    xs, ys = sorted(set(kx)), sorted(set(ky))
    dolu = {}
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            x, y = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            dolu[i, j] = any(_ic(P, x, y) for P in polys) and not any(a < x < c and b < y < d for a, b, c, d in cut)
    E = {}
    for (i, j), v in dolu.items():
        if not v:
            continue
        for (di, dj), (p, q) in (((0, -1), ((i, j), (i + 1, j))), ((1, 0), ((i + 1, j), (i + 1, j + 1))), ((0, 1), ((i + 1, j + 1), (i, j + 1))), ((-1, 0), ((i, j + 1), (i, j)))):
            if not dolu.get((i + di, j + dj)):
                E[p] = q
    halkalar = []
    while E:
        s = next(iter(E)); r = [s]; c = E.pop(s)
        while c != s:
            r.append(c); c = E.pop(c)
        P = [(xs[i], ys[j]) for i, j in r]
        Q = [p for k, p in enumerate(P) if (P[k - 1][0] - p[0]) * (P[(k + 1) % len(P)][1] - p[1]) - (P[k - 1][1] - p[1]) * (P[(k + 1) % len(P)][0] - p[0])]
        halkalar.append(Q)
    return halkalar


def _kp(ad, halka, H):
    with group(ad + "_Kartonpiyer_Yeni"):
        for i, P in enumerate(halka):
            sweep(f"{ad}_Kartonpiyer_Yeni_{i}", P, _kartonpiyer(H), "kartonpiyer_beyaz", True, smooth=True)


def _sp(ad, P, gaps):
    ch, kapali = _zincir(P, gaps)
    with group(ad + "_Supurgelik_Yeni"):
        if kapali:
            sweep(f"{ad}_Supurgelik_Yeni_0", kapali, _sup(), "supurgelik_beyaz", True, grain="x", smooth=False)
        for i, c in enumerate(ch):
            sweep(f"{ad}_Supurgelik_Yeni_{i}", c, _sup(), "supurgelik_beyaz", grain="x", smooth=False)


def _bosluk(h, rid):
    out = []
    for d in h["doors"]:
        if rid in d["between"] or (rid == "hol" and "koridor" in d["between"]):
            e = 0 if d["id"].startswith("D_balkon") else hol.KF + hol.AD if d["id"] == "D_giris" else PERVAZ
            out.append((d["p0"], d["p1"], e))
    return out


# ---------------------------------------------------------------- odalar
def supurgelikler(h):
    for rid in ("salon", "oda1", "oda2", "oda3"):
        _sp(rid.capitalize(), odalar.kontur(h, rid), _bosluk(h, rid))
    K = hol.dis_kontur(h)            # hol + koridor birlesik
    _sp("Hol", [tuple(e[0]) for e in K], _bosluk(h, "hol"))


def kartonpiyerler(h):
    oda = lambda i: odalar.oda(h, i)
    # salon: kapi nisinin ustu lento (tavan 2.11): nis disarida kalir
    P = oda("salon")["polygon"]; xs = sorted({p[0] for p in P}); xw, xn = xs[0], xs[1]
    yn = max(p[1] for p in P if p[0] == xw); y0 = min(p[1] for p in P)
    _kp("Salon", tavan_konturu([P], [(xw - .01, y0 - .01, xn, yn)]), oda("salon")["ceiling_h"])
    _kp("Oda1", tavan_konturu([odalar.kontur(h, "oda1")], []), oda("oda1")["ceiling_h"])
    for rid, cik in (("oda2", .06), ("oda3", None)):     # kapi duvari ustundeki kiris + duvar boyu kiris (odalar.ek_yapi)
        P = oda(rid)["polygon"]; b = odalar.kiris(h, rid); xe = max(p[0] for p in P); yb = b["min"][1]
        xf = sorted({p[0] for p in P})[-2] if cik is None else xe - cik; ys = min(p[1] for p in P if p[0] == xe)
        _kp(rid.capitalize(), tavan_konturu([P], [(*b["min"], *b["max"]), (xf, ys - .01, xe + .01, yb + .01)]), oda(rid)["ceiling_h"])
    # hol + koridor: kiris holu ikiye boler; arkasi (alcak tavan) ve koridor koridorun tavaninda
    H0, K0 = oda("hol"), oda("koridor"); kb = [(*b["min"], *b["max"]) for b in h["beams"] if b["room"] in ("hol", "koridor")]
    hb = next(b for b in h["beams"] if b["room"] == "hol")
    with group("Hol_Kartonpiyer_Yeni"):
        for i, P in enumerate(tavan_konturu([H0["polygon"], K0["polygon"]], kb)):
            H = H0["ceiling_h"] if max(p[1] for p in P) <= hb["min"][1] + .01 else K0["ceiling_h"]
            sweep(f"Hol_Kartonpiyer_Yeni_{i}", P, _kartonpiyer(H), "kartonpiyer_beyaz", True, smooth=True)
    # mutfak: kiris yuzu, giris duvari, kolon, evye duvari, balkon duvari (eski alci kutu kalkti)
    E = Eksen(h)
    _kp("Mutfak", [[(E.xE, E.yB), (E.xW, E.yB), (E.xW, E.yC), (E.xC, E.yC), (E.xC, E.yS), (E.xE, E.yS)]], E.H)


def esikler(h):
    """Parke odalarinda parke kapi altindan kesintisiz gecer; mutfak, banyo, wc kapisinda kapali kanadin altinda 1 cm gumus cita."""
    for d in h["doors"]:
        if d["id"] in ("D_giris",) or d["id"].startswith("D_balkon"):
            continue
        ox, oy, rot, w, T, k, dunya = hol.kapi_eksen(h, d)
        r0, r1 = (odalar.oda(h, i) for i in d["between"]); ad = d["id"][2:].capitalize()
        q = lambda y0, y1: [dunya(0, y0), dunya(w, y0), dunya(w, y1), dunya(0, y1)]
        uv = lambda r: (r.get("floor_off", (0, 0)), r.get("floor_grain"))
        with group("Yeni_Esik_Zeminleri"):
            if r1["floor_mat"] == "laminate":
                hol.yer_parcasi(f"Zemin_{r1['id']}_Esik_{ad}_Yeni", q(0, -T), "laminate", *uv(r1))
                continue
            bd = T - .02            # kapali kanadin alti
            hol.yer_parcasi(f"Zemin_{r0['id']}_Esik_{ad}_Yeni", q(0, -(bd - CITA / 2)), "laminate", *uv(r0))
            hol.yer_parcasi(f"Zemin_{r1['id']}_Esik_{ad}_Yeni", q(-(bd + CITA / 2), -T), r1["floor_mat"], *uv(r1))
        c = CITA / 2
        prof = [(-c, 0), (-c, .0012), (-c * .7, .0026), (-c * .3, .0032), (c * .3, .0032), (c * .7, .0026), (c, .0012), (c, 0)]
        with group(f"Kapi_{ad}_Gecis_Citasi_Yeni"):
            sweep(f"Kapi_{ad}_Gecis_Citasi_Yeni", [dunya(.001, -bd), dunya(w - .001, -bd)], prof, "cita_gumus", smooth=True)


def build(h):
    _mats()
    supurgelikler(h)
    kartonpiyerler(h)
    esikler(h)
