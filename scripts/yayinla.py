"""Internetteki surumu hazirlar: gezinti/ -> yayin/public (isik resimleri kucultulur, model sikistirilir), link okuyucu -> yayin/py.
.venv/bin/python scripts/yayinla.py   sonra: cd yayin && vercel deploy --prod"""
import gzip, json, os, re, shutil, struct, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parents[1]; K, P, Y = R / "gezinti", R / "yayin/public", R / "yayin/py"
yeni = lambda a, b: not b.exists() or b.stat().st_mtime < a.stat().st_mtime


def isik(f):
    for ad, boy, q in (("isik", None, 95), ("isik_k", 1024, 95)):
        h = P / "data" / ad / f.name; h.parent.mkdir(parents=True, exist_ok=True)
        if not yeni(f, h): continue
        a = Image.open(f).convert("RGB"); a = a if not boy or a.width <= boy else a.resize((boy, round(a.height * boy / a.width)), Image.BOX); a.save(h, "webp", quality=q, method=5)


def model(b):
    """glb -> ayni model, daha kucuk: sayilar gozle gorulmeyecek kadar yuvarlanir, komsu farki alinir, baytlar ayrilir. Cozucusu uygulama.js modelCoz"""
    n = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20 + n]); at = 20 + n; N = struct.unpack_from("<I", b, at)[0]; B = b[at + 8:at + 8 + N]; out, dolu = [], 0
    assert not j.get("images") and len(j["buffers"]) == 1
    for no, a in enumerate(j["accessors"]):
        v = j["bufferViews"][a["bufferView"]]; c = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; assert "sparse" not in a and "byteStride" not in v; t = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]
        x = np.frombuffer(B, t, a["count"] * c, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c); dolu += x.nbytes
        if t == "<f4":
            k = {n_: 1 / 50000 if n_ == "POSITION" else 1 / 1000 if n_ in ("NORMAL", "TANGENT") else 1 / 65536 for m in j["meshes"] for p in m["primitives"] for n_, i in p["attributes"].items() if i == no}.get; ad = next(n_ for m in j["meshes"] for p in m["primitives"] for n_, i in p["attributes"].items() if i == no); a["x"] = k(ad); q = np.rint(x.astype("f8") / a["x"]).astype("i8"); assert abs(q).max() < 2**30
        else: q = x.astype("i8")
        f = np.diff(q, axis=0, prepend=0); z = np.where(f < 0, -2 * f - 1, 2 * f).astype("<u4"); assert len(z) == 0 or z.max() < 2**32 - 1
        out += [z[:, i].copy().view("u1").reshape(-1, 4).T.tobytes() for i in range(c)]
    assert dolu > N * .98, (dolu, N); J = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode(); return struct.pack("<II", len(J), N) + J + b"".join(out)


kal = set()
for f in K.rglob("*"):
    if not f.is_file() or f.name.startswith("."): continue
    g = f.relative_to(K)
    if g.parts[:2] == ("data", "isik") or g in (Path("data/ev.glb"), Path("yerel.js")): continue
    h = P / g; h.parent.mkdir(parents=True, exist_ok=True); kal.add(h)
    if yeni(f, h) or f.stat().st_size != h.stat().st_size: shutil.copy2(f, h)
L = sorted((K / "data/isik").glob("*.webp"))
with ThreadPoolExecutor(6) as ex: list(ex.map(isik, L))
kal |= {P / "data" / a / f.name for f in L for a in ("isik", "isik_k")}
m, h = K / "data/ev.glb", P / "data/ev.bin"; kal.add(h)
if yeni(m, h) or yeni(Path(__file__), h): h.write_bytes(gzip.compress(model(m.read_bytes()), 9))
s = (K / "index.html").read_text().replace('<script src="yerel.js"></script>\n', ""); assert s.count('<html lang="tr">') == 1 and "yerel.js" not in s and "data-ortak" not in s
(P / "index.html").write_text(s.replace('<html lang="tr"', '<html lang="tr" data-web data-ortak=""').replace("<title>", '<meta name="robots" content="noindex,nofollow"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="theme-color" content="#1b1c1f">\n<title>'))
for f in P.rglob("*"):
    if f.is_file() and f not in kal: f.unlink()   # gezinti'de artik olmayan
for a, b in ((R / "scripts/link.py", Y / "scripts/link.py"), (K / "data/turler.json", Y / "gezinti/data/turler.json")): b.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(a, b)
# disari cikmamasi gereken bir sey kalmis mi
kotu = [str(f.relative_to(R)) for f in [*P.rglob("*"), *Y.rglob("*")] if f.is_file() and "lib" not in f.relative_to(R).parts and re.search((rb"/Users/|@gmail|@outlook|@hotmail|Exif\x00\x00|" + re.escape(Path.home().name.encode())), f.read_bytes() if f.name != "ev.bin" else m.read_bytes(), re.I)]
print("toplam %.1f MB, %d dosya" % (sum(f.stat().st_size for f in P.rglob("*") if f.is_file()) / 1e6, sum(f.is_file() for f in P.rglob("*"))), "isik %.1f, telefon %.1f, model %.1f" % tuple(sum(f.stat().st_size for f in P.glob(d)) / 1e6 for d in ("data/isik/*", "data/isik_k/*", "data/ev.bin")))
if kotu: sys.exit("KISISEL BILGI OLABILIR: " + ", ".join(kotu))
