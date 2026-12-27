"""Blender tarafi: fotografin cekildigi noktadan ayni kadraji render eder."""
import json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import bpy
from mathutils import Matrix, Vector
import render

a = sys.argv[sys.argv.index("--") + 1:]
photos, outdir, scale, samples, flash = a[0].split(","), Path(a[1]), float(a[2]), int(a[3]), float(a[4])
poz = json.loads((ROOT / "data/pozlar.json").read_text())
render.setup(samples=samples, exposure=float(a[5]))
sc = bpy.context.scene
cd = bpy.data.cameras.new("cmp"); cam = bpy.data.objects.new("cmp", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.sensor_fit = "HORIZONTAL"; cd.clip_start = .02
if flash:
    li = bpy.data.lights.new("flas", "POINT"); li.energy = flash; li.shadow_soft_size = .01
    lo = bpy.data.objects.new("flas", li); sc.collection.objects.link(lo); lo.parent = cam; lo.location = (.02, .03, 0)
for n in photos:
    q = poz[str(int(n))]
    h, p, r = (math.radians(q[k]) for k in "hpr")
    F = Vector((math.sin(h) * math.cos(p), math.cos(h) * math.cos(p), math.sin(p))); R = Vector((math.cos(h), -math.sin(h), 0)); U = R.cross(F)
    rx, up = R * math.cos(r) + U * math.sin(r), -R * math.sin(r) + U * math.cos(r)
    m = Matrix((rx, up, -F)).transposed().to_4x4(); m.translation = (q["x"], q["y"], q["z"])
    cam.matrix_world = m
    cd.angle_x = 2 * math.atan(q["W"] / 2 / q["f"])
    sc.render.resolution_x, sc.render.resolution_y = round(q["W"] * scale), round(q["H"] * scale)
    render.shoot(outdir / f"r{int(n):03d}.png")
