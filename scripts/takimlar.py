"""Bu evin olculerine oturan hazir takimlar (mutfak, banyo). Dunya koordinatinda cizilir; duvarlar house.json'dan okunur."""
import json
import urunler as U
from lib import ROOT, at, box, cyl, prism, rrect, tube
P = U.P


def oda(id):
    h = json.loads((ROOT / "data/house.json").read_text()); r = next(q for q in h["rooms"] if q["id"] == id); p = r["polygon"]; xs, ys = [a[0] for a in p], [a[1] for a in p]; return h, r, p, min(xs), max(xs), min(ys), max(ys)


def mutfak(stil="duz", kulp=False, hood="gomme"):
    h, r, p, xW, xE, yS, yN = oda("mutfak"); e = 1e-3; xC = min(a for a, b in p if abs(b - yS) < e); yC = min(b for a, b in p if abs(a - xW) < e); xP = max(a for a, b in p if abs(b - yS) < e)
    kp = next(d for d in h["doors"] if d["id"] == "D_mutfak"); yK = min(kp["p0"][1], kp["p1"][1]) - .06; DA, HA, TZ, BZ = U.DA, U.HA, U.TZ, U.BZ; D = DA + .015; cy = yS + .015 + DA / 2; cx = xW + .015 + DA / 2; UZ, UH = 1.45, .75
    G = lambda w, x: at(x + w / 2, cy, 180); W = lambda w, y: at(cx, y + w / 2, 90)
    xb = xP - .02 - .70; box("buz_yan", xb - .030, yS, 0, xb - .012, yS + .62, 2.2, "ustkapak", .001)   # buzdolabi yan paneli
    with at(xb + .35, yS + .01 + .33, 180): U.buzdolabi(.69, 1.86, .66)
    with at(xb + .345, yS + .31, 180, 1.90): U.ustdolap(.71, .30, .60, stil)
    x0 = xW + D + .045; x1 = xb - .030; ek = (x1 - x0 - 1.8) / 1.0; ev = min(.9, max(.6, round(ek * 20) / 20)); x = x0; dol = x1 - x0 - 1.8 - ev; box("dolgu", xW + D - .02, yS + D - .02, BZ, x0, yS + D - .001, HA, "kapak", .0005); box("dolgu_y", xW + D - .02, yS + D - .02, BZ, xW + D - .001, yS + D + .045, HA, "kapak", .0005)
    ocx = x + .3; yer = []
    for w, tip in ((.6, "ocak"), (.6, "cekmece"), (ev, "evye"), (.6, "bulasik")):
        with G(w, x): U.altdolap(w, tip, stil, kulp, False)
        yer.append((x, w, tip)); x += w
    if dol > .003: box("dolgu2", x, yS + .02, 0, x1, yS + D, HA, "kapak", .0005)
    evx = yer[2][0] + ev / 2
    with at(evx, cy, 180): U.evye_cukur(min(ev / 2 - .06, .30))
    y0 = yS + D + .045; wb = yK - y0
    with W(wb, y0): U.altdolap(wb, "kapak" if wb > .61 else "cekmece", stil, kulp, False)
    box("yan", xW, yK, 0, xW + D + .004, yK + .018, HA, "kapak", .001)
    q = min(ev / 2 - .06, .30); prism("tezgah", [(xC, yS), (x1, yS), (x1, yS + D + .03), (xW + D + .03, yS + D + .03), (xW + D + .03, yK + .02), (xW, yK + .02), (xW, yC), (xC, yC)], HA, HA + TZ, "tezgah", .002, 2, None, [[(evx - a, cy - b) for a, b in rrect(-q, -.20, q, .20, .03, 5)]])
    t = .012; box("ara1", xC, yS, HA + TZ, x1, yS + t, UZ + .01, "ara", 0, grain=None); box("ara2", xC, yS + t, HA + TZ, xC + t, yC + t, UZ + .01, "ara", 0, grain=None); box("ara3", xW + t, yC, HA + TZ, xC, yC + t, UZ + .01, "ara", 0, grain=None); box("ara4", xW, yC, HA + TZ, xW + t, yK + .02, UZ + .01, "ara", 0, grain=None)
    # ust dolaplar
    UX = lambda w, x: at(x + w / 2, yS + .172, 180, UZ); xu = max(xC, xW + .36)
    if x0 - xu > .2:
        with UX(x0 - xu, xu): U.ustdolap(x0 - xu, UH, .34, stil, kulp)
    else: box("dolgu3", xu, yS, UZ, x0, yS + .33, UZ + UH, "ustkapak", .0005)
    for a, w, tip in yer:
        if tip == "ocak" and hood == "duvar":
            with at(a + w / 2, yS + .25, 180, 1.55): U.davlumbaz(w - .02)
        elif tip == "ocak":
            with at(a + w / 2, yS + .172, 180, UZ + .06): U.ustdolap(w, UH - .06, .34, stil, False)
            box("hood", a + .01, yS + .004, UZ + .018, a + w - .01, yS + .335, UZ + .058, "celik", .002)
        else:
            with UX(w, a): U.ustdolap(w, UH, .34, stil, kulp)
    if dol > .003: box("dolgu4", x, yS, UZ, x1, yS + .34, UZ + UH, "ustkapak", .0005)
    wu = yK - yC
    with at(xW + .172, yC + wu / 2, 90, UZ): U.ustdolap(wu, UH, .34, stil, kulp)
    for px, py, pr in ((ocx - .45, yS + t, 0), (evx + .55, yS + t, 0)): box("priz", px - .04, py, 1.10, px + .04, py + .008, 1.18, "plastik", .002)


def banyo():
    h, r, p, xW, xE, yS, yN = oda("banyo"); e = 1e-3; xK = max(a for a, b in p if abs(b - yN) < e); xw = min(a for a, b in p if abs(b - yN) < e)
    with at(xK - .60, yN - .40, 0): U.dus(1.2, .8)
    yk = yN - .80 - .42
    with at(xE - .27, yk, -90): U.klozet()
    yl = yN - .10 - .40 - .05
    with at(xW + .23, yl, 90): U.lavabo(.8, .46)
    with at(xW, yl, 90, 1.02): U.ayna(.75, .50 if False else .85)
    with at(xW + 1.27, yS, 180, .55): U.havlupan(.5, 1.1)


MUT = lambda k, u, t, a, y: {"kapak": P("Alt kapak", "dolap", k), "ustkapak": P("Üst kapak", "dolap", u), "tezgah": P("Tezgah", "tezgah", t), "ara": P("Tezgah arası", "duvar", a), "ayak": P("Kulp", "ayak", y)}
GM = ["^Mutfak_(Ust|Alt|Bati|Davlumbaz|Tezgah|Evye|Cekmeceli|Ocak|Dogalgaz|Duvar_Civisi)"]; GB = ["^Banyo_(Klozet|Lavabo|Ayna|Kose_Raflari|Petek|Kor_Boru|Duvar_Askisi|Dus|Sabunluk|Yer_Suzgeci|Fayans_Delikleri)"]
NOT = "Ölçüler fotoğraflardan çıkarıldı. Sipariş vermeden önce dolapçı yerinde ölçsün."
LISTE = [
    ("takim_mutfak1", "Mutfak: kaşmir, kulpsuz", "Hazır takım", lambda: mutfak(), MUT("rcfc3b2", "refeeea", "m20", "m20", "a1d1d1e"), {"golge": 0, "gizle": GM, "not": NOT}),
    ("takim_mutfak2", "Mutfak: ahşap ve beyaz", "Hazır takım", lambda: mutfak("duz", True), MUT("m19", "refeeea", "m24", "m07", "a1d1d1e"), {"golge": 0, "gizle": GM, "not": NOT}),
    ("takim_mutfak3", "Mutfak: çerçeveli, adaçayı", "Hazır takım", lambda: mutfak("cerceve", True, "duvar"), MUT("r8f9c86", "r8f9c86", "m26", "m10", "ab18a4d"), {"golge": 0, "gizle": GM, "not": NOT}),
    ("takim_banyo1", "Banyo: siyah metal ve ahşap", "Hazır takım", banyo, {"kapak": P("Dolap", "dolap", "m19"), "ayak": P("Metal rengi", "ayak", "a1d1d1e")}, {"golge": 0, "gizle": GB, "not": NOT}),
]
