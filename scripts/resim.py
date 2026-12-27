"""Gercekci resimler. Blender -b ev.blend -P scripts/resim.py -- --cikti renders [--oda salon,mutfak] [--mod gunduz,gece] [--w 1920 --h 1200 --samples 160]
Acilar data/resim_acilari.json: {"ad": {"oda":..,"p":[x,y,z],"b":[x,y,z],"f":genis aci derece}}"""
import json, sys, time
from pathlib import Path
import bpy
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "scripts"))
import render
A = sys.argv[sys.argv.index("--") + 1:]; o = lambda k, d: A[A.index("--" + k) + 1] if "--" + k in A else d
H = json.loads((R / "data/house.json").read_text()); C = json.loads((R / "data/resim_acilari.json").read_text()); sec = o("oda", ""); cik = Path(o("cikti", str(R / "renders"))); cik.mkdir(exist_ok=True, parents=True); w, h, n = int(o("w", 1920)), int(o("h", 1200)), int(o("samples", 160))
P = json.loads((R / "data/bakis.json").read_text()).get("resim_poz", {})
sc = bpy.context.scene; lam = [q for q in sc.objects if q.type == "LIGHT"]
for m in o("mod", "gunduz").split(","):
    d = m == "gunduz"; render.setup(w, h, n); render.isik_modu(d, H)
    for ad, c in C.items():
        if sec and c["oda"] not in sec.split(",") and ad not in sec.split(","): continue
        t = time.time(); sc.view_settings.use_white_balance = d; sc.view_settings.white_balance_temperature = 5900; render.camera(c["p"], look=c["b"], fov_long=c.get("f", 84)); sc.view_settings.exposure = P.get(m, .6 if d else .3) + c.get("e", {}).get(m, 0); render.shoot(cik / f"{ad}_{m}.png"); print("RESIM", ad, m, round(time.time() - t, 1), "sn", flush=True)
