"""Esyalari uretir -> gezinti/data/urun/<id>.glb + <id>_ao.webp + <id>_g.webp (yer golgesi) + data/urun_ham/_kayit/<id>.json
blender -b --factory-startup -P scripts/urun_ekle.py -- [--dilim 0/3] [--id koltuk3,berjer]
Sonra: python scripts/urun_katalog.py  (katalog.json'a yazar)"""
import json, math, sys, time
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "scripts"))
import urunler as U
import lib
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; ar = lambda k, d=None: A[A.index(k) + 1] if k in A else d
OUT = R / "gezinti/data/urun"; KY = R / "data/urun_kayit"; OUT.mkdir(exist_ok=True); KY.mkdir(exist_ok=True); SAYDAM = {"cam", "tul"}


def sahne():
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.render.threads_mode = "FIXED"; s.render.threads = 3; s.cycles.samples = 24; s.cycles.use_adaptive_sampling = False; s.cycles.use_denoising = False; s.render.bake.margin = 6
    w = s.world or bpy.data.worlds.new("w"); s.world = w; w.light_settings.distance = .45
    s.view_settings.view_transform = "Standard"; return s


def temizle():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for c in (bpy.data.meshes, bpy.data.curves, bpy.data.images): [c.remove(x) for x in list(c)]
    lib._avgs.clear()


def birlestir(ob, ad):
    dg = bpy.context.evaluated_depsgraph_get(); yeni = []
    for o in ob:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0: me.flip_normals()
        if not me.uv_layers: me.uv_layers.new(name="UVMap")
        me.uv_layers[0].name = "UVMap"; n = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(n); yeni.append(n)
    for o in ob: bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in yeni]; bpy.context.view_layer.objects.active = yeni[0]
    if len(yeni) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = ad; return o


def resim(ad, w, h): i = bpy.data.images.new(ad, w, h, float_buffer=True, is_data=True); i.generated_color = (1, 1, 1, 1); return i


def dugum(m, im):
    m.use_nodes = True; nt = m.node_tree; n = nt.nodes.get("_pis") or nt.nodes.new("ShaderNodeTexImage"); n.name = "_pis"; n.image = im; nt.nodes.active = n
    for q in nt.nodes: q.select = q == n


def yaz(im, p, ters=False):
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4)[::-1, :, 0]
    if ters:
        a = 1 - np.clip(a, 0, 1); h, w = a.shape; y, x = np.mgrid[0:h, 0:w]; k = np.minimum(np.minimum(x, w - 1 - x) / (w * .06), np.minimum(y, h - 1 - y) / (h * .06)); a = a * np.clip(k, 0, 1)
    np.save(p, np.clip(a, 0, 1).astype(np.float32))


def isle(id, ob, ad, grup, parca, ek, ham=False):
    s = bpy.context.scene; kati = [o for o in ob if not any(m and m.name in SAYDAM for m in o.data.materials)]; say = [o for o in ob if o not in kati]
    o = birlestir(kati, id); c = birlestir(say, id + "_cam") if say else None; hep = [q for q in (o, c) if q]
    if ek.get("kat"): [setattr(q, "scale", (ek["kat"],) * 3) for q in hep]; [q.select_set(True) for q in hep]; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    P = np.concatenate([np.array([q.matrix_world @ v.co for v in q.data.vertices]) for q in hep]); mn, mx = P.min(0), P.max(0); b = mx - mn; pis = []; k = {}
    if not ham:
        for q in hep: q.data.uv_layers.new(name="AO")
        o.data.uv_layers.active = o.data.uv_layers["AO"]; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.004, margin_method="FRACTION"); bpy.ops.object.mode_set(mode="OBJECT")
        n = 2048 if ek.get("gizle") else 1024 if max(b) > 1.4 or len(o.data.polygons) > 9000 else 512; ai = resim("ao", n, n); [dugum(m, ai) for m in o.data.materials]; pis.append(o); k["ao"] = 1
    g = ek.get("golge", 1); py = .5
    if g:
        W, H = b[0] + 2 * py, b[1] + 2 * py; bpy.ops.mesh.primitive_plane_add(size=1, location=((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2] - .001)); pl = bpy.context.active_object; pl.scale = (W, H, 1); m = bpy.data.materials.new("yer"); pl.data.materials.append(m); gi = resim("g", 256, max(64, round(256 * H / W))); dugum(m, gi); pis.append(pl); k["g"] = [round(float(W), 3), round(float(H), 3)]
    if c: c.hide_render = True
    if pis:
        bpy.ops.object.select_all(action="DESELECT"); [q.select_set(True) for q in pis]; bpy.context.view_layer.objects.active = pis[0]; bpy.ops.object.bake(type="AO", use_clear=False, margin=6)
        if not ham: yaz(ai, KY / f"{id}_ao.npy")
        if g: yaz(gi, KY / f"{id}_g.npy", True); bpy.data.objects.remove(pl)
    if c: c.hide_render = False
    for q in hep:
        for m in q.data.materials:
            n = m.node_tree.nodes.get("_pis") if m and m.use_nodes else None
            if n: m.node_tree.nodes.remove(n)
        q.data.uv_layers.active_index = 0; q.data.uv_layers[0].active_render = True
    bpy.ops.object.select_all(action="DESELECT"); [q.select_set(True) for q in hep]
    bpy.ops.export_scene.gltf(filepath=str(OUT / f"{id}.glb"), export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_texcoords=True, export_normals=True, export_animations=False, export_image_format="WEBP" if ham else "AUTO", export_image_quality=80)
    k.update(id=id, ad=ad, grup=grup, f=f"urun/{id}.glb", olcu=[round(float(v), 3) for v in b], **({"parca": parca} if parca else {}), **({"ham": 1} if ham else {}), **{a: v for a, v in ek.items() if a in ("yuk", "tavan", "not", "yer")})
    if ek.get("gizle"): k["takim"] = {"gizle": ek["gizle"], "yer": [round(float(v), 4) for v in ((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2])]}
    (KY / f"{id}.json").write_text(json.dumps(k, ensure_ascii=False)); return b, sum(len(q.data.polygons) for q in hep)


sahne(); i, n = map(int, ar("--dilim", "0/1").split("/")); sec = set(ar("--id").split(",")) if ar("--id") else None
import takimlar as T
isler = [("U", x) for x in T.LISTE + U.LISTE] + [("H", x) for x in U.HAM]; isler = [x for x in isler if not sec or x[1][0] in sec][i::n]
for t, x in isler:
    t0 = time.time(); temizle()
    try:
        if t == "U": id, ad, grup, f, parca, ek = x; f(); bpy.context.view_layer.update(); r = isle(id, list(bpy.data.objects), ad, grup, parca, ek)
        else:
            id, dosya, ad, grup, ek = x; bpy.ops.import_scene.gltf(filepath=str(R / "data/urun_ham" / dosya)); bpy.context.view_layer.update(); ob = [o for o in bpy.data.objects if o.type == "MESH"]
            if ek.get("cam"):   # resmi kapatan opak cam yuzlerini at, yer tutucu baskinin yerine kendi resmimizi koy
                import bmesh
                for o in ob:
                    i_ = {i for i, s in enumerate(o.material_slots) if s.material and s.material.name.endswith(ek["cam"])}; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f_ for f_ in bm.faces if f_.material_index in i_], context="FACES"); bm.to_mesh(o.data); bm.free()
                    for s in o.material_slots:
                        for nd in (s.material.node_tree.nodes if s.material and s.material.name.endswith("_artwork") else []):
                            if nd.type == "TEX_IMAGE" and nd.image and "_diff" in nd.image.name: nd.image = bpy.data.images.load(str(R / "textures" / ek["resim"]))
            if ek.get("enuzun"):
                kok = {}
                for o in ob:
                    q = o
                    while q.parent: q = q.parent
                    kok.setdefault(q.name, []).append(o)
                yuk = lambda l: max((o.matrix_world @ v.co).z for o in l for v in o.data.vertices); en = [o for o in ob if o.name.endswith(ek["son"])] if ek.get("son") else max(kok.values(), key=yuk); [bpy.data.objects.remove(o) for o in ob if o not in en]; ob = en; h = yuk(en); f = (ek["enuzun"] - .33) / h
                pts = [o.matrix_world @ v.co for o in ob for v in o.data.vertices]; alt = [p for p in pts if p.z < .06 * h] or pts; cx, cy = sum(p.x for p in alt) / len(alt), sum(p.y for p in alt) / len(alt)
                from mathutils import Matrix
                for o in ob: o.matrix_world = Matrix.Translation((0, 0, .33)) @ Matrix.Scale(f, 4) @ Matrix.Translation((-cx, -cy, 0)) @ o.matrix_world
                if ek.get("saksi"): lib._mats.clear(); lib.mat("saksi", "#d9d5cc", .55); lib.mat("toprak", "#3a2b20", 1); ob += [lib.lathe("saksi", [(0, 0), (.13, 0), (.14, .01), (.185, .33), (.19, .36), (.178, .36), (.168, .325), (0, .325)], "saksi"), lib.lathe("toprak", [(.172, .328), (.09, .335), (0, .34)], "toprak")]
                bpy.context.view_layer.update()
            r = isle(id, ob, ad, grup, None, ek, True)
        print("URUN", id, [round(float(v), 2) for v in r[0]], r[1], "yuz", (OUT / f"{id}.glb").stat().st_size // 1024, "KB", round(time.time() - t0, 1), "sn", flush=True)
    except Exception as e:
        import traceback; traceback.print_exc(); print("URUN HATA", x[0], e, flush=True)
