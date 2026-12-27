"""Ic kapilarin yeri ve olculeri -> data/kapilar.json ve gezinti/data/ev.json "kapilar" (gezinti/kapi.js kullanir). Blender istemez: python3 scripts/kapilar.py
Yerel eksen hol.py kapi_eksen ile ayni: x duvar boyunca 0..w, +y koridor/hol tarafi, k mentese yonu. Acilar hol.py DOOR_ANGLE."""
import json, math, re
from pathlib import Path

R = Path(__file__).resolve().parents[1]; h = json.loads((R / "data/house.json").read_text())
PERVAZ = json.loads((R / "data/yenileme.json").read_text()).get("kapi_pervaz") if (R / "data/yenileme.json").exists() else None   # kasa/pervaz eni (m); yoksa kapi.js 7 cm
oda = {r["id"]: r["polygon"] for r in h["rooms"]}
aci = {m[0]: float(m[1]) for m in re.findall(r'"(D_\w+)":\s*([\d.]+)', re.search(r"DOOR_ANGLE\s*=\s*\{(.*?)\}", (R / "scripts/hol.py").read_text(), re.S)[1])}
out = {}
for d in h["doors"]:
    a, b = d["between"]
    if "disari" in (a, b) or any("balkon" in q for q in (a, b)): continue
    p0, p1, P, Q = d["p0"], d["p1"], oda[a], oda[b]; c = [sum(p[i] for p in P) / len(P) for i in (0, 1)]
    n = (0, 1 if c[1] > p0[1] else -1) if abs(p0[1] - p1[1]) < abs(p0[0] - p1[0]) else (1 if c[0] > p0[0] else -1, 0)
    X = (n[1], -n[0]); u = lambda p: p[0] * X[0] + p[1] * X[1]; v = lambda p: p[0] * n[0] + p[1] * n[1]
    o, e = sorted((p0, p1), key=u); w = u(e) - u(o); T = 9
    for q, r in zip(Q, Q[1:] + Q[:1]):
        if abs(v(r) - v(q)) > 1e-3: continue
        s0, s1 = sorted((u(q), u(r))); t = v(o) - v(q)
        if t > .02 and min(s1, u(e)) - max(s0, u(o)) > .3: T = min(T, t)
    s, ax = re.search(r"([+-])([XY])", d["hinge"]).groups(); yon = X["XY".index(ax)] * (1 if s == "+" else -1)
    assert T < .5, d["id"]
    out[d["id"][2:].capitalize()] = {"o": o, "r": round(math.degrees(math.atan2(X[1], X[0])), 3), "w": round(w, 4), "h": d["height"], "T": round(T, 4), "k": -1 if yon > 0 else 1, "a": aci[d["id"]], "oda": [a, b], **({"p": PERVAZ} if PERVAZ else {})}
(R / "data/kapilar.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
f = R / "gezinti/data/ev.json"; ev = json.loads(f.read_text()); ev["kapilar"] = out
f.write_text(json.dumps(ev, ensure_ascii=False, separators=(",", ":")) if "\n" not in f.read_text().strip() else json.dumps(ev, ensure_ascii=False, indent=1))
for k, q in out.items(): print(k, q)
