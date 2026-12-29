"""ev.blend -> gezinti/data: ev.glb (geometri) + isik haritalari (.npy, sonra web_isik.py webp yapar) + birim listesi.
Blender -b ev.blend -P scripts/web_aktar.py -- [--res 2048] [--samples 192] [--modlar gunduz,gece] [--odalar salon,mutfak] [--isiksiz] [--los hol,koridor --los_ornek 1024]
--los: penceresiz yerler; gun isigi yalniz kapidan gelir, az ornekle kumlu cikar. Bu odalarin gunduz haritalari --los_ornek ile pisirilir.
"""
import json, math, sys, time
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "scripts"))
import render
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = lambda k, d: A[A.index("--" + k) + 1] if "--" + k in A else d
RES, SMP, MODS = int(opt("res", 2048)), int(opt("samples", 192)), opt("modlar", "gunduz,gece").split(",")
LOS_N = int(opt("los_ornek", 1024))
OUT = ROOT / "gezinti/data"; NP = ROOT / "data/isik_ham"; NP.mkdir(exist_ok=True, parents=True); (OUT / "isik").mkdir(exist_ok=True, parents=True)
h = json.loads((ROOT / "data/house.json").read_text())
YN = json.loads((ROOT / "data/yenileme.json").read_text()) if (ROOT / "data/yenileme.json").exists() else {}   # yenileme: eski birimler kendi isik haritasinda (_t), yenilerin adi _Yeni ile biter
LOS = set(filter(None, opt("los", ",".join(YN.get("los", []))).split(",")))
ESKI = set(YN.get("eski", []))
rooms = {r["id"]: r["polygon"] for r in h["rooms"] if not r.get("outdoor")}
sc = bpy.context.scene


def inside(p, x, y):
    c = False; j = len(p) - 1
    for i in range(len(p)):
        (a, b), (d, e) = p[i], p[j]
        if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a:
            c = not c
        j = i
    return c


def segd(p, x, y):
    m = 9e9
    for (a, b), (c, d) in zip(p, p[1:] + p[:1]):
        L = (c - a) ** 2 + (d - b) ** 2; t = max(0, min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / L)) if L else 0
        m = min(m, math.hypot(x - a - t * (c - a), y - b - t * (d - b)))
    return m


def room_of(x, y):
    for k, p in rooms.items():
        if inside(p, x, y):
            return k
    return min(rooms, key=lambda k: segd(rooms[k], x, y))


# ---------------------------------------------------- 0) malzeme tarifleri
tan = {}
sr = lambda c: "#" + "".join(f"{round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)):02x}" for v in [min(1, max(0, x)) for x in list(c)[:3]])


def geri(sok, tip):
    """soketten geriye dogru yuruyup ilk 'tip' dugumunu bul"""
    yig, gor = [l.from_node for l in sok.links], set()
    while yig:
        n = yig.pop(0)
        if n.name in gor: continue
        gor.add(n.name)
        if n.type == tip: return n
        yig += [l.from_node for i in n.inputs for l in i.links]


for m in bpy.data.materials:
    if "tanim" in m: tan[m.name] = json.loads(m["tanim"]); continue
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.node_tree else None
    if not b: continue
    g = lambda k: b.inputs[k].default_value; bc = b.inputs["Base Color"]
    t = dict(rough=g("Roughness"), metal=g("Metallic"), coat=g("Coat Weight"), emit=g("Emission Strength") if sum(list(g("Emission Color"))[:3]) else 0)
    im, rp = geri(bc, "TEX_IMAGE"), geri(bc, "VALTORGB")
    if m.name == "mutfak_mermer": t.update(kind="tile", tex="counter_marble")
    elif im and im.image:
        mp = geri(im.inputs[0], "MAPPING"); ol = list(mp.inputs["Scale"].default_value)[:2] if mp else (1, 1)
        t.update(kind="resim", src=bpy.path.abspath(im.image.filepath), w=1 / ol[0], h=1 / ol[1], ayna=im.extension == "MIRROR")
    else:
        c = g("Base Color")
        if rp: e = rp.color_ramp.elements; c = [sum(q.color[i] for q in e) / len(e) for i in range(3)]
        cam = g("Transmission Weight") > .5 or any(n.type == "BSDF_TRANSPARENT" for n in m.node_tree.nodes)
        t.update(kind="glass" if cam else "flat", color=sr(c), tint=sr(c))
    tan[m.name] = t
(ROOT / "data/malzeme_ham.json").write_text(json.dumps(tan, indent=0, ensure_ascii=False).replace(f"{ROOT}/", ""))   # yollar proje klasorune gore

TV_ = {r["id"]: r.get("ceiling_h", 2.6) for r in h["rooms"]}


key0 = lambda o: o.users_collection[0].name if o.users_collection else o.name


def yon_duzelt(me):
    """Tarayici arka yuzu cizmez: ters bakan parcalari cevir. Kapali parca -> hacim isareti; acik parca -> odaya bakmali."""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); gor = set(); ters = []; ic = lambda v: any(0 < v.z < TV_[k] and inside(p, v.x, v.y) for k, p in rooms.items())
    for f0 in bm.faces:
        if f0 in gor: continue
        yig, ada = [f0], []; gor.add(f0)
        while yig:
            f = yig.pop(); ada.append(f)
            for e in f.edges:
                for q in e.link_faces:
                    if q not in gor: gor.add(q); yig.append(q)
        if all(len(e.link_faces) == 2 for f in ada for e in f.edges):
            o0 = ada[0].verts[0].co; v = 0
            for f in ada:
                a = f.verts[0].co - o0
                for i in range(1, len(f.verts) - 1): v += a.dot((f.verts[i].co - o0).cross(f.verts[i + 1].co - o0))
            if v < 0: ters += ada
        elif len(ada) < 4000:
            A_ = sk = 0
            for f in ada: c = f.calc_center_median(); a = f.calc_area(); A_ += a; sk += a * (ic(c + f.normal * .03) - ic(c - f.normal * .03))
            if sk < -.05 * A_: ters += ada
    if ters: bmesh.ops.reverse_faces(bm, faces=ters, flip_multires=False); bm.to_mesh(me)
    bm.free(); return len(ters)


# ---------------------------------------------------- 1) nesneleri birim birim duz mesh yap
dg = bpy.context.evaluated_depsgraph_get(); units = {}; t0 = time.time(); cevrilen = []; kirpik = []
src = [o for o in sc.objects if o.type in ("MESH", "CURVE") and not o.hide_render and not o.name.startswith(("Ust_kapak", "Doseme"))]
for o in src:
    ev = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    if not me.polygons:
        continue
    nt_ = sum(len(q.vertices) - 2 for q in me.polygons); sinir = 1200
    if nt_ > (6000 if 'etek' in key0(o) else sinir) and not o.name.startswith(("Duvar_", "Zemin_", "Tavan_", "Kiris_")):   # tarayici icin seyrelt
        hed = 3500 if "Tavan_Siva" in (o.users_collection[0].name if o.users_collection else "") else sinir + (nt_ - sinir) * .28
        t = bpy.data.objects.new("sey", me); sc.collection.objects.link(t); md = t.modifiers.new("d", "DECIMATE"); md.ratio = hed / nt_; md.use_collapse_triangulate = True; bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get()); bpy.data.objects.remove(t); dg = bpy.context.evaluated_depsgraph_get()
    me.transform(o.matrix_world)
    if o.name.startswith("Duvar_") and o.name[6:] in rooms:   # tavanin ustunde kalan gizli serit isik haritasini kirletmesin
        import bmesh
        ch = next(r["ceiling_h"] for r in h["rooms"] if r["id"] == o.name[6:]); bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if min(v.co.z for v in f.verts) > ch - .004], context="FACES"); bm.to_mesh(me); bm.free()
    if o.matrix_world.determinant() < 0:
        me.flip_normals()
    if not o.name.startswith(("Duvar_", "Zemin_", "Tavan_", "Kiris_")) and yon_duzelt(me): cevrilen.append(o.name)
    if not o.name.startswith(("Duvar_", "Zemin_", "Tavan_", "Kiris_")) and len(me.vertices):   # tavanin ustune tasan serit goge bakar: isik haritasina parlak cizgi basar
        import bmesh
        ch = TV_.get(room_of(sum(v.co.x for v in me.vertices) / len(me.vertices), sum(v.co.y for v in me.vertices) / len(me.vertices)))
        if ch and max(v.co.z for v in me.vertices) > ch + .0005 > min(v.co.z for v in me.vertices):
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, ch), plane_no=(0, 0, 1), clear_outer=True); bm.to_mesh(me); bm.free(); kirpik.append((o.name, round(ch, 3)))
            if not me.polygons: continue
    if "UVMap" not in me.uv_layers:
        (me.uv_layers[0] if me.uv_layers else me.uv_layers.new()).name = "UVMap"
    for u in [u.name for u in me.uv_layers if u.name != "UVMap"]:
        me.uv_layers.remove(me.uv_layers[u])
    n = o.name; pre = n.split("_")[0]
    tur = {"Zemin": "zemin", "Duvar": "duvar", "Tavan": "tavan", "Kiris": "kiris"}.get(pre)
    if tur:
        key = n if tur != "kiris" else "Kiris_" + n.split("_")[1]
        room = n.split("_")[1]
    else:
        key = o.users_collection[0].name if o.users_collection else n
        tur = "isik" if key.startswith("Isik_") else "kapi" if "kapi" in key.lower() or key.startswith("D_") else "esya"; room = None
    units.setdefault(key, dict(tur=tur, oda=room, me=[]))["me"].append(me)
for c in [o for o in sc.objects if o.type in ("MESH", "CURVE")]:
    bpy.data.objects.remove(c)
objs = []
for k, u in units.items():
    tmp = [bpy.data.objects.new("t", m) for m in u["me"]]
    for t in tmp:
        sc.collection.objects.link(t)
    if len(tmp) > 1:
        with bpy.context.temp_override(active_object=tmp[0], object=tmp[0], selected_objects=tmp, selected_editable_objects=tmp):
            bpy.ops.object.join()
    o = tmp[0]; o.name = k; o.data.name = k
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; cx, cy = sum(b.x for b in bb) / 8, sum(b.y for b in bb) / 8
    if not u["oda"] or u["oda"] not in rooms:
        u["oda"] = "" if u["oda"] else room_of(cx, cy)
    o["birim"], o["oda"], o["tur"] = k, u["oda"], u["tur"]
    oda = u["oda"] or "hol"
    if u["tur"] == "isik": o["lm"] = ""; o.visible_shadow = False; o.visible_diffuse = False; objs.append(o); continue
    o["lm"] = (f"{oda}_t" if k in ESKI else f"{oda}_{'y' if u['tur'] in ('zemin', 'duvar', 'tavan', 'kiris') else 'e'}") if u["oda"] else ""
    objs.append(o)
(ROOT / "data/yenileme_birim.json").write_text(json.dumps({"yeni": sorted(o.name for o in objs if o.name.endswith("_Yeni")), "eski": sorted(o.name for o in objs if o.name in ESKI)}, ensure_ascii=False, indent=0))
KALIR = ("Pencere", "Dograma", "Petek", "Radyator", "Supurgelik", "Kartonpiyer", "Kiris", "Tavan", "Elektrik", "Sigorta", "Buat", "priz", "Priz", "Anahtar", "Profil", "Cita", "Derz", "Havalandirma", "Kombi", "Esik", "Kasa", "Boru", "Denizlik", "Siva", "Zil", "Diafon", "Kapi", "Sarkit", "Avize", "Kablo")
SOKULUR = ("Banyo_Petek", "Banyo_Kor_Boru")   # hazir banyo takimi bunlari da kaldiriyor
sokul = {}   # tadilatta kalkacak eski esyalar: oda -> {birim: alan}
for o in objs:
    if o["tur"] == "esya" and o["oda"] and (o.name in SOKULUR or not any(k in o.name for k in KALIR)): sokul.setdefault(o["oda"], {})[o.name] = round(sum(p.area for p in o.data.polygons), 3)
(ROOT / "data/sokul.json").write_text(json.dumps(sokul, ensure_ascii=False, indent=0))
engel = []
for o in objs:   # yururken icinden gecilmeyecek esyalar
    bb = [v.co for v in o.data.vertices]; x0, x1, y0, y1, z0, z1 = min(v.x for v in bb), max(v.x for v in bb), min(v.y for v in bb), max(v.y for v in bb), min(v.z for v in bb), max(v.z for v in bb)
    if o["tur"] == "esya" and z0 < .9 and z1 > .3 and min(x1 - x0, y1 - y0) > .09 and (x1 - x0) * (y1 - y0) < 2.2 and not any(k in o.name for k in ("Tezgah", "Supurgeli", "Kartonpiyer", "Dogalgaz", "Elektrik", "Kablo", "Cita", "Profil", "Siva", "Delik", "Iz", "Isik", "Esik")):
        engel.append({"b": o.name, "k": [round(v, 3) for v in (x0, y0, x1, y1)]})
(ROOT / "data/engel.json").write_text(json.dumps(engel, ensure_ascii=False, indent=0))
print("cevrilen parca", len(cevrilen), cevrilen[:6]); print("birim kirpilan", len(kirpik), kirpik)
print("birim", len(objs), "ucgen", sum(len(o.data.loop_triangles) or sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs), round(time.time() - t0), "sn")

# ---------------------------------------------------- 2) isik haritasi UV
atl = {}
for o in objs:
    if o["lm"]:
        atl.setdefault(o["lm"], []).append(o)
sad = opt("sadece", "")   # yalniz adi boyle biten haritalar, ornek _e_b
only = opt("odalar", "")   # yalniz bu odalarin isigini yeniden pisir (UV herkese yapilir; yerlesimi kayan atlas da eklenir)
vl = bpy.context.view_layer


def coz(k, os_):
    """atlas boyu: yapi yuzeyleri RES ya da yarisi; esyalar yaklasik 200 piksel/m"""
    al = sum(p.area for o in os_ for p in o.data.polygons)
    if k.endswith("_y"): return RES if al > 45 else RES // 2
    return int(min(RES, max(RES // 4, 2 ** math.ceil(math.log2(math.sqrt(al * (200 * RES / 2048) ** 2 / .5))))))


def duz_uv(os_, res):
    """Yapi yuzeyleri: ayni duzlemdeki butun yuzler tek ada olur (ek izi kalmaz), raflara dizilir."""
    G = {}
    for o in os_:
        me = o.data; uv = me.uv_layers.new(name="LM")
        for p in me.polygons:
            n = p.normal; ax = max(range(3), key=lambda i: abs(n[i])); key = (o.name if o["tur"] == "kiris" else "", ax, n[ax] > 0, round(p.center[ax] / .03))
            b = [i for i in range(3) if i != ax]
            G.setdefault(key, []).append((uv, p.loop_indices, [(me.vertices[me.loops[l].vertex_index].co[b[0]], me.vertices[me.loops[l].vertex_index].co[b[1]]) for l in p.loop_indices]))
    R_ = []
    for key, fs in G.items():
        xs = [c[0] for f in fs for c in f[2]]; ys = [c[1] for f in fs for c in f[2]]; w, hh = max(xs) - min(xs), max(ys) - min(ys)
        R_.append([w, hh, min(xs), min(ys), fs, hh > w])
    R_.sort(key=lambda r: -min(r[0], r[1])); pad = 12 / res

    def dene(k):
        x = y = pad; sh = 0; out = []
        for w, hh, *_ in R_:
            a, b = max(w, hh) * k, min(w, hh) * k
            if a > 1 - 2 * pad:
                return None
            if x + a + pad > 1:
                x = pad; y += sh + pad; sh = 0
            out.append((x, y)); x += a + pad; sh = max(sh, b)
        return out if y + sh + pad <= 1 else None
    lo, hi = 0, 1.0
    for _ in range(24):
        m = (lo + hi) / 2; lo, hi = (m, hi) if dene(m) else (lo, m)
    for (w, hh, x0, y0, fs, rot), (px, py) in zip(R_, dene(lo)):
        for uv, li, cs in fs:
            for l, (x, y) in zip(li, cs):
                u, v = (x - x0) * lo, (y - y0) * lo
                uv.data[l].uv = (px + v, py + u) if rot else (px + u, py + v)
    print("  duz uv", os_[0]["lm"], "ada", len(R_), "piksel/m", round(lo * res))


for k, os_ in atl.items():
    if k.endswith("_y"):
        duz_uv(os_, coz(k, os_)); continue
    bpy.ops.object.select_all(action="DESELECT")
    for o in os_:
        uv = o.data.uv_layers.new(name="LM"); o.data.uv_layers.active = uv; o.select_set(True)
    vl.objects.active = os_[0]
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0, area_weight=0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="AXIS_ALIGNED", margin_method="FRACTION", margin=4.4 / coz(k, os_), shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in os_:
        o.data.uv_layers.active = o.data.uv_layers["UVMap"]
print("uv", list(atl), round(time.time() - t0), "sn")

# ---------------------------------------------------- 3) pisirme
if "--isiksiz" not in A:
    import hashlib   # UV yerlesimi her calistirmada ayni cikmayabiliyor: kayan atlas secilmese de yeniden pisirilir
    def ozet(os_):
        q = hashlib.md5()
        for o in os_:
            b = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers["LM"].data.foreach_get("uv", b); q.update(np.round(b * 4096).astype(np.int32).tobytes())
        return q.hexdigest()
    UVF = ROOT / "data/lm_uv.json"; uvs = {k: ozet(v) for k, v in atl.items()}; onc = json.loads(UVF.read_text()) if UVF.exists() else {}; UVF.unlink(missing_ok=True)
    bake = {}; baken = {}; ATL = {k: v for k, v in atl.items() if not only or k.split("_")[0] in only.split(",") or onc.get(k) != uvs[k]}; print("birim pisecek", list(ATL))
    PARKE = dict(u.split("|") for u in YN.get("parke", {}).get("yuzey", []))   # isik yeni parkeyle pisirilir (yansiyan renk); sayfadaki asil malzeme degismez
    bp = None
    if PARKE:
        bp = bpy.data.materials.new("bake_parke"); bp.use_nodes = True; _b = next(n for n in bp.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        _b.inputs["Base Color"].default_value = (.40, .35, .29, 1); _b.inputs["Roughness"].default_value = .4

    def kopya(o):
        c = o.copy(); c.data = o.data.copy(); sc.collection.objects.link(c)
        if bp and o.name in PARKE:
            for i, m in enumerate(c.data.materials):
                if m and m.name == PARKE[o.name]: c.data.materials[i] = bp
        return c

    def birles(cp, ad):
        if len(cp) > 1:
            with bpy.context.temp_override(active_object=cp[0], object=cp[0], selected_objects=cp, selected_editable_objects=cp):
                bpy.ops.object.join()
        cp[0].name = ad; return cp[0]
    for k, os_ in atl.items():   # yeni birimler ayri kopya: eski halin isigi pisirilirken saklanir
        es_ = [o for o in os_ if not o.name.endswith("_Yeni")]; yn_ = [o for o in os_ if o.name.endswith("_Yeni")]
        if es_: bake[k] = birles([kopya(o) for o in es_], "BAKE_" + k)
        if yn_: baken[k] = birles([kopya(o) for o in yn_], "BAKEN_" + k)
        if k not in bake: bake[k] = baken.pop(k)
    TT = [k for k in bake if k.endswith("_t")]
    for k in TT: bake[k].hide_render = True
    KALAN = {}   # eskiler sokuldugunde yerinde kalanlar (petek, pencere, korniş...): onlarin da 'bos oda' isigi pisirilir
    for od in ("mutfak", "banyo", "wc", "hol"):
        cp = []
        for o in atl.get(od + "_e", []):
            if o.name not in sokul.get(o["oda"], {}): cp.append(kopya(o))
        if not cp: continue
        if len(cp) > 1:
            with bpy.context.temp_override(active_object=cp[0], object=cp[0], selected_objects=cp, selected_editable_objects=cp):
                bpy.ops.object.join()
        cp[0].name = "KALAN_" + od; cp[0].hide_render = True; KALAN[od] = cp[0]
    for o in objs:
        if o["lm"] in atl:
            o.hide_render = True   # yerlerine birlesik kopyalari var
    render.setup(samples=SMP); c = sc.cycles; c.use_adaptive_sampling = False; c.max_bounces = 8; c.diffuse_bounces = 7; c.sample_clamp_indirect = 8
    nodes = {}
    rz = {k: coz(k, os_) for k, os_ in atl.items()}
    for m in bpy.data.materials:
        if m.users and m.node_tree:
            nt = m.node_tree; i = nt.nodes.new("ShaderNodeTexImage"); u = nt.nodes.new("ShaderNodeUVMap"); u.uv_map = "LM"; nt.links.new(u.outputs[0], i.inputs[0]); nodes[m.name] = i
    def pisir(hedef, k, ad):
        t = time.time(); r_ = rz[k.removesuffix("_b")]; im = bpy.data.images.new("LM", r_, r_, alpha=False, float_buffer=True); im.colorspace_settings.name = "Non-Color"
        for m, i in nodes.items():
            i.image = im; bpy.data.materials[m].node_tree.nodes.active = i
        bpy.ops.object.select_all(action="DESELECT"); vl.objects.active = hedef[0]
        for q in hedef: q.select_set(True); q.data.uv_layers.active = q.data.uv_layers["LM"]
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=0, use_clear=True, target="IMAGE_TEXTURES")
        a = np.empty(r_ * r_ * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(r_, r_, 4)[::-1, :, :3]
        np.save(NP / f"{ad}.npy", a.astype(np.float16)); bpy.data.images.remove(im)
        print("PISTI", ad, r_, "ort", round(float(a.mean()), 4), "maks", round(float(a.max()), 2), round(time.time() - t), "sn", flush=True)
    for mod in MODS:
        if mod == "lamba":   # her odanin yeni tavan lambasi tek basina (gun isigi yok); sayfa lamba acilinca o odanin yuzeylerine ekler
            for r in sorted({k.split("_")[0] for k in bake if k.endswith(("_y", "_e"))}):
                if not render.lamba_modu(h, r, next((g for g in YN.get("lamba_grup", []) if r in g), ())): continue
                for k in (r + "_y", r + "_e"):
                    if k in bake and k in ATL: pisir([bake[k]] + ([baken[k]] if k in baken else []), k, f"lamba_{k}")
                # eski esyalari sokulmus oda: lamba isigi da esyasiz (yoksa dolabin golgesi duvarda kara leke kalir)
                if r in KALAN and r + "_y" in ATL and r + "_e" in bake:
                    sak = [q for q in (bake[r + "_e"], baken.get(r + "_e")) if q]
                    for q in sak: q.hide_render = True
                    KALAN[r].hide_render = False
                    pisir([bake[r + "_y"]] + ([baken[r + "_y"]] if r + "_y" in baken else []), r + "_y", f"lamba_{r}_y_b")
                    pisir([KALAN[r]], r + "_e", f"lamba_{r}_e_b")
                    for q in sak: q.hide_render = False
                    KALAN[r].hide_render = True
            continue
        render.isik_modu(mod == "gunduz", h)
        # bos 0: yenilenmis ev; 1: eski esyalari sokulmus oda (_b); 2: eski supurgelik, kartonpiyer, esikler (_t), yeniler saklanir
        for k, o, bos in [(k, o, 0) for k, o in bake.items() if k in ATL and k not in TT] + [(k + "_b", bake[k], 1) for k in ("mutfak_y", "banyo_y", "wc_y", "hol_y") if k in ATL] + [(q + "_e_b", o, 1) for q, o in KALAN.items() if q + "_e" in ATL] + [(k, bake[k], 2) for k in TT if k in ATL]:
            if sad and not k.endswith(sad) and onc.get(k.removesuffix("_b")) == uvs[k.removesuffix("_b")]: continue
            es = bake.get(k.split("_")[0] + "_e") if bos == 1 else None; kal = [KALAN[k.split("_")[0]]] if k.split("_")[0] in KALAN else []
            hedef = [o] + ([baken[k.removesuffix("_b")]] if k.removesuffix("_b") in baken and not k.endswith("_e_b") else [])
            saklanan = ([es, baken.get(k.split("_")[0] + "_e")] if es else []) + (list(baken.values()) if bos == 2 else [])
            for q in saklanan:
                if q: q.hide_render = True
            if es:   # eski esyalar sokulmus oda: duvarda dolap golgesi kalmasin
                for q in kal: q.hide_render = False
            if bos == 2:
                for q in TT: bake[q].hide_render = False
            sc.cycles.samples = LOS_N if mod == "gunduz" and k.split("_")[0] in LOS else SMP
            t = time.time(); r_ = rz[k.removesuffix("_b")]; im = bpy.data.images.new("LM", r_, r_, alpha=False, float_buffer=True); im.colorspace_settings.name = "Non-Color"
            for m, i in nodes.items():
                i.image = im; bpy.data.materials[m].node_tree.nodes.active = i
            bpy.ops.object.select_all(action="DESELECT"); vl.objects.active = o
            for q in hedef: q.select_set(True); q.data.uv_layers.active = q.data.uv_layers["LM"]
            bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=0, use_clear=True, target="IMAGE_TEXTURES")
            a = np.empty(r_ * r_ * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(r_, r_, 4)[::-1, :, :3]
            for q in saklanan:
                if q: q.hide_render = False
            if es:
                for q in kal: q.hide_render = True
            if bos == 2:
                for q in TT: bake[q].hide_render = True
            np.save(NP / f"{mod}_{k}.npy", a.astype(np.float16)); bpy.data.images.remove(im); sc.cycles.samples = SMP
            print("PISTI", mod, k, r_, "ort", round(float(a.mean()), 4), "maks", round(float(a.max()), 2), round(time.time() - t), "sn", flush=True)
    UVF.write_text(json.dumps(uvs))
    for o in [*bake.values(), *baken.values(), *KALAN.values()]:
        bpy.data.objects.remove(o)
    for o in objs:
        o.hide_render = False

# ---------------------------------------------------- 4) GLB
for m in list(bpy.data.materials):
    if m.users:
        m.use_nodes = False
for o in objs:
    for i, u in enumerate(list(o.data.uv_layers)):
        pass
bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    if o["lm"] or o["birim"] == "Duvar_dis" or o["tur"] == "isik":
        o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT / "ev.glb"), export_format="GLB", use_selection=True, export_extras=True, export_yup=True, export_apply=False, export_materials="EXPORT", export_image_format="NONE", export_cameras=False, export_lights=False, export_animations=False)
print("GLB", (OUT / "ev.glb").stat().st_size // 1024, "KB", round(time.time() - t0), "sn")
