"""PolyHaven'dan (CC0) 1K glTF mobilya indirir -> data/urun_ham/<ad>/"""
import json, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "data/urun_ham"; H = {"User-Agent": "Mozilla/5.0"}
g = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60).read()


def tek(a):
    f = json.loads(g(f"https://api.polyhaven.com/files/{a}"))["gltf"]["1k"]["gltf"]; d = R / a; d.mkdir(parents=True, exist_ok=True); (d / f"{a}.gltf").write_bytes(g(f["url"])); n = 0
    for p, v in f["include"].items():
        q = d / p
        if ".." in p or p.startswith("/"): continue
        q.parent.mkdir(parents=True, exist_ok=True); b = g(v["url"]); q.write_bytes(b); n += len(b)
    return a, n // 1024


with ThreadPoolExecutor(6) as e:
    for r in e.map(tek, sys.argv[1:]): print(*r, "KB")
