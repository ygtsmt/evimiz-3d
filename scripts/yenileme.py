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
def modern_pencere(ad, w, H, s, n=3, ac=1, cam="glass_clear", F=.058, M=.072, K=.066, d=.070, zb=.0045, zk=None, kol_alt=False, Kb=None):
    """Ince, koseli profilli pencere. Yerel: x 0..w aciklik, z 0..H denizlikten, y=-s kasanin oda yuzu, d kasa derinligi.
    n esit dikey bolme; ac: acilir bolmenin sirasi (digerleri sabit). Acilir kanat kasadan biraz geride, kol kanadin kenarinda, dikey.
    Balkon kapisi icin: zb kasa alti (esik ustu), zk kol yuksekligi, kol_alt kol x=0 tarafinda (mentese karsida), Kb kanadin alt kaydi."""
    yf, yb, P = -s, -s - d, "pvc_antrasit"
    x0, x1, z0, z1 = .0015, w - .0015, zb, H - .0015
    frame(ad + "_kasa", x0, z0, x1, z1, F, yb, yf, P, .0015)
    xa, xb = x0 + F, x1 - F; bw = (xb - xa - (n - 1) * M) / n
    for i in range(1, n):
        u = xa + i * bw + (i - 1) * M
        box(f"{ad}_dikme{i}", u, yb + .004, z0 + F - .001, u + M, yf, z1 - F + .001, P, .0015)

    def camli(nm, a, c, b, e, yon, ck=.016):          # cam citasi + cam; yon: citanin oda yuzu
        frame(nm + "_cita", a, c, b, e, ck, yon - .014, yon - .002, P, .0012)
        box(nm + "_cam", a + ck - .003, yon - .030, c + ck - .003, b - ck + .003, yon - .026, e - ck + .003, cam, 0)
    kyuz = None
    for i in range(n):
        a = xa + i * (bw + M); b = a + bw; c, e = z0 + F, z1 - F
        if i != ac:
            camli(f"{ad}_sabit{i}", a, c, b, e, yf)
            continue
        g, yk = .003, yf - .006                          # kanat ile kasa arasi, kanadin oda yuzu
        frame(f"{ad}_kanat", a + g, c + g, b - g, e - g, K, yk - .058, yk, P, .0015, w_bottom=Kb)
        camli(f"{ad}_kanat", a + g + K, c + g + (Kb or K), b - g - K, e - g - K, yk)
        # kol: kanadin kenarinda (sabit bolmeye bakan dikmesinde), asagi bakan ince koyu kol
        xk, zk = (a + g + K / 2) if kol_alt else (b - g - K / 2), zk or min(.55, (c + e) / 2)
        plate(ad + "_kol_ayna", rrect(xk - .0135, zk - .040, xk + .0135, zk + .040, .006), yk, yk + .008, "pencere_kol_koyu", .002, 2)
        cyl(ad + "_kol_mil", (xk, yk + .007, zk + .012), .0095, .022, "pencere_kol_koyu", "y", 24, .0015)
        tube(ad + "_kol", [(xk, yk + .024, zk + .012), (xk, yk + .033, zk), (xk, yk + .033, zk - .115)], .0062, "pencere_kol_koyu", bend=.012)
        xm = b - g - .006 if kol_alt else a + g - .002
        for j, z in enumerate((c + .09, (c + e) / 2, e - .09) if e - c > 1.4 else (c + .09, e - .09)):        # mentese tarafinda ince menteseler
            box(f"{ad}_mentese{j}", xm, yk - .002, z - .035, xm + .008, yk + .004, z + .035, P, .001)
        kyuz = yk
    return kyuz


def pencereler(h):
    """Evin cok bolmeli pencereleri -> uc esit bolme, orta kanat acilir. Mutfak penceresi balkon kapisiyla tek kasa ve ocak menfezi tasiyor: degismedi."""
    for oid in ("W_salon_N", "W_salon_E", "W_oda1", "W_oda2", "W_oda3"):
        o = odalar.bul(h, "windows", oid); wall = odalar.yon(h, o["room"], o); p, w = odalar.aciklik(o, wall)
        with on_wall(p, wall, o["sill"]), group(oid.replace("W_", "Pencere_") + "_Yeni"):
            modern_pencere(oid.replace("W_", "Pencere_") + "_Yeni", w, o["head"] - o["sill"], .095)


def balkon_kapilari(h):
    """Balkon kapilari boydan cam: alt tabla ve orta kayit yok; kol ve mentese tarafi eskisi gibi. Mutfakta ayni kasadaki pencere de modern (0,82 m: tek acilir kanat, camda dogalgaz menfezi)."""
    for oid, rid in (("D_balkon_oda1", "oda1"),):
        o = odalar.bul(h, "doors", oid); wall = odalar.yon(h, rid, o); p, w = odalar.aciklik(o, wall); H = o["height"]
        ad = oid.replace("D_balkon_", "Balkon_Kapisi_"); s = .105
        with on_wall(p, wall):
            with group(ad + "_Yeni"):
                modern_pencere(ad + "_Yeni", w, H, s, 1, 0, F=.062, K=.078, Kb=.105, zb=.022, zk=1.06, kol_alt=True)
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
            yk = modern_pencere("Mutfak_Pencere_Yeni", c - .004, Zt - sl + .0025, yo, 1, 0, kol_alt=True)
            gx = (c - .004) / 2                                                 # camdaki menfez: eskisi gibi ustte
            mutfak.menfez(gx, Zt - sl - .23, yk - .030 + .004)
        with at(c, 0, 0, 0):
            modern_pencere("Mutfak_Balkon_Kapisi_Yeni", X1 - c, Zt, yo, 1, 0, F=.062, K=.078, Kb=.105, zb=.022, zk=1.06)
            box("Mutfak_Balkon_Kapisi_Yeni_esik", .0005, -.112, .0005, X1 - c - .0005, -yo + .010, .022, "pvc_antrasit", .002, 2)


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
