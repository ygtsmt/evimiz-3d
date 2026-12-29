"""Sahne ayari ve kamera yardimcilari."""
import math

import bpy
from mathutils import Vector


def setup(w=1280, h=720, samples=64, exposure=0.0, world="night", sky=1.0, look="AgX - Base Contrast"):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "METAL"; p.get_devices()
    for d in p.devices:
        d.use = d.type == "METAL"
    c = s.cycles
    c.device = "GPU"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    try:
        c.denoising_use_gpu = True
    except AttributeError:
        pass
    c.max_bounces = 10; c.diffuse_bounces = 6; c.glossy_bounces = 5; c.transmission_bounces = 10; c.transparent_max_bounces = 16
    c.sample_clamp_indirect = 6; c.caustics_reflective = False; c.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = look
    except TypeError:
        pass
    s.view_settings.exposure = exposure
    s.render.image_settings.file_format = "PNG"
    s.unit_settings.system = "METRIC"
    set_world(world, sky)


def set_world(kind, strength=1.0):
    from lib import TEX
    s = bpy.context.scene
    w = s.world or bpy.data.worlds.new("Dunya"); s.world = w
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground"); nt.links.new(bg.outputs[0], out.inputs[0])
    if kind == "night":
        bg.inputs[0].default_value = (.010, .013, .022, 1); bg.inputs[1].default_value = strength
    elif kind == "studio":
        bg.inputs[0].default_value = (.85, .87, .9, 1); bg.inputs[1].default_value = strength
    else:
        e = nt.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(str(TEX / "sky_day.hdr"), check_existing=True)
        nt.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength


def camera(pos, look=None, heading=None, pitch=0, roll=0, fov_long=67.3, name="Kamera"):
    """heading: 0=+Y, 90=+X (saat yonu). fov_long: uzun kenar gorus acisi (derece)."""
    cd = bpy.data.cameras.new(name); o = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(o)
    o.location = pos
    if look is not None:
        o.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    else:
        o.rotation_mode = "XYZ"
        o.rotation_euler = (math.radians(90 + pitch), math.radians(roll), math.radians(-heading))
    cd.angle = math.radians(fov_long); cd.clip_start = .02
    bpy.context.scene.camera = o
    return o


def shoot(path):
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


_im = {}
PENCERESIZ = ("hol", "koridor", "wc", "banyo")   # gunduz de lambasi acik kalan yerler


def isik_modu(day, h):
    """Gunduz: gokyuzu + gunes + pencere portallari; penceresiz yerlerde lamba acik. Gece: butun lambalar."""
    s = bpy.context.scene; oda = {r["id"]: r["polygon"] for r in h["rooms"] if not r.get("outdoor")}

    def nerede(x, y):
        for k, p in oda.items():
            xs, ys = [a[0] for a in p], [a[1] for a in p]
            if min(xs) <= x <= max(xs) and min(ys) <= y <= max(ys): return k
    if not _im:
        _im["lamba"] = [(o, nerede(*o.matrix_world.translation[:2])) for o in s.objects if o.type == "LIGHT"]
        _im["isima"] = [(n.inputs["Emission Strength"], n.inputs["Emission Strength"].default_value) for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Strength"].default_value > 0]
        g = bpy.data.objects.new("Gunes", bpy.data.lights.new("Gunes", "SUN")); s.collection.objects.link(g); g.data.energy = 3.2; g.data.angle = math.radians(1.2); g.data.color = (1, .95, .87); g.rotation_euler = Vector((-.62, .28, -.55)).to_track_quat("-Z", "Y").to_euler(); _im["gun"] = [g]
        for w in h["windows"] + [d for d in h["doors"] if "balkon" in d["id"].lower()]:
            (x0, y0), (x1, y1) = w["p0"], w["p1"]; z0, z1 = w.get("sill", .8), w.get("head", w.get("height", 2.1)); hx = abs(x1 - x0) < abs(y1 - y0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            rid = w.get("room") or next(b for b in w["between"] if b in oda)
            if rid == "wc" or "banyo_S" in w["id"]: continue
            p = oda[rid]; mx, my = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p); d = Vector((math.copysign(1, mx - cx), 0, 0)) if hx else Vector((0, math.copysign(1, my - cy), 0))
            l = bpy.data.lights.new("Portal", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = math.hypot(x1 - x0, y1 - y0), z1 - z0; l.cycles.is_portal = True
            o = bpy.data.objects.new("Portal", l); s.collection.objects.link(o); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); o.location = Vector((cx, cy, (z0 + z1) / 2)) - d * .21; _im["gun"].append(o)
    set_world("day" if day else "night", 3.0 if day else 1.0)
    for o, r in _im["lamba"]: o.hide_render = day   # gunduz butun lambalar sonuk (sayfada lamba isigi ayri pisirilir: lamba_modu)
    for i, v in _im["isima"]: i.default_value = 0 if day else v
    for o in _im["gun"]: o.hide_render = not day


def lamba_modu(h, rid, grup=()):
    """Yalniz bir odanin yeni tavan lambasi (Yeni_<oda>_isik) yanar; gok, gunes, pencere portallari kapali. Sayfa bu katkiyi lamba acilinca ekler.
    grup: birlikte yanan odalar (tek mekan, ornek giris + koridor): hepsinin lambasi yanar, yoksa sinirda isik dikisi kalir."""
    isik_modu(True, h); set_world("night", 0.0)
    for o in _im["gun"]: o.hide_render = True
    var = False
    for o, r in _im["lamba"]:
        o.hide_render = not ((r == rid or r in grup) and o.name.startswith("Yeni_")); var |= not o.hide_render
    return var
