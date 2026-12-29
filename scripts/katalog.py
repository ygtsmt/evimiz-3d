"""Denenecek malzemeler -> gezinti/data/katalog.json ("malzeme") + gezinti/data/kat/*.webp
Yeni fayans/parke eklemek: MAL listesine satir ekle ya da gercek urun fotografini textures/kat/'a koyup 'foto' tipini kullan."""
import json, math
from pathlib import Path
import cv2, numpy as np
from PIL import Image
import textures as T
R = Path(__file__).resolve().parent.parent; OUT = R / "gezinti/data/kat"; PX = 800
toL = lambda s: np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4)
toS = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.clip(l, 1e-9, None) ** (1 / 2.4) - .055)
hx = T.hexrgb
rng0 = np.random.default_rng


def nz(H, W, sc, r):
    T.PX = PX; return T.noise(H, W, sc, r)


def karo(ad, tw, th, nx, ny, yuzey, derz, gw=.002, bevel=.0012, var=.012, seed=1, kaydir=0, rough=.1):
    """yuzey(H,W,rng)->rgb; her karo ayri kesit alir. kaydir: sira kaydirma orani (tugla dizilis) ya da her sira icin ayri oran listesi (parke)."""
    r = rng0(seed); W, H = round(tw * nx * PX), round(th * ny * PX); img = np.zeros((H, W, 3), np.float32)
    big = yuzey(max(H, W) + 64, max(H, W) + 64, r); h = np.ones((H, W), np.float32)
    for j in range(ny):
        y0, y1 = round(j * H / ny), round((j + 1) * H / ny); off = round(((kaydir[j] if isinstance(kaydir, (list, tuple)) else j * kaydir) % 1) * tw * PX)
        for i in range(nx):
            x0, x1 = round(i * W / nx), round((i + 1) * W / nx); a, b = y1 - y0, x1 - x0
            sy, sx = r.integers(0, big.shape[0] - a + 1), r.integers(0, big.shape[1] - b + 1); t = big[sy:sy + a, sx:sx + b]
            if r.random() < .5: t = t[::-1, ::-1]
            t = t * (1 + r.normal(0, var)); d = np.minimum(np.minimum(np.arange(b), b - 1 - np.arange(b))[None] + .5, (np.minimum(np.arange(a), a - 1 - np.arange(a))[:, None]) + .5) / PX - gw / 2
            g = np.clip(d * PX + .5, 0, 1)[..., None]; t = t * g + hx(derz) * (1 - g); hh = np.where(d < 0, 0, .35 + .65 * np.sqrt(np.clip(d / bevel, 0, 1)))
            xs = (np.arange(x0, x1) + off) % W; img[y0:y1, xs] = t; h[y0:y1, xs] = hh
    yaz(ad, img, h, tw * nx, th * ny, .0008); return dict(d=f"kat/{ad}_d.webp", n=f"kat/{ad}_n.webp", w=round(tw * nx, 4), h=round(th * ny, 4), r=rough, ns=.7)


def yaz(ad, img, h, w, hh, dist):
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(OUT / f"{ad}_d.webp", quality=88); a = h * dist; p = w / a.shape[1]
    gx = (np.roll(a, -1, 1) - np.roll(a, 1, 1)) / (2 * p); gy = (np.roll(a, -1, 0) - np.roll(a, 1, 0)) / (2 * p); n = np.dstack([-gx, gy, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8)).save(OUT / f"{ad}_n.webp", quality=86)


def mermer(zemin, damar, ince, k=.8, aci=58, sik=1.0):
    """Gercek mermer gibi: az sayida uzun, kollara ayrilan ana damar + ince kilcal damarlar + bulutlu zemin."""
    def f(H, W, r):
        im = np.ones((H, W, 3), np.float32) * hx(zemin); im *= (1 + .010 * nz(H, W, [(.22, 1), (.06, .35)], r))[..., None]
        kat = [np.zeros((H, W), np.float32) for _ in range(3)]; m2 = H * W / PX ** 2

        def yol(x, y, th, uz, kal, L, dal):
            pts = []; a = th; n = int(uz / .012); da = 0
            for i in range(n):
                da = da * .80 + r.normal(0, .045); a = th + (a - th) * .90 + da; x += math.cos(a) * .012; y += math.sin(a) * .012; pts.append((x * PX, y * PX))
                if dal and r.random() < .012: yol(x, y, a + r.choice([-1, 1]) * r.uniform(.35, .8), uz * r.uniform(.15, .4), kal * .5, L, dal - 1)
            P = np.array(pts, np.float32); w = np.clip(kal * (1 + .8 * np.sin(np.linspace(0, r.uniform(6, 14), n) + r.uniform(0, 6))), .4, None)
            for i in range(0, n - 4, 4): cv2.polylines(kat[L], [np.int32(P[i:i + 5] * 8)], False, float(r.uniform(.55, 1)), max(1, round(float(w[i]))), cv2.LINE_AA, 3)
        s_ = math.sqrt(m2)
        for _ in range(round(3.2 * m2 * sik)): yol(r.uniform(-.3, s_), r.uniform(-.3, s_), math.radians(aci + r.normal(0, 9)), r.uniform(.9, 2.2), r.uniform(2.5, 7), 0, 2)
        for _ in range(round(9 * m2 * sik)): yol(r.uniform(-.2, s_), r.uniform(-.2, s_), math.radians(aci + r.normal(0, 24)), r.uniform(.3, 1.1), 1.2, 1, 1)
        g = lambda q, s: cv2.GaussianBlur(q, (0, 0), s)
        duman = g(kat[0], 16) * 2.0; ana = np.clip(g(kat[0], 1.6) * .85 + duman * .55, 0, 1) * np.clip(nz(H, W, [(.10, 1)], r) * .3 + .75, .15, 1); kil = np.clip(g(kat[1], .9), 0, 1) * np.clip(nz(H, W, [(.12, 1)], r) * .4 + .5, 0, 1)
        for q, c, kk in ((ana, damar, k), (kil, ince, k * .55)): im = im * (1 - q[..., None] * kk) + hx(c) * q[..., None] * kk
        return im
    return f


def duz(renk, leke, k=.4, sc=((.05, 1), (.012, .6)), nokta=0):
    def f(H, W, r):
        a = np.clip(nz(H, W, list(sc), r) * .5 + .4, 0, 1)[..., None] * k; im = hx(renk) * (1 - a) + hx(leke) * a
        if nokta: im = im * (1 + nokta * nz(H, W, [(.0016, 1)], r))[..., None]
        return im.astype(np.float32)
    return f


def traverten(a, b):
    def f(H, W, r):
        yy = np.mgrid[0:H, 0:W][0].astype(np.float32) / PX; n = np.sin((yy + .012 * nz(H, W, [(.2, 1), (.04, .3)], r)) * 95) * .5 + .5; k = np.clip(n * .55 + .25 * nz(H, W, [(.10, 1), (.02, .6)], r) + .1, 0, 1)[..., None]
        return (hx(a) * (1 - k) + hx(b) * k).astype(np.float32)
    return f


def ahsap(tex, hedef, kont=1.0):
    def f(H, W, r):
        im = np.asarray(Image.open(R / f"textures/{tex}_diff.jpg").convert("RGB"), np.float32) / 255; l = toL(im); l = np.clip(l / l.mean((0, 1)), 1e-3, None) ** kont * toL(hx(hedef)); s = toS(l).astype(np.float32); s = cv2.resize(s, (round(1.83 * PX),) * 2); q = max(math.ceil(H / s.shape[0]), math.ceil(W / s.shape[1])); return np.tile(s.transpose(1, 0, 2), (q, q, 1))[:H, :W]
    return f


def foto(ad, tex, m, hedef=None, kont=1.0, rough=.35, rot=0, klas="kat/"):
    im = np.asarray(Image.open(R / f"textures/{klas}{tex}_diff.jpg").convert("RGB").resize((1024, 1024)), np.float32) / 255
    if hedef:
        l = toL(im); im = toS(np.clip(l / l.mean((0, 1)), 1e-3, None) ** kont * toL(hx(hedef)))
    Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(OUT / f"{ad}_d.webp", quality=86); Image.open(R / f"textures/{klas}{tex}_nor_gl.jpg").convert("RGB").resize((1024, 1024)).save(OUT / f"{ad}_n.webp", quality=82)
    return dict(d=f"kat/{ad}_d.webp", n=f"kat/{ad}_n.webp", w=m, h=m, r=rough, ns=.4, rot=rot)


def kumas(ad, tex, m, kont=.7, rough=.95, ns=.8):
    """Renksiz, normallestirilmis kumas: rengi 'c' ile carpilir (tek doku, cok renk)."""
    im = np.asarray(Image.open(R / f"textures/kat/{tex}_diff.jpg").convert("L").resize((1024, 1024)), np.float32) / 255; l = toL(im); q = toS(np.clip((l / l.mean()) ** kont * .8, 0, 1)); Image.fromarray((np.dstack([q] * 3) * 255).astype(np.uint8)).save(OUT / f"{ad}_d.webp", quality=84)
    Image.open(R / f"textures/kat/{tex}_nor_gl.jpg").convert("RGB").resize((1024, 1024)).save(OUT / f"{ad}_n.webp", quality=82); return dict(d=f"kat/{ad}_d.webp", n=f"kat/{ad}_n.webp", w=m, h=m, r=rough, ns=ns)


Z, D, K, B, KU, TZ, HA = "zemin", "duvar", "dolap", "boya", "kumas", "tezgah", "hali"
MAL = [
    ("Büyük seramik", "Beyaz mermer 60×120", [Z, D], lambda a: karo(a, .6, 1.2, 4, 2, mermer("#eeedea", "#a7a8aa", "#8b8276"), "#dcdad6", seed=3, rough=.07)),
    ("Büyük seramik", "Altın damarlı mermer 60×120", [Z, D], lambda a: karo(a, .6, 1.2, 4, 2, mermer("#f0ede6", "#b99a6b", "#8f8a82", .7), "#e2ddd3", seed=4, rough=.07)),
    ("Büyük seramik", "Traverten bej 60×120", [Z, D], lambda a: karo(a, .6, 1.2, 4, 2, traverten("#d8c8b0", "#c7b295"), "#c5b59c", seed=5, rough=.38)),
    ("Büyük seramik", "Açık gri beton 60×60", [Z, D], lambda a: karo(a, .6, .6, 4, 4, duz("#bdbcb8", "#a9a8a4", .6, ((.09, 1), (.02, .6)), .015), "#a3a29e", seed=6, rough=.45)),
    ("Büyük seramik", "Antrasit 60×120", [Z, D], lambda a: karo(a, .6, 1.2, 4, 2, duz("#48494b", "#3a3b3e", .6, ((.09, 1), (.02, .6)), .02), "#3b3c3e", seed=7, rough=.42)),
    ("Büyük seramik", "Siyah mermer 60×120", [Z, D], lambda a: karo(a, .6, 1.2, 4, 2, mermer("#222325", "#c9c4ba", "#7d776d", .6), "#2a2b2d", seed=8, rough=.06)),
    ("Büyük seramik", "Meşe görünümlü 20×120", [Z, D], lambda a: karo(a, 1.2, .2, 2, 9, ahsap("oak_veneer_01", "#b8966c", .8), "#8d7657", kaydir=1 / 3, seed=9, rough=.4, var=.05, gw=.0015)),
    ("Küçük fayans", "Beyaz metro 7,5×15", [D], lambda a: karo(a, .15, .075, 8, 16, duz("#f0f0ed", "#e6e6e2", .5), "#cfcec9", kaydir=.5, seed=10, bevel=.006, rough=.06)),
    ("Küçük fayans", "Zümrüt yeşili 6,5×20", [D], lambda a: karo(a, .065, .2, 16, 5, duz("#1f5a4a", "#2f7a62", .7, ((.03, 1), (.01, .5))), "#d3d2cb", seed=11, bevel=.004, rough=.07, var=.09)),
    ("Küçük fayans", "Kiremit 10×10", [D], lambda a: karo(a, .1, .1, 12, 12, duz("#b0634a", "#c17a5d", .7), "#dcd2c6", seed=12, bevel=.003, rough=.12, var=.07)),
    ("Küçük fayans", "Kum bej 10×10", [D], lambda a: karo(a, .1, .1, 12, 12, duz("#d9cbb5", "#cbbaa0", .7), "#e6dfd2", seed=13, bevel=.003, rough=.12, var=.05)),
    ("Taş", "Terrazzo", [Z, D], lambda a: foto(a, "terrazzo_tiles", 1.2, "#cdc7bd", .8, rough=.2)),
    ("Parke", "Doğal meşe", [Z], lambda a: foto(a, "laminate_floor_02", 1.7, "#b9925f", 1.0, .36)),
    ("Parke", "Açık meşe", [Z], lambda a: foto(a, "laminate_floor_02", 1.7, "#cdb28a", .8, .4)),
    ("Parke", "Gri meşe", [Z], lambda a: foto(a, "laminate_floor_02", 1.7, "#a39a8d", .8, .4)),
    ("Parke", "Ceviz", [Z], lambda a: foto(a, "laminate_floor_03", 2.08, "#75502f", 1.0, .33, 90)),
    ("Parke", "Balıksırtı meşe", [Z], lambda a: foto(a, "herringbone_parquet", 1.6, "#b58d5b", .9, .34)),
    ("Parke", "Balıksırtı koyu", [Z], lambda a: foto(a, "herringbone_parquet", 1.6, "#6a482e", .9, .33)),
    ("Kapak", "Ceviz", [K], lambda a: foto(a, "black_walnut_veneer_01", 1.2, "#6b4a33", 1.5, .4, 90, "")),
    ("Kapak", "Açık meşe", [K], lambda a: foto(a, "oak_veneer_01", 1.83, "#c5a578", .8, .42, 0, "")),
]
levha = lambda y, sd, ro: (lambda a: karo(a, 2.4, 1.2, 1, 1, y, "#ffffff", gw=0, bevel=1e-6, var=0, seed=sd, rough=ro))
MAL += [
    ("Tezgah", "Beyaz mermer", [TZ, K], levha(mermer("#eeedea", "#a2a3a6", "#8b8276"), 31, .08)),
    ("Tezgah", "Calacatta altın", [TZ, K], levha(mermer("#f0ede6", "#b39263", "#8f8a82", .75), 32, .08)),
    ("Tezgah", "Siyah mermer", [TZ, K], levha(mermer("#1f2022", "#c9c4ba", "#7d776d", .6), 33, .08)),
    ("Tezgah", "Bej traverten", [TZ, K], levha(traverten("#d8c8b0", "#c7b295"), 34, .3)),
    ("Tezgah", "Gri kuvars", [TZ, K], levha(duz("#b3b1ac", "#a19f9a", .5, ((.05, 1), (.006, .8)), .05), 35, .22)),
    ("Tezgah", "Beyaz kuvars", [TZ, K], levha(duz("#edece8", "#dddbd5", .5, ((.05, 1), (.006, .8)), .03), 36, .16)),
    ("Tezgah", "Masif meşe", [TZ, K], lambda a: foto(a, "oak_veneer_01", 1.83, "#b88f5c", 1.0, .4, 90, "")),
    # yenilemede secilen parke (2026-12-27): genis tahtali bej-gri (vizon) mese laminat, tahta 19 x 129 cm, siralar rastgele kaydirilmis. Doku: Poly Haven oak_veneer_01 (CC0)
    ("Parke", "Vizon meşe 19×129", [Z], lambda a: karo(a, 1.29, .19, 2, 14, ahsap("oak_veneer_01", "#ada193", .65), "#7a7064", kaydir=[0, .62, .27, .81, .44, .09, .70, .36, .93, .55, .18, .77, .40, .05], seed=41, rough=.38, var=.035, gw=.0012, bevel=.0014)),
]
KUMAS = [("Keten", "rough_linen", .27, [("Kırık beyaz", "#e6e0d4"), ("Bej", "#c9b99f"), ("Açık gri", "#b9b8b4"), ("Koyu gri", "#5a5b5e"), ("Adaçayı", "#8b957c"), ("Lacivert", "#2f3d55")]),
         ("Bukle", "curly_teddy_natural", .24, [("Krem", "#ebe4d6"), ("Kum", "#cdbfa8"), ("Gri", "#a5a4a1")]),
         ("Kadife", "velour_velvet", .28, [("Zümrüt", "#1f5b4b"), ("Petrol", "#1f4c5c"), ("Hardal", "#b98a35"), ("Pudra", "#c79f94"), ("Antrasit", "#3a3b3f")]),
         ("Fitilli kadife", "ribbed_corduroy", .27, [("Karamel", "#a87343"), ("Krem", "#ddd2bf")]),
         ("Deri", "leather_white", .30, [("Taba", "#9a5f36"), ("Siyah", "#232324"), ("Krem deri", "#dccfba")])]
HALI = [("Krem", "#e8e0d2"), ("Kum", "#cbbda5"), ("Gri", "#a9a8a5"), ("Antrasit", "#4b4c4f"), ("Kiremit", "#a8644b"), ("Haki", "#7d7f66")]
SABIT = {"govde": {"c": "#eceae5", "r": .5}, "ayak": {"c": "#1d1d1e", "r": .4, "m": .3}, "ahsap": {"c": "#b88f5c", "r": .4}, "kumas2": {"c": "#e6e0d4", "r": .95}, "metal": {"c": "#c9cbcd", "r": .16, "m": 1}, "siyahmetal": {"c": "#1d1d1e", "r": .42, "m": .3}, "celik": {"c": "#b4b6b8", "r": .33, "m": 1}, "siyah": {"c": "#0b0b0c", "r": .07, "cc": 1}, "plastik": {"c": "#e9e9e7", "r": .35},
         "cam": {"c": "#ffffff", "r": .02, "glass": 1}, "ayna": {"c": "#e4e7e8", "r": .015, "m": 1}, "seramik": {"c": "#f3f3f0", "r": .06, "cc": 1}, "beyaz": {"c": "#eceae5", "r": .85}, "ekran": {"c": "#060607", "r": .10, "cc": 1}, "isik": {"c": "#ffe2b8", "r": .5, "e": 1}, "tul": {"c": "#f6f4ef", "r": .9, "tul": 1}}
AYAK = [("Mat siyah", "#1d1d1e", .42, .3), ("Krom", "#c9cbcd", .16, 1), ("Pirinç", "#b18a4d", .28, 1), ("Bakır", "#a8694a", .3, 1)]
RENK = {"Boya": ([D, B], .6, [("Kırık beyaz", "#efece4"), ("Sıcak krem", "#e8dcc6"), ("Açık gri", "#d4d4d1"), ("Bej", "#cdbda6"), ("Adaçayı", "#a9b39b"), ("Pudra", "#dcc3b8"), ("Petrol", "#2f5560"), ("Kiremit", "#b56f50"), ("Koyu gri", "#54565a")]),
        "Mat kapak": ([K], .5, [("Beyaz", "#efeeea"), ("Kaşmir", "#cfc3b2"), ("Vizon", "#9d9083"), ("Adaçayı", "#8f9c86"), ("Antrasit", "#3b3d40"), ("Lacivert", "#263850")]),
        "Parlak kapak": ([K], .06, [("Parlak beyaz", "#f3f3f1"), ("Parlak krem", "#ebe2d0"), ("Parlak antrasit", "#343639")])}


def _bir(i): return MAL[i][3](f"m{i:02d}")


def main():
    import multiprocessing as mp
    with mp.get_context("fork").Pool(4) as h: r = h.map(_bir, range(len(MAL)), chunksize=1)
    out = [{"id": f"m{i:02d}", "ad": ad, "grup": g, "sinif": s, **q} for i, ((g, ad, s, f), q) in enumerate(zip(MAL, r))]
    for ad, tex, m, l in KUMAS:
        t = kumas("k_" + tex, tex, m, rough={"Deri": .42, "Kadife": .7}.get(ad, .95)); out += [{"id": "k" + c[1:] + tex[:3], "ad": f"{a} {ad.lower()}", "grup": ad, "sinif": [KU], **t, "c": c, **({"sh": .8} if "adife" in ad else {})} for a, c in l]
    t = kumas("k_hali", "curly_teddy_natural", .33, 1.0, 1.0, 1.0); out += [{"id": "h" + c[1:], "ad": a, "grup": "Halı", "sinif": [HA], **t, "c": c} for a, c in HALI]
    out += [{"id": "a" + c[1:], "ad": a, "grup": "Metal", "sinif": ["ayak"], "c": c, "r": r, "m": m} for a, c, r, m in AYAK]
    for g, (s, r, l) in RENK.items():
        out += [{"id": "r" + c[1:], "ad": a, "grup": g, "sinif": s, "c": c, "r": r, **({"cc": .8} if r < .1 else {})} for a, c in l]
    p = R / "gezinti/data/katalog.json"; k = json.loads(p.read_text()) if p.exists() else {"urun": []}; k["malzeme"] = out + [m for m in k.get("malzeme", []) if m.get("marka")]; k["sabit"] = SABIT;   # marka secenekleri: scripts/katalog_marka.py
    p.write_text(json.dumps(k, ensure_ascii=False, indent=0)); print(len(out), "malzeme", sum(f.stat().st_size for f in OUT.iterdir()) // 1024, "KB")


if __name__ == "__main__":
    main()
