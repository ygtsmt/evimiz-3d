"""Modeli fotograflarla yan yana koyar.
Kullanim: .venv/bin/python scripts/karsilastir.py --zones mutfak --photos 72,77,83 --out /tmp/x [--scale .5] [--samples 32] [--flash 0] [--exposure 0] [--blend dosya.blend]
--zones: hangi modullerle kurulsun (bos = yalniz iskelet, 'hepsi'). Cikti: <out>/karsi.jpg  (her ciftte solda fotograf, sagda model)
Ayni anda tek render calisir (kilit), o yuzden paralel cagirmak guvenli.
"""
import argparse, fcntl, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
BL = "/Applications/Blender.app/Contents/MacOS/Blender"
a = argparse.ArgumentParser(); [a.add_argument("--" + k, default=v) for k, v in dict(zones="hepsi", photos="", out="/tmp/cmp", scale=".5", samples="32", flash="0", exposure="0", blend="").items()]
a = a.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)


def run(args):
    r = subprocess.run([BL, "-b", *args], capture_output=True, text=True)
    t = r.stdout + r.stderr
    bad = [l for l in t.splitlines() if any(k in l for k in ("Error", "Traceback", "  File ", "HATA", "Warning: Prop"))]
    if "Traceback" in t or r.returncode:
        i = t.find("Traceback"); print(t[i:i + 3000] if i >= 0 else t[-3000:]); sys.exit(1)
    if bad:
        print("\n".join(bad[:15]))


blend = a.blend or str(out / "sahne.blend")
if not a.blend:
    run(["--factory-startup", "-P", str(ROOT / "scripts/build.py"), "--", "--out", blend] + ([] if a.zones == "hepsi" else ["--only", a.zones or ","]))
if a.photos:
    with open("/tmp/ev3d_render.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        run([blend, "-P", str(ROOT / "scripts/_cmp.py"), "--", a.photos, str(out), a.scale, a.samples, a.flash, a.exposure])
    f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22); cells = []
    for n in a.photos.split(","):
        r = Image.open(out / f"r{int(n):03d}.png").convert("RGB"); p = Image.open(ROOT / f"data/analiz/foto/{int(n):03d}.jpg").convert("RGB").resize(r.size)
        c = Image.new("RGB", (r.width * 2 + 4, r.height + 4), "red") if r.width < r.height else Image.new("RGB", (r.width + 4, r.height * 2 + 4), "red")
        c.paste(p, (0, 0)); c.paste(r, (r.width + 4, 0) if r.width < r.height else (0, r.height + 4)); ImageDraw.Draw(c).text((6, 4), n, fill="yellow", font=f, stroke_width=2, stroke_fill="black"); cells.append(c)
    rows, cur, w = [], [], 0
    for c in cells:
        if cur and w + c.width > 2350: rows.append(cur); cur, w = [], 0
        cur.append(c); w += c.width + 10
    rows.append(cur)
    W = max(sum(c.width + 10 for c in r) for r in rows); H = sum(max(c.height for c in r) + 10 for r in rows); sh = Image.new("RGB", (W, H), "white"); y = 0
    for r in rows:
        x = 0
        for c in r: sh.paste(c, (x, y)); x += c.width + 10
        y += max(c.height for c in r) + 10
    sh.save(out / "karsi.jpg", quality=90); print("KARSILASTIRMA", out / "karsi.jpg", sh.size)
