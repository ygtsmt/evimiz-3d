"""Yenileme (27-28 Aralik 2026): beyaz duz supurgelik, sade ic bukey kartonpiyer, parkenin kapidan kesintisiz gectigi esikler, parke-fayans gecis citasi,
antrasit uc esit parcali pencereler (orta kanat acilir, vasistas yok); banyo ve tuvaletin kucuk pencereleri tek kanat.
Eski parcalar silinmez: sayfa ya yenileri ya eskileri gosterir ("Tadilatsiz hali"). Yeni birimlerin adi '_Yeni' ile biter, eskiler data/yenileme.json 'eski'.
Parkenin kendisi, kapilar ve parke dosenen yuzeyler: data/yenileme.json (sayfa uygular). Olculer fotograftan tahmindir.
"""
import json
import math
from pathlib import Path

import lib as _L
from lib import *

import banyo_wc
import hol
import odalar
import mutfak
from mutfak import Eksen

R = Path(__file__).resolve().parent.parent
Y = json.loads((R / "data/yenileme.json").read_text())
PERVAZ = Y["kapi_pervaz"]     # yeni kapi kasasinin acikliktan disari tasmasi: supurgelik orada biter
SUP_H, SUP_T = .100, .016     # supurgelik yuksekligi, kalinligi
KP_S = .120                   # kartonpiyer: duvardan .12, tavandan .12
CITA = .010                   # parke-fayans citasinin eni
# duvarla kapanan aciklik -> (oda, ic yuz malzemesi, duvar kalinligi, menfez). Ev sahibi 29 Aralik: salon balkon kapisi ve banyonun karsi penceresi orulecek,
# banyonun diger penceresi ve tuvalet penceresi kapanip menfez olacak.
KAPANAN = {"D_balkon_salon": ("salon", "wall_paint", .22, False), "W_banyo_N": ("banyo", "tile_white", .22, False),
           "W_banyo_S": ("banyo", "tile_white", .15, True), "W_wc": ("wc", "tile_white", .11, True)}


def _mats():
    mat("supurgelik_beyaz", "#efeee9", .36)
    mat("kartonpiyer_beyaz", "#f0efeb", .55)
    mat("cita_gumus", "#d3d4d3", .30, metal=.85)
    mat("pvc_antrasit", "#3b3d40", .42)                  # pencere profili (sayfadan rengi degisir)
    mat("pencere_kol_koyu", "#2a2b2d", .30, metal=.7)
    mat("kol_gumus", "#c9cacb", .28, metal=.85)
    mat("conta_siyah", "#121314", .8)
    mat("plafonyer_govde", "#ecebe8", .4)
    mat("plafonyer_opal", "#f6f4ef", .35, emit=4)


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
        if d["id"] in KAPANAN: continue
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


# ---------------------------------------------------------------- pencereler
def _kasa_prof(F, D, on=0.0):
    """Kademeli PVC profil kesiti [(d, y)]: d dis kenardan ice (cama dogru), y oda yuzu 'on'dan derine. Ice dogru iki pahli kademe."""
    return [(0, on - D), (0, on - .002), (.002, on), (F * .48, on), (F * .48 + .0025, on - .0035), (F * .76, on - .0035), (F * .76 + .0025, on - .007), (F, on - .007), (F, on - D)]


def _gonye(ad, x0, z0, x1, z1, prof, m):
    """Dortgen cerceve: kesit yol boyunca surulur, koseler 45 derece gonyeli (birlesim cizgisi gorunur)."""
    hol.supur(ad, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], prof, m, closed=True)


def _cam(ad, a, c, b, e, yon, cam, ck=.016):
    """Cam citasi (gonyeli, pahli) + cam. yon: citanin oda yuzu."""
    _gonye(ad + "_cita", a, c, b, e, [(0, yon - .016), (0, yon), (.006, yon - .001), (.012, yon - .006), (ck, yon - .012), (ck, yon - .016)], "pvc_antrasit")
    box(ad + "_cam", a + ck - .003, yon - .030, c + ck - .003, b - ck + .003, yon - .026, e - ck + .003, cam, 0)


def modern_pencere(ad, w, H, s, n=3, ac=1, cam="glass_clear", F=None, K=None, d=.070, zb=.0045, zk=None, kol_alt=False, Kb=None):
    """Gercekci PVC pencere/kapi (ev sahibinin referans gorseli, 29 Aralik). Yerel: x 0..w aciklik, z 0..H, y=-s kasanin oda yuzu, d derinlik.
    n bolme DISTAN DISA esit (kayit eksenleri w/3, 2w/3); kasa ve kayit ~%4 kalin, gonyeli, kademeli. ac: acilir bolme (yoksa -1, hepsi sabit cam).
    Acilir kanat kasanin onunde (odaya cikik), kendi gonyeli profili; kol bakan kisinin solunda (kol_alt: saginda), acik gri; menteseler karsi kenarda."""
    yf, yb, P = -s, -s - d, "pvc_antrasit"
    F = F or (min(.068, max(.060, .04 * w)) if n > 1 else .062); M = F; K = K or F
    x0, x1, z0, z1 = .0015, w - .0015, zb, H - .0015
    _gonye(ad + "_kasa", x0, z0, x1, z1, _kasa_prof(F, d, yf), P)
    W = x1 - x0; xs = [x0 + W * i / n for i in range(1, n)]
    for i, xc in enumerate(xs):                                  # kayit: ortasi yuksek, iki yana kademe
        pr = [(-M / 2, yf - d + .004), (-M / 2, yf - .007), (-M * .26 - .0025, yf - .007), (-M * .26, yf - .0035), (-M * .1 - .0025, yf - .0035), (-M * .1, yf), (M * .1, yf), (M * .1 + .0025, yf - .0035), (M * .26, yf - .0035), (M * .26 + .0025, yf - .007), (M / 2, yf - .007), (M / 2, yf - d + .004)]
        hol.supur(f"{ad}_kayit{i + 1}", [(xc, z0 + F - .007), (xc, z1 - F + .007)], [(-q, y) for q, y in pr], P)
    sinir = [x0 + F] + [q for xc in xs for q in (xc - M / 2, xc + M / 2)] + [x1 - F]
    kyuz = None
    for i in range(n):
        a, b, c, e = sinir[2 * i], sinir[2 * i + 1], z0 + F, z1 - F
        if i != ac:
            _cam(f"{ad}_sabit{i}", a, c, b, e, yf - .007, cam)
            continue
        # kanat ayri parca: kasanin icinde, aralarinda ~4 mm koyu aralik (conta); yuzu kasayla neredeyse ayni duzlemde (ev sahibi 29 Aralik)
        gp, on = .004, yf - .002
        Kk = K or (F * 1.12 if Kb else F * .95)
        ka, kb_, kc, ke = a + gp, b - gp, c + gp, e - gp
        _gonye(f"{ad}_conta", a, c, b, e, [(0, yf - .030), (0, yf - .013), (gp + .0015, yf - .013), (gp + .0015, yf - .030)], "conta_siyah")
        _gonye(f"{ad}_kanat", ka, kc, kb_, ke, _kasa_prof(Kk, .058, on), P)
        alt = Kk
        if Kb and Kb > Kk:                                       # balkon kapisi: kalin alt kayit
            box(f"{ad}_kanat_alt_kayit", ka + Kk - .007, on - .05, kc + Kk - .007, kb_ - Kk + .007, on - .007, kc + Kb, P, .0015, grain="x"); alt = Kb
        _cam(f"{ad}_kanat", ka + Kk, kc + alt, kb_ - Kk, ke - Kk, on - .007, cam)
        xk = (ka + Kk / 2) if kol_alt else (kb_ - Kk / 2); zk_ = zk or (c + e) / 2
        xm = kb_ + gp / 2 if kol_alt else ka - gp / 2              # mentese ekseni: kol karsisindaki aralikta
        if Kb:                                                   # kapi: yatay basma kol + silindir rozeti, 3 gumus mentese
            yon = 1 if kol_alt else -1
            plate(ad + "_kol_ayna", rrect(xk - .016, zk_ - .032, xk + .016, zk_ + .032, .008), on, on + .008, "kol_gumus", .002, 2)
            cyl(ad + "_kol_boyun", (xk, on + .007, zk_), .0095, .030, "kol_gumus", "y", 24, .0015)
            tube(ad + "_kol", [(xk, on + .035, zk_), (xk + yon * .022, on + .050, zk_), (xk + yon * .135, on + .050, zk_)], .0085, "kol_gumus", bend=.016)
            zr = zk_ - .088
            plate(ad + "_silindir_rozet", rrect(xk - .016, zr - .022, xk + .016, zr + .022, .015), on, on + .007, "kol_gumus", .002, 2)
            box(ad + "_silindir_yuva", xk - .0022, on + .0068, zr - .010, xk + .0022, on + .0078, zr + .006, "conta_siyah", 0)
            for j, z in enumerate((kc + .16, (kc + ke) / 2, ke - .22)):
                cyl(f"{ad}_mentese{j}", (xm, on + .006, z), .0085, .10, "kol_gumus", "z", 24, .0015)
                cyl(f"{ad}_mentese{j}_uc", (xm, on + .006, z + .10), .0055, .008, "kol_gumus", "z", 16, .001)
        else:                                                    # pencere: dikey kol, kucuk koyu menteseler
            plate(ad + "_kol_ayna", rrect(xk - .0135, zk_ - .042, xk + .0135, zk_ + .042, .006), on, on + .009, "kol_gumus", .002, 2)
            cyl(ad + "_kol_mil", (xk, on + .008, zk_ + .014), .0095, .022, "kol_gumus", "y", 24, .0015)
            tube(ad + "_kol", [(xk, on + .026, zk_ + .014), (xk, on + .035, zk_ + .002), (xk, on + .035, zk_ - .120)], .0064, "kol_gumus", bend=.012)
            for j, z in enumerate((kc + .07, ke - .14)):
                box(f"{ad}_mentese{j}", xm - .007, on - .010, z, xm + .007, on + .006, z + .07, "pencere_kol_koyu", .002, 2)
        kyuz = on
    return kyuz


def pencereler(h):
    """Evin cok bolmeli pencereleri -> uc esit bolme, orta kanat acilir. Mutfak penceresi balkon kapisiyla tek kasa ve ocak menfezi tasiyor: degismedi."""
    for oid in ("W_salon_N", "W_salon_E", "W_oda1", "W_oda2", "W_oda3"):
        o = odalar.bul(h, "windows", oid); wall = odalar.yon(h, o["room"], o); p, w = odalar.aciklik(o, wall)
        with on_wall(p, wall, o["sill"]), group(oid.replace("W_", "Pencere_") + "_Yeni"):
            modern_pencere(oid.replace("W_", "Pencere_") + "_Yeni", w, o["head"] - o["sill"], .095)


def balkon_kapilari(h):
    """Balkon kapilari boydan cam: alt tabla ve orta kayit yok; kol ve mentese tarafi eskisi gibi. Mutfakta ayni kasadaki pencere de modern (0,82 m: sabit cam, kolsuz, camda dogalgaz menfezi)."""
    for oid, rid in (("D_balkon_oda1", "oda1"),):
        o = odalar.bul(h, "doors", oid); wall = odalar.yon(h, rid, o); p, w = odalar.aciklik(o, wall); H = o["height"]
        ad = oid.replace("D_balkon_", "Balkon_Kapisi_"); s = .105
        with on_wall(p, wall):
            with group(ad + "_Yeni"):
                modern_pencere(ad + "_Yeni", w, H, s, 1, 0, Kb=.11, zb=.022, zk=1.06, kol_alt=True)
            with group(ad + "_Esik_Yeni"):     # dar parke seridi (eskisindeki gibi) + alcak antrasit esik profili
                box(ad + "_Esik_Yeni_laminat", .0005, -s, -.008, w - .0005, .0005, .0009, "laminate", 0, grain="y")
                box(ad + "_Esik_Yeni_profil", .0005, -s - .070, .0005, w - .0005, -s + .010, .022, "pvc_antrasit", .002, 2)
    E = Eksen(h)
    yb = [E.D["p0"][1], E.D["p1"][1], E.W["p0"][1], E.W["p1"][1]]; y0, y1 = min(yb), max(yb)
    ym = (max(E.W["p0"][1], E.W["p1"][1]) + min(E.D["p0"][1], E.D["p1"][1])) / 2
    w, hh, sl = y1 - y0, min(E.D["height"], E.W["head"]), E.W["sill"]; c = ym - y0
    yo, mk, mu = .040, .020, .024; X1, Zt = w - mk, hh - mu
    with group("Mutfak_Balkon_Dogramasi_Yeni"), on_wall((E.xE, y0), "E"):     # yerel x: 0 = evye tarafi .. w = kombi tarafi (mutfak.balkon_dogramasi ile ayni)
        for n, (a, b, u, v) in dict(sol=(X1 + .0005, w - .0008, .0012, hh - .0008), ust=(.0008, X1, Zt + .0005, hh - .0008)).items():
            box("Mutfak_Dograma_Yeni_siva_" + n, a, -.112, u, b, -yo + .010, v, "siva_beyaz", .002)
        with at(.004, 0, 0, sl - .0025):
            modern_pencere("Mutfak_Pencere_Yeni", c - .004, Zt - sl + .0025, yo, 1, -1)     # sabit cam, kol yok (ev sahibi 29 Aralik)
            mutfak.menfez((c - .004) / 2, Zt - sl - .23, -yo - .032)          # camdaki dogalgaz menfezi: eskisi gibi ustte
        with at(c, 0, 0, 0):
            modern_pencere("Mutfak_Balkon_Kapisi_Yeni", X1 - c, Zt, yo, 1, 0, Kb=.11, zb=.022, zk=1.06)
            box("Mutfak_Balkon_Kapisi_Yeni_esik", .0005, -.112, .0005, X1 - c - .0005, -yo + .010, .022, "pvc_antrasit", .002, 2)


def mutfak_petegi(h):
    """Eski petek: govde yan kapagi duvar boyunca y0 + .505 + .0022'de biter; balkon kapisi boslugu (duvar kosesi) pencerenin bittigi yerde.
    Yeni bosluk eskisinin %25'i (ev sahibi 29 Aralik): petek, vanalar ve borular birlikte kayar."""
    E = Eksen(h); y0 = min(E.W["p0"][1], E.W["p1"][1]) + .140; ucu = y0 + .505 + .0022; kose = max(E.W["p0"][1], E.W["p1"][1])
    eski = kose - ucu; kay = eski * .75
    print(f"MUTFAK PETEK bosluk eski {eski * 100:.1f} cm -> yeni {(eski - kay) * 100:.1f} cm (kayma {kay * 100:.1f} cm)")
    mutfak.petek(E, "Mutfak_Petek_Yeni", "Mutfak_Petek_Govde_Yeni", kay)


LAMBA_W = {"salon": 90, "oda1": 60, "oda2": 60, "oda3": 60, "mutfak": 60, "hol": 50, "koridor": 40, "banyo": 35, "wc": 25}


def lambalar(h):
    """Avize ve sarkitlar yerine her odada sade beyaz yuvarlak plafonyer (eski lambanin yerinde). Isik nesnesi Yeni_<oda>_isik:
    gunduz pisirmesinde sonuk, 'lamba' pisirmesinde yalniz kendi odasinda yanar; sayfada lambaya tiklayinca acilir."""
    import bpy
    from mathutils import Vector, Matrix
    for rid, W in LAMBA_W.items():
        R = odalar.oda(h, rid); P = R["polygon"]; H = R["ceiling_h"]
        obs = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o.users_collection and o.users_collection[0].name in (f"Isik_{rid}", "Salon_Avize")]
        if rid != "salon": obs = [o for o in obs if o.users_collection[0].name != "Salon_Avize"]
        if obs:
            Q = [o.matrix_world @ Vector(b) for o in obs for b in o.bound_box]; x, y = (min(q.x for q in Q) + max(q.x for q in Q)) / 2, (min(q.y for q in Q) + max(q.y for q in Q)) / 2
        else:
            x, y = (min(p[0] for p in P) + max(p[0] for p in P)) / 2, (min(p[1] for p in P) + max(p[1] for p in P)) / 2
        r = .19 if rid == "salon" else .16 if rid in ("oda1", "oda2", "oda3", "mutfak") else .13
        ad = f"Isik_{rid}_Yeni"
        with group(ad), at(x, y):
            lathe(ad + "_taban", [(0, H - .0008), (r + .006, H - .0008), (r + .006, H - .010), (r + .002, H - .014), (0, H - .014)], "plafonyer_govde", seg=72)
            o = lathe(ad + "_opal", [(r - .002, H - .012), (r - .004, H - .028), (r * .93, H - .048), (r * .78, H - .064), (r * .5, H - .074), (0, H - .077)], "plafonyer_opal", seg=72)
            o.visible_shadow = False
            li = bpy.data.lights.new(f"Yeni_{rid}_isik", "POINT"); li.energy = W; li.color = (1, .94, .86); li.shadow_soft_size = r * .6
            lo = bpy.data.objects.new(f"Yeni_{rid}_isik", li); lo.matrix_world = _L._stack[-1] @ Matrix.Translation((0, 0, H - .055)); _L._coll[-1].objects.link(lo)


def prizler(h):
    """Eski priz ve anahtarlarin yeri -> data/prizler.json. Yenileri sayfa kodla cizer (gezinti/priz.js): seri, renk, cerceve bicimi panelden degisir."""
    import bpy, re
    from mathutils import Vector
    G = {}
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE") and o.users_collection:
            c = o.users_collection[0].name
            if re.search(r"(Priz|Anahtar|Elektrik_Kapagi)", c) and not c.endswith("_Yeni"): G.setdefault(c, []).append(o)
    oda = {r["id"]: r["polygon"] for r in h["rooms"] if not r.get("outdoor")}
    out = []
    for c, obs in sorted(G.items()):
        Q = [o.matrix_world @ Vector(b) for o in obs for b in o.bound_box]
        lo = [min(q[i] for q in Q) for i in range(3)]; hi = [max(q[i] for q in Q) for i in range(3)]; m = [(lo[i] + hi[i]) / 2 for i in range(3)]
        ax = 0 if hi[0] - lo[0] < hi[1] - lo[1] else 1
        for sg in (1, -1):                                           # duvar yuzu cihazin arka yuzu: onunden 5 cm oda olmali
            t = list(m[:2]); t[ax] = (lo[ax] if sg > 0 else hi[ax]) + sg * .05
            rid = next((k for k, P in oda.items() if _ic(P, *t)), None)
            if rid: break
        p = list(m); p[ax] = lo[ax] if sg > 0 else hi[ax]; n = [0, 0]; n[ax] = sg
        tip = "tv" if "TV" in c else "data" if re.search("TEL|Telefon", c) else "kor" if c == "Salon_Anahtar_Guney" else "priz" if "Priz" in c else "anahtar"
        out.append({"ad": c, "tip": tip, "oda": rid, "p": [round(v, 4) for v in p], "n": n})
    (R / "data/prizler.json").write_text(json.dumps(out, ensure_ascii=False, indent=0))
    print("PRIZ", len(out), [q["ad"] for q in out])


def _yuz(name, P, uv, m):
    """Tek dortgen yuz (dunya koordinati), UV verilir."""
    import bpy
    me = bpy.data.meshes.new(name); me.from_pydata(P, [], [(0, 1, 2, 3)]); l = me.uv_layers.new(name="UVMap")
    for lp in me.loops: l.data[lp.index].uv = uv[lp.vertex_index]
    me.materials.append(M(m)); o = bpy.data.objects.new(name, me); _L._coll[-1].objects.link(o); return o


def kapamalar(h):
    """Orulen acikliklar: ic yuz duvarla ayni malzeme ve ayni UV (fayans derzleri hizali), dis yuz cephe. Birim adi Duvar_<oda>_..._Yeni:
    sayfada duvar sayilir (boya/fayans secimi ona da gider), isigi odanin duvar haritasinda. Menfezli olanlarda ustte beyaz kare izgara."""
    import math as _m
    A = {d["id"]: d for d in h["doors"] + h["windows"]}
    for oid, (rid, mal, T, menfez) in KAPANAN.items():
        o = A[oid]; R = odalar.oda(h, rid); (x0, y0), (x1, y1) = o["p0"], o["p1"]; z0, z1 = o.get("sill", 0.0), o.get("head", o.get("height"))
        P = R["polygon"]; cx, cy = sum(q[0] for q in P) / len(P), sum(q[1] for q in P) / len(P)
        boy = abs(y0 - y1) < abs(x0 - x1)                       # duvar x boyunca mi
        n = (0, 1 if cy > y0 else -1) if boy else (1 if cx > x0 else -1, 0)       # odaya bakan normal
        wd = ("S" if n[1] > 0 else "N") if boy else ("W" if n[0] > 0 else "E")
        du = R.get("tile_off", {}).get(wd, 0); zb = next((b["z0"] for b in R.get("bands", []) if b["mat"] == mal), 0) if mal != "wall_paint" else 0
        a, b = sorted(((x0, y0), (x1, y1)))
        u = lambda q: (q[0] if boy else q[1]) - du
        ic = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]
        e1 = [ic[1][i] - ic[0][i] for i in range(3)]; e2 = [ic[3][i] - ic[0][i] for i in range(3)]
        nn = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2])
        if nn[0] * n[0] + nn[1] * n[1] < 0: ic = [ic[1], ic[0], ic[3], ic[2]]
        ad = f"Duvar_{rid}_Kapama_{oid[2:]}_Yeni"
        with group(ad):
            _yuz(ad, ic, [(u(q), q[2] - zb) for q in ic], mal)
            dis = [(q[0] - n[0] * T, q[1] - n[1] * T, q[2]) for q in ic][::-1]
            _yuz(ad + "_dis", dis, [(u(q), q[2]) for q in dis], "exterior")
        if not menfez: continue
        wall = {"N": "N", "S": "S", "E": "E", "W": "W"}[wd]; w = _m.dist(a, b); H = z1 - z0
        p = {"N": b, "S": a, "E": a, "W": b}[wall]                                  # on_wall: yerel x=0 bakan kisinin sag ucu
        nm = ("Banyo" if rid == "banyo" else "WC") + "_Havalandirma_Menfezi_Yeni"
        with on_wall(p, wall, z0), group(nm):
            k, zc = .20, H - .145; xm = w / 2                                      # 20x20 cm, eski boslugun ust kismi
            plate(nm + "_cerceve", rrect(xm - k / 2, zc - k / 2, xm + k / 2, zc + k / 2, .008), .0005, .011, "pvc_white", .002, 2, holes=[rrect(xm - k / 2 + .016, zc - k / 2 + .016, xm + k / 2 - .016, zc + k / 2 - .016, .003)])
            box(nm + "_ic", xm - k / 2 + .016, -.002, zc - k / 2 + .016, xm + k / 2 - .016, .0008, zc + k / 2 - .016, "black_plastic", 0)
            for i in range(9):
                z = zc - k / 2 + .024 + i * (k - .048) / 8
                with tilt("X", -35, (xm, .006, z)):
                    box(f"{nm}_lamel{i}", xm - k / 2 + .016, .001, z - .0035, xm + k / 2 - .016, .009, z + .0035, "pvc_white", .0008, 1)


def build(h):
    _mats()
    supurgelikler(h)
    kartonpiyerler(h)
    esikler(h)
    pencereler(h)
    balkon_kapilari(h)
    kapamalar(h)
    mutfak_petegi(h)
    lambalar(h)
    prizler(h)
