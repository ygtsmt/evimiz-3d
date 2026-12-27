"""PolyHaven'dan (CC0) 1K doku indirir -> textures/kat/<ad>_{diff,nor_gl,rough}.jpg"""
import json, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "textures/kat"; H = {"User-Agent": "Mozilla/5.0"}
g = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60).read()


def tek(a):
    f = json.loads(g(f"https://api.polyhaven.com/files/{a}")); r = []
    for k, s in (("Diffuse", "diff"), ("nor_gl", "nor_gl"), ("Rough", "rough")):
        if k in f: (R / f"{a}_{s}.jpg").write_bytes(g(f[k]["1k"]["jpg"]["url"])); r.append(s)
    return a, r


with ThreadPoolExecutor(6) as e:
    for r in e.map(tek, sys.argv[1:]): print(*r)
