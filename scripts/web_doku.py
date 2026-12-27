"""Gezinti icin malzeme listesi + dokular: palette.json -> gezinti/data/malzeme.json, gezinti/data/tex/*
Blender'daki ahsap boyama islemi (doku/ortalama)^kontrast*hedef burada resme islenir, boylece tarayici ayni rengi gosterir."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

R = Path(__file__).resolve().parent.parent
OUT = R / "gezinti/data/tex"; OUT.mkdir(parents=True, exist_ok=True)
toL = lambda s: np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4)
toS = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.clip(l, 0, None) ** (1 / 2.4) - .055)
hexl = lambda h: toL(np.array([int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]) / 255)
pal = {**json.loads((R / "data/palette.json").read_text()), **(json.loads((R / "data/malzeme_ham.json").read_text()) if (R / "data/malzeme_ham.json").exists() else {})}; tiles = json.loads((R / "data/tiles.json").read_text())
MX = 1024


def fit(im, mx=MX):
    s = mx / max(im.size)
    return im if s >= 1 else im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)


def h2n(p, dist, w):
    """yukseklik haritasi -> normal haritasi"""
    a = np.asarray(fit(Image.open(p).convert("I;16") if Image.open(p).mode.startswith("I") else Image.open(p).convert("L")), np.float32)
    a = a / (65535 if a.max() > 255 else 255) * dist
    px = w / a.shape[1]
    gx = (np.roll(a, -1, 1) - np.roll(a, 1, 1)) / (2 * px); gy = (np.roll(a, -1, 0) - np.roll(a, 1, 0)) / (2 * px)
    n = np.dstack([-gx, gy, np.ones_like(a)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    return Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8))


out, done = {}, {}
for k, p in pal.items():
    kind = p.get("kind", "flat")
    if kind == "flat":
        out[k] = {"c": p["color"], "r": p.get("rough", .4), "m": p.get("metal", 0), "cc": p.get("coat", 0), "e": p.get("emit", 0)}
    elif kind == "glass":
        out[k] = {"glass": 1, "c": p.get("tint", "#ffffff"), "r": p.get("rough", 0)}
    elif kind == "resim":
        f = Path(p["src"]).stem; fit(Image.open(R / p["src"]).convert("RGB")).save(OUT / f"{f}_d.webp", quality=88)
        out[k] = {"d": f"{f}_d.webp", "w": p["w"], "h": p["h"], "r": p.get("rough", .4), "cc": p.get("coat", 0), **({"ayna": 1} if p.get("ayna") else {})}
    elif kind == "tile":
        t = p.get("tex") or k; s = tiles[t]
        if t not in done:
            fit(Image.open(R / f"textures/{t}_diff.png")).save(OUT / f"{t}_d.webp", quality=88)
            fit(Image.open(R / f"textures/{t}_rough.png"), 512).save(OUT / f"{t}_r.webp", quality=80)
            h2n(R / f"textures/{t}_height.png", .0009, s["w"]).save(OUT / f"{t}_n.webp", quality=88); done[t] = 1
        out[k] = {"d": f"{t}_d.webp", "n": f"{t}_n.webp", "rm": f"{t}_r.webp", "w": s["w"], "h": s["h"], "r": 1, "ns": .8, **({"off": [-v for v in p["off"]]} if any(p.get("off", (0, 0))) else {}), **({"c": p["tint"]} if p.get("tint") else {})}
    else:
        t = p["tex"]; im = fit(Image.open(R / f"textures/{t}_diff.jpg").convert("RGB"))
        l = toL(np.asarray(im, np.float32) / 255); a = np.clip(l / l.mean((0, 1)), 1e-4, None) ** p.get("contrast", 1) * hexl(p["target"])
        Image.fromarray((np.clip(toS(a), 0, 1) * 255).astype(np.uint8)).save(OUT / f"{k}_d.webp", quality=88)
        if (t, "n") not in done:
            fit(Image.open(R / f"textures/{t}_nor_gl.jpg").convert("RGB"), 1024).save(OUT / f"{t}_n.webp", quality=85); done[(t, "n")] = 1
        lo, hi = p["rough"] if isinstance(p.get("rough"), (list, tuple)) else [p.get("rough", .35)] * 2
        out[k] = {"d": f"{k}_d.webp", "n": f"{t}_n.webp", "w": p.get("size", 1), "h": p.get("size", 1), "rot": p.get("rot", 0), "r": round((lo + hi) / 2, 3), "cc": p.get("coat", 0), "ns": p.get("nor", .35)}
(R / "gezinti/data/malzeme.json").write_text(json.dumps(out, indent=0))
print(len(out), "malzeme", sum(f.stat().st_size for f in OUT.iterdir()) // 1024, "KB")
