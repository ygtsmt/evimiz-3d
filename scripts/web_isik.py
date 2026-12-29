"""data/isik_ham/*.npy -> gurultu temizle -> gezinti/data/isik/*.webp + ev.json (oda, yurunur alan, isik katsayilari).
[--odalar hol,koridor]: yalniz bu odalarin resimleri yeniden yazilir, digerleri ev.json'daki gibi kalir (hizli deneme; son hal icin secimsiz calistir)."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, numpy as np
from PIL import Image
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.ops import unary_union
import threading
from oidn import temizle
kilit = threading.Lock()
R = Path(__file__).resolve().parent.parent; OUT = R / "gezinti/data"; h = json.loads((R / "data/house.json").read_text())
AD = {"hol": "Giriş", "koridor": "Koridor", "salon": "Salon", "mutfak": "Mutfak", "banyo": "Banyo", "wc": "Tuvalet", "oda1": "Balkonlu oda", "oda2": "Orta oda", "oda3": "Giriş odası"}

YL = json.loads((R / "data/yenileme.json").read_text()) if (R / "data/yenileme.json").exists() else {}
LOS = set(YL.get("los", []))   # penceresiz yerler: gun isigi yalniz kapidan gelir
DOLGU = .012   # bu yerlere eklenen hafif ortam isigi (goz karanliga alisinca gorulen kadar); lamba acikken fark edilmez
SEC = set(filter(None, (sys.argv[sys.argv.index("--odalar") + 1] if "--odalar" in sys.argv else "").split(",")))


def doldur(a, m):
    """bos texelleri cevreden yumusak doldur (it-cek piramidi)"""
    P = [(a * m[..., None], m.astype(np.float32))]
    while min(P[-1][1].shape) > 2:
        c, w = P[-1]; hw = (c.shape[1] // 2, c.shape[0] // 2); P.append((cv2.resize(c, hw, interpolation=cv2.INTER_AREA), cv2.resize(w, hw, interpolation=cv2.INTER_AREA)))
    d = P[-1][0] / np.maximum(P[-1][1], 1e-6)[..., None]
    for c, w in P[-2::-1]:
        d = c + cv2.resize(d, (c.shape[1], c.shape[0]), interpolation=cv2.INTER_LINEAR) * (1 - np.clip(w, 0, 1)[..., None])
    return d


def ort(x, m, s):
    return cv2.GaussianBlur(x * (m[..., None] if x.ndim == 3 else m), (0, 0), s) / (np.maximum(cv2.GaussianBlur(m.astype(np.float32), (0, 0), s), 1e-3)[..., None] if x.ndim == 3 else np.maximum(cv2.GaussianBlur(m.astype(np.float32), (0, 0), s), 1e-3))


def kapla(k):
    """yuzeyin gercekten kapladigi texeller: ayni UV'li butun pisirmelerin birlesimi. Los odada isik dusmemis texel bos yer degil, karanlik yuzeydir;
    tek pisirmeye bakilirsa bos sanilip parlak kumla dolduruluyordu (duvarlar yanik gibi benekli)."""
    b = k.removesuffix("_b"); m = None
    for f in [R / f"data/isik_ham/{q}_{b}{e}.npy" for q in ("gunduz", "lamba") for e in ("", "_b")]:
        if f.exists():
            x = np.load(f).max(2) > 0; m = x if m is None else m | x
    return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)).astype(bool)


def los_isik(k):
    """penceresiz yerin gunduz isigi: tek tuk parlayan texelleri kis, temizle, lamba isiginin yumusak biciminde (koseler koyu) ortam isigi ekle -> isik, kaplanan"""
    a = np.load(R / f"data/isik_ham/gunduz_{k}.npy").astype(np.float32) * B0; m = kapla(k)
    a = np.minimum(a, 25 * ort(a.mean(2), m, 8)[..., None] + 1e-4)
    with kilit:
        t = np.clip(temizle(doldur(a, m)), 0, None)
    f = next((f for f in (R / f"data/isik_ham/lamba_{k}.npy", R / f"data/isik_ham/lamba_{k.removesuffix('_b')}.npy") if f.exists()), None); g = 1.
    if f is not None:
        L = ort(np.load(f).astype(np.float32).mean(2), m, 3); g = .55 + .45 * np.clip(L / max(float(np.median(L[m])), 1e-6), 0, 1.6)[..., None]
    return (t + DOLGU * g).astype(np.float32), m


def beyaz(mod, oda):
    """beyaz ayari: duvar isiginin renk kaymasini buyuk olcude al (goz ve telefon da boyle yapar); yoksa gri koltuk kahverengi gorunur.
    oda None: butun odalarin gunduz isigi birlikte -> tek ayar (oda oda ayri ayar kapi gecislerinde parkeyi farkli tonda gosteriyordu)"""
    fs = [R / f"data/isik_ham/{mod}_{oda}_y.npy"] if oda else sorted((R / "data/isik_ham").glob(f"{mod}_*_y.npy"))
    fs = [f for f in fs if f.exists()]
    if not fs: return np.ones(3, np.float32)
    a = np.concatenate([np.load(f).astype(np.float32).reshape(-1, 3) for f in fs]); a = a[a.max(1) > 1e-3]; L = a.mean(1); a = a[(L > np.percentile(L, 25)) & (L < np.percentile(L, 85))]; c = a.mean(0)
    return ((c.mean() / c) ** .8).astype(np.float32)


def poz(mod, oda, lamba=False):
    """odaya gore pozlama (goz alismasi): yapi yuzeylerine dusen isigin ortancasindan; eskisinden biraz yumusak (us .75, en cok 10).
    lamba: o odanin lambasi da acikken (gun + lamba)."""
    f = R / f"data/isik_ham/{mod}_{oda}_y.npy"
    if not f.exists(): return 1.
    a = LI[oda + "_y"][0] * LI[oda + "_y"][1][..., None] if mod == "gunduz" and oda in LOS else np.load(f).astype(np.float32)
    fl = R / f"data/isik_ham/lamba_{oda}_y.npy"
    if lamba and fl.exists(): a = a + np.load(fl).astype(np.float32)
    a = a.mean(2); a = a[a > 1e-4]
    return float(np.clip((.54 / np.median(a)) ** .75, .7, 10)) if a.size else 1.


def tek(f):
    mod, k = f.stem.split("_", 1); los = mod == "gunduz" and k.split("_")[0] in LOS
    if los: a, m = LI.get(k) or los_isik(k); m = m.copy()
    else: a = np.load(f).astype(np.float32) * BA[(mod, k.split("_")[0])]; m = a.max(2) > 1e-6
    if k.endswith(("_y", "_y_b")):   # esyanin arkasinda kalan kapkara yer: esya kaldirilinca leke gorunmesin diye cevresiyle doldur.
        # esik yalniz kapkara yeri tutmali: ortancanin .25'i iken los ama saglam duvar (salon kapisinin yani) yama yama parliyordu
        g = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); L = a.mean(2); yer = g(L * m, 5) / np.maximum(g(m.astype(np.float32), 5), 1e-3); bol = g(L * m, 45) / np.maximum(g(m.astype(np.float32), 45), 1e-3)
        m &= ~((yer < .10 * bol) & (yer < .12 * np.median(L[m])) & m); m = cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) | (m & (cv2.boxFilter(m.astype(np.float32), -1, (5, 5)) < .45))
    if not m.any(): m[:] = True
    d = doldur(a, m); wm = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.5); bl = cv2.GaussianBlur(a * m[..., None], (0, 0), 2.5) / np.maximum(wm, 1e-4)[..., None]
    # dolguya da ayni kumlanmayi serp: OIDN dar yuzeydeki gurultuyu doku sanip birakmasin
    r = (a / np.maximum(bl, 1e-5))[m & (wm > .9) & (bl.mean(2) > 1e-3)]
    if len(r) > 500 and not los:
        r = np.clip(r, 0, 5); r /= r.mean(0); d[~m] *= r[np.random.default_rng(1).integers(0, len(r), int((~m).sum()))]
    if los: t = d   # los_isik temizledi
    else:
        with kilit:
            t = np.clip(temizle(d), 0, None)
    s = min(float(np.percentile(t[m], 99.7)), 6 / PZ[(mod, k.split("_")[0])])   # ekranda zaten beyaza patlayan parlaklik 8 biti yemesin
    lin = np.clip(t / s, 0, 1); e = np.where(lin <= .0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - .055)
    n = f"{mod}_{k}.webp"; e = e * 255 + np.random.default_rng(2).random(e.shape[:2])[..., None]   # yarim basamak serpme: duvarda bant izi olmasin
    Image.fromarray(np.clip(e, 0, 255).astype(np.uint8)).save(OUT / "isik" / n, lossless=True, quality=40, method=2)   # kayipli webp dar adalarda renk lekesi birakiyor
    return mod, k, {"f": n, "k": round(s, 5)}


sec = lambda f: not SEC or f.stem.split("_")[1] in SEC or f.stem.split("_", 1)[1] not in ONC.get(f.stem.split("_")[0], {})   # listede olmayan yeni dosya her durumda yazilir
isik = {}; ONC = json.loads((OUT / "ev.json").read_text())["isik"] if SEC else {}
fs = sorted((R / "data/isik_ham").glob("*.npy"))
if not fs: raise SystemExit("data/isik_ham bos: isik resimleri silinmesin diye durdum. Once isigi pisir (scripts/gezinti_yap.sh) ya da ev.json dosyasini elle duzenle.")
B0 = beyaz("gunduz", None)   # tek beyaz ayari: lamba isigi da ayni ayarla (sicak kalir)
LI = {o + "_y": los_isik(o + "_y") for o in sorted(LOS) if (R / f"data/isik_ham/gunduz_{o}_y.npy").exists()}
PZ = {q: (poz("gunduz", q[1], True) if q[0] == "lamba" else poz(*q)) for q in {(f.stem.split("_")[0], f.stem.split("_")[1]) for f in fs}}
BA = {q: B0 for q in {(f.stem.split("_")[0], f.stem.split("_")[1]) for f in fs}}; print("beyaz ayari", [round(float(x), 3) for x in B0])
with ThreadPoolExecutor(4) as ex:
    for f in fs:
        q = f.stem.split("_", 1)
        if not sec(f): isik.setdefault(q[0], {})[q[1]] = ONC[q[0]][q[1]]
    for mod, k, v in ex.map(tek, [f for f in fs if sec(f)]):
        isik.setdefault(mod, {})[k] = v
odalar = {r["id"]: r for r in h["rooms"] if not r.get("outdoor")}
P = {k: Polygon(r["polygon"]) for k, r in odalar.items()}
kapi = []
for d in h["doors"]:
    if any("balkon" in b or b == "disari" for b in d["between"]):
        continue
    (x0, y0), (x1, y1) = d["p0"], d["p1"]
    kapi.append(box(x0 - .62, min(y0, y1) + .22, x0 + .62, max(y0, y1) - .22) if abs(x0 - x1) < .01 else box(min(x0, x1) + .22, y0 - .62, max(x0, x1) - .22, y0 + .62))
ek = json.loads((R / "data/engel.json").read_text()) if (R / "data/engel.json").exists() else []
y = unary_union([*[p.buffer(-.24, join_style="mitre") for p in P.values()], unary_union([P["hol"], P["koridor"]]).buffer(-.24, join_style="mitre")])
y = unary_union([y, *kapi])
ps = [p for p in (y.geoms if isinstance(y, MultiPolygon) else [y]) if p.area > .25]
out = {"odalar": {k: {"ad": AD.get(k, k), "p": r["polygon"], "h": r.get("ceiling_h", 2.6), "m": [round(P[k].representative_point().x if not P[k].contains(P[k].centroid) else P[k].centroid.x, 3), round(P[k].centroid.y, 3)]} for k, r in odalar.items()},
       "yuru": [[[list(map(lambda v: round(v, 3), c)) for c in p.exterior.coords]] + [[[round(v, 3) for v in c] for c in i.coords] for i in p.interiors] for p in ps], "merkez": [.65, 3.8], "engel": ek, "pencere": [{"o": w["room"], "c": [round((w["p0"][i] + w["p1"][i]) / 2, 3) for i in (0, 1)], "w": round(abs(w["p0"][0] - w["p1"][0]) + abs(w["p0"][1] - w["p1"][1]), 3), "s": w.get("sill", 0)} for w in h["windows"] if w.get("room") in odalar],
       "kapi": [{"c": [round((d["p0"][i] + d["p1"][i]) / 2, 3) for i in (0, 1)], "w": round(abs(d["p0"][0] - d["p1"][0]) + abs(d["p0"][1] - d["p1"][1]), 3)} for d in h["doors"]], "sokul": json.loads((R / "data/sokul.json").read_text()) if (R / "data/sokul.json").exists() else {}, "baslangic": "hol", "isik": isik, "poz": {"gunduz": 1.0, "gece": 1.0}}
for f in sorted((R / "data/isik_ham").glob("lamba_*_y.npy")):   # lamba acikken o odanin duvarlarina dusen ortalama isik: kodla cizilen kapilar bununla aydinlanir
    o_ = f.stem.split("_")[1]; a = np.load(f).astype(np.float32).reshape(-1, 3) * B0; a = a[a.max(1) > 1e-4]
    if o_ in out["odalar"] and a.size: out["odalar"][o_]["lambaOrt"] = [round(float(x), 4) for x in np.median(a, 0)]
for (mod, o_), v in PZ.items():
    if o_ in out["odalar"]: out["odalar"][o_].setdefault("pz", {})[mod] = round(v, 2)   # lamba: o odanin lambasi acikken
bk = json.loads((R / "data/bakis.json").read_text()) if (R / "data/bakis.json").exists() else {}
for k, v in bk.get("oda", {}).items():
    out["odalar"][k]["g"] = v
out["poz"].update(bk.get("poz", {}))
# eklenen esyanin dagilan isik katsayisi (scripts/esya_isigi_olc.mjs ile olculdu)
for k, v in json.loads((OUT.parents[1] / "data/esya_isigi.json").read_text()).items():
    if k in out["odalar"]: out["odalar"][k]["ek"] = v
if (R / "data/magnet.json").exists(): out["magnet"] = json.loads((R / "data/magnet.json").read_text())   # eve ozel suslemeler (uygulama.js magnetKur)
if (R / "data/kapilar.json").exists(): out["kapilar"] = json.loads((R / "data/kapilar.json").read_text())   # ic kapi olculeri (scripts/kapilar.py, kapi.js)
if (R / "data/prizler.json").exists(): out["prizler"] = json.loads((R / "data/prizler.json").read_text())   # priz ve anahtarlarin yeri (gezinti/priz.js cizer)
if (R / "data/yenileme.json").exists():   # yenilenmis hal (acilista gorunen): yeni/eski birimler, parke, kapilar (uygulama.js 'yenileme')
    Y = json.loads((R / "data/yenileme.json").read_text()); Yb = json.loads((R / "data/yenileme_birim.json").read_text()) if (R / "data/yenileme_birim.json").exists() else {}
    out["yenileme"] = {"yeni": Yb.get("yeni", []), "eski": Yb.get("eski", Y["eski"]), "yuzey": {k: Y["parke"]["tarif"] for k in Y["parke"]["yuzey"]}, "kapi": Y["kapi"], "lamba_acik": Y.get("lamba_acik", []), "lamba_grup": Y.get("lamba_grup", [])}
(OUT / "ev.json").write_text(json.dumps(out, ensure_ascii=False)); print("isik", {k: len(v) for k, v in isik.items()}, "yurunur parca", len(ps), [round(p.area, 1) for p in ps], sum(f.stat().st_size for f in (OUT / "isik").iterdir()) // 1024, "KB")
