"""Gercek marka secenekleri (data/katalog_kaynak.json) -> gezinti/data/katalog.json "malzeme" (marka alanli girdiler) + gezinti/data/kat/marka/*.webp
Markalarin gorseli kullanilmaz: tahta, karo ve damar dokulari serbest lisansli (CC0) kaynaklardan renksiz uretilir, gercek ebada dizilir,
tonu tarifteki 'c' ile verilir (sayfa dokuyu bu renkle carpar). Calistirmak: .venv/bin/python scripts/katalog_marka.py (katalog.py'den sonra da olur)."""
import json, re
from pathlib import Path
import numpy as np
from PIL import Image
import katalog as K

R = Path(__file__).resolve().parent.parent; OUT = R / "gezinti/data/kat/marka"; OUT.mkdir(parents=True, exist_ok=True)
src = json.loads((R / "data/katalog_kaynak.json").read_text())["kategoriler"]
toL = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
toS = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.clip(l, 1e-9, None) ** (1 / 2.4) - .055)
hexL = lambda h: toL(np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255)
sx = lambda a: "#" + "".join(f"{round(float(v) * 255):02x}" for v in np.clip(a, 0, 1))
virg = lambda v: f"{v:g}".replace(".", ",")
TR = str.maketrans("çğıöşüÇĞİÖŞÜ ", "cgiosuCGIOSU_")
slug = lambda s: re.sub(r"[^a-z0-9_]+", "", s.translate(TR).lower())[:40]
ortL = {}


def doku(ad, yap):
    """Renksiz doku bir kez uretilir; ortalama (dogrusal) rengi tonlamak icin saklanir."""
    ad = slug(ad.replace(".", "p"))
    if ad not in ortL:
        q = yap(f"marka/{ad}")
        a = np.asarray(Image.open(R / "gezinti/data" / q["d"]).convert("RGB"), np.float32) / 255
        ortL[ad] = (q, toL(a).reshape(-1, 3).mean(0))
    return ortL[ad]


def ton(ad, yap, hx):
    q, m = doku(ad, yap)
    return {k: q[k] for k in ("d", "n", "w", "h")} | {"c": sx(toS(np.clip(hexL(hx) / m, 0, 1))), "ns": q.get("ns", .6)}


SIRALAR = [0, .62, .27, .81, .44, .09, .70, .36, .93, .55, .18, .77, .40, .05, .66, .31, .88, .50, .14, .73]


def tahta(boy, en):          # renksiz mese laminat: tahta boy x en (m), siralar rastgele kayik
    ny = max(4, round(2.4 / en)); K.PX = 700
    return lambda a: K.karo(a, boy, en, 2, ny, K.ahsap("oak_veneer_01", "#e4e4e4", .7), "#a9a9a9", kaydir=SIRALAR[:ny], seed=7, rough=.38, var=.04, gw=.0012, bevel=.0014)


def karo(desen, en, boy):   # renksiz karo: gercek ebat, derz
    K.PX = 400; yatay = desen in ("metro", "ahsap") and en < boy     # metro ve tahta gorunumlu karo yatay dizilir
    tw, th = (boy, en) if yatay else (en, boy); nx, ny = max(1, round(2.4 / tw)), max(1, round(2.4 / th))
    if desen == "metro": nx, ny = max(4, round(1.8 / tw)), max(6, round(1.2 / th))
    yuz = {"mermer": K.mermer("#f6f6f5", "#9c9c9c", "#bebebe"), "beton": K.duz("#f0f0f0", "#d4d4d4", .6, ((.09, 1), (.02, .6)), .02),
           "tas": K.duz("#eeeeee", "#cdcdcd", .75, ((.05, 1), (.012, .6)), .045), "duz": K.duz("#f6f6f6", "#eeeeee", .3), "metro": K.duz("#f8f8f8", "#efefef", .3),
           "ahsap": K.ahsap("oak_veneer_01", "#e4e4e4", .7)}[desen]
    kay = .5 if desen == "metro" else SIRALAR[:ny] if desen == "ahsap" else 0
    return lambda a: K.karo(a, tw, th, nx, ny, yuz, "#cfcfcf", gw=.002, bevel=.004 if desen == "metro" else .0012, var=.015, seed=11, kaydir=kay, rough=.3)


def balik():
    return lambda a: K.foto(a, "herringbone_parquet", 1.6, "#e4e4e4", .8, .36)


def kaplama():               # kapi ve dograma ahsap folyosu: renksiz mese kaplama, damar dik
    return lambda a: K.foto(a, "oak_veneer_01", 1.83, "#e4e4e4", .8, .42, 90, "")


ROUGH = {"parlak": .08, "kristal": .1, "saten": .2, "mat": .45}
out = []


def ekle(kat, s, grup, sinif, tarif, alt):
    out.append({"id": f"{kat[:2]}_{slug(s['marka'])}_{slug(s['kod'] or s['ad'])}", "ad": s["ad"], "grup": grup, "sinif": sinif, "marka": s["marka"],
                "kod": s.get("kod"), "alt": alt, "yaklasik": bool(s.get("yaklasik", True)), **tarif})


KOD = lambda s, on="": (on + s["kod"]) if s.get("kod") else "kod belirtilmemiş"
for s in src["parke"]["secenekler"]:
    t = ton("balik", balik(), s["hex"]) if s["desen"] == "balik_sirti" else ton(f"tahta_{s['boy_mm']}x{s['en_mm']}", tahta(s["boy_mm"] / 1000, s["en_mm"] / 1000), s["hex"])
    alt = " · ".join(x for x in (s["seri"], KOD(s), f"{virg(s['en_mm'] / 10)}×{virg(s['boy_mm'] / 10)} cm", f"{virg(s['kalinlik_mm'])} mm", (s["sinif"] or "").replace(" ", ""), "balıksırtı, doku ölçüsü yaklaşık" if s["desen"] == "balik_sirti" else "") if x)
    ekle("parke", s, f"{s['marka']} laminat parke", ["zemin"], t | {"r": .38}, alt)
temiz = lambda a: re.sub(r"\s+", " ", re.sub(r"\b\d+(\.\d+)?x\d+(\.\d+)?\b|,|\bFon\b|\bR\d+A?\b|Porselen Karo|Duvar Karosu|Yer Karosu|Sırlı Granit", " ", a)).strip()
for s in src["fayans"]["secenekler"]:
    t = ton(f"karo_{s['desen']}_{s['en_cm']}x{s['boy_cm']}", karo(s["desen"], s["en_cm"] / 100, s["boy_cm"] / 100), s["hex"])
    sin = [k for k in ("zemin", "duvar") if k in s["kullanim"]] or ["zemin", "duvar"]
    alt = " · ".join(x for x in (s["seri"] if s["seri"] and s["seri"] not in temiz(s["ad"]) else "", f"{virg(s['en_cm'])}×{virg(s['boy_cm'])} cm", s["yuzey"] or "", KOD(s)) if x)
    ekle("fayans", s, s["marka"] if "Seramik" in s["marka"] else f"{s['marka']} seramik", sin, t | {"r": ROUGH.get(s["yuzey"], .3), "ad_": temiz(s["ad"])}, alt)
for s in src["boya"]["secenekler"]:
    if s["ad"].isupper(): s = s | {"ad": " ".join(w[:1] + w[1:].replace("I", "ı").replace("İ", "i").lower() for w in s["ad"].split())}   # BUYUK HARFLE yazilmis resmi ad okunur hale
    ekle("boya", s, s["marka"], ["duvar", "boya"], {"c": s["hex"], "r": .6}, " · ".join(x for x in (s["seri"] or "", KOD(s)) if x))
for s in src["kapi"]["secenekler"]:
    t = ton("kaplama", kaplama(), s["hex"]) | {"rot": 90} if s["desen"] == "ahsap" else {"c": s["hex"]}
    ekle("kapi", s, "RAL renkleri" if s["marka"] == "RAL" else f"{s['marka']} kapı renkleri", ["kapi"], t | {"r": .42}, s["kod"] if s["marka"] == "RAL" else " · ".join(x for x in (s["seri"], KOD(s)) if x))
for s in src["dograma"]["secenekler"]:   # dograma profilleri boyuna surulmus: UV'nin v'si profilin boyu, damar dondurulmez
    t = ton("kaplama", kaplama(), s["hex"]) | {"rot": 0} if s["desen"] == "ahsap" else {"c": s["hex"]}
    if s.get("kabartma"): t |= {"ns": 1.6}                 # ahsap dokulu kabartmali folyo: lif kabartmasi belirgin
    alt = " · ".join(x for x in (s["seri"] if s.get("grup") else "", KOD(s)) if x)
    ekle("dograma", s, s.get("grup") or f"{s['marka']} PVC renkleri", ["dograma"], t | {"r": .5 if s.get("kabartma") else .42}, alt)
for m in out:                 # karolarda gorunen ad: urun adindan olcu ve tekrarlar ayiklanir
    if "ad_" in m: m["ad"] = m.pop("ad_") or m["ad"]
ids = [m["id"] for m in out]; assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
# priz ve anahtar serileri: sayfa (gezinti/priz.js) kodla cizer; cerceve bicimi kare | yuvarlak | ince
priz = [{"id": "genel", "marka": "Genel", "seri": "Sade", "cerceve": "kare", "renkler": [{"id": "beyaz", "ad": "Beyaz", "kod": None, "c": "#f2f2ef", "yaklasik": True}]}]
for q in src.get("priz", {}).get("seriler", []):
    priz.append({"id": slug(q["marka"] + "_" + q["seri"]), "marka": q["marka"], "seri": q["seri"], "cerceve": q["cerceve"], "tahmin": bool(q.get("bicim_tahmini")),
                 "renkler": [{"id": slug(r["ad"]), "ad": r["ad"], "kod": r.get("kod"), "c": r["hex"], "yaklasik": bool(r.get("yaklasik", True))} for r in q["renkler"]]})
    rid = [r["id"] for r in priz[-1]["renkler"]]; assert len(rid) == len(set(rid)), (q["seri"], rid)
p = R / "gezinti/data/katalog.json"; k = json.loads(p.read_text())
k["malzeme"] = [m for m in k["malzeme"] if not m.get("marka")] + out; k["priz"] = priz
p.write_text(json.dumps(k, ensure_ascii=False, indent=0))
print(len(out), "marka secenegi", len(ortL), "doku", sum(f.stat().st_size for f in OUT.iterdir()) // 1024, "KB")
