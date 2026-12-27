"""Ortak Blender kutuphanesi: malzemeler + temel sekiller. Birim: metre, Z yukari.

Yerlestirme:  with at(x, y, rot, z=0): ...   -> icindeki tum sekiller bu yerel eksende cizilir.
Duvara gore calismak icin  with on_wall((x,y), "N"): yerel +X duvar boyunca SAGA (duvara bakarken),
yerel +Y duvardan ODAYA dogru, +Z yukari. Duvar yuzeyi y=0.
"""
import json
import math
from contextlib import contextmanager
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parent.parent
TEX = ROOT / "textures"
_stack = [Matrix.Identity(4)]
_coll = [None]
_mats = {}


# ---------------------------------------------------------------- yerlestirme
@contextmanager
def at(x=0, y=0, rot=0, z=0):
    _stack.append(_stack[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, "Z"))
    try:
        yield
    finally:
        _stack.pop()


@contextmanager
def tilt(axis, deg, pivot=(0, 0, 0)):
    p = Matrix.Translation(pivot)
    _stack.append(_stack[-1] @ p @ Matrix.Rotation(math.radians(deg), 4, axis) @ p.inverted())
    try:
        yield
    finally:
        _stack.pop()


WALL_ROT = {"N": 180, "S": 0, "E": 90, "W": -90}


def on_wall(p, wall, z=0):
    """p: duvar uzerinde bir nokta; wall: duvarin yonu (N=+Y tarafi, E=+X ...). Yerel +Y odaya bakar.
    DIKKAT: yerel +X, duvara BAKAN kisiye gore SOLA dogrudur (sag el kurali)."""
    return at(p[0], p[1], WALL_ROT[wall], z)


@contextmanager
def group(name, parent=None):
    """Yeni koleksiyon. Icinde uretilen nesneler buraya girer."""
    par = parent or _coll[-1] or bpy.context.scene.collection
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in [k.name for k in par.children]:
        par.children.link(c)
    _coll.append(c)
    try:
        yield c
    finally:
        _coll.pop()


# ---------------------------------------------------------------- malzemeler
def lin(h, a=1.0):
    h = h.lstrip("#")
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in v) + (a,)


def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    _mats[name] = m
    return m, nt, b


def _img(nt, path, color, vec):
    n = nt.nodes.new("ShaderNodeTexImage")
    n.image = bpy.data.images.load(str(path), check_existing=True)
    n.image.colorspace_settings.name = "sRGB" if color else "Non-Color"
    nt.links.new(vec, n.inputs["Vector"])
    return n


def _uv(nt, w, h, rot=0, off=(0, 0)):
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / w, 1 / h, 1)
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(rot))
    mp.inputs["Location"].default_value = (off[0], off[1], 0)
    nt.links.new(uv.outputs[0], mp.inputs[0])
    return mp.outputs[0]


def tile_mat(name, tex=None, off=(0, 0), bump=.0012, tint=None):
    """textures.py ciktisi; UV metre cinsinden, boyut data/tiles.json'dan. off: metre cinsinden derz kaydirma."""
    if name in _mats:
        return _mats[name]
    tex = tex or name
    s = json.loads((ROOT / "data/tiles.json").read_text())[tex]
    m, nt, b = _new(name)
    v = _uv(nt, s["w"], s["h"], off=(-off[0] / s["w"], -off[1] / s["h"]))
    d = _img(nt, TEX / f"{tex}_diff.png", True, v)
    col = d.outputs[0]
    if tint:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
        mx.inputs[0].default_value = 1
        nt.links.new(col, mx.inputs[6]); mx.inputs[7].default_value = lin(tint); col = mx.outputs[2]
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(_img(nt, TEX / f"{tex}_rough.png", False, v).outputs[0], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Distance"].default_value = bump
    bp.inputs["Strength"].default_value = .8
    nt.links.new(_img(nt, TEX / f"{tex}_height.png", False, v).outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def wood_mat(name, tex, target, size=1.0, rot=0, rough=(.25, .45), coat=0.0, contrast=1.0, nor=.35):
    """PolyHaven ahsap dokusu; ortalama rengi 'target' (sRGB hex) olacak sekilde boyanir, damar korunur.
    rot=0: damar yerel dokunun kendi yonunde; dikey/yatay icin UV 'grain' ayari kullan."""
    if name in _mats:
        return _mats[name]
    m, nt, b = _new(name)
    v = _uv(nt, size, size, rot)
    d = _img(nt, TEX / f"{tex}_diff.jpg", True, v)
    avg = _avg(tex)
    t = lin(target)
    # (doku/ortalama)^contrast * hedef
    dv = nt.nodes.new("ShaderNodeVectorMath"); dv.operation = "DIVIDE"
    nt.links.new(d.outputs[0], dv.inputs[0]); dv.inputs[1].default_value = avg
    pw = nt.nodes.new("ShaderNodeVectorMath"); pw.operation = "POWER"
    nt.links.new(dv.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = (contrast,) * 3
    ml = nt.nodes.new("ShaderNodeVectorMath"); ml.operation = "MULTIPLY"
    nt.links.new(pw.outputs[0], ml.inputs[0]); ml.inputs[1].default_value = t[:3]
    nt.links.new(ml.outputs[0], b.inputs["Base Color"])
    r = _img(nt, TEX / f"{tex}_rough.jpg", False, v)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough
    nt.links.new(r.outputs[0], mr.inputs["Value"]); nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    n = nt.nodes.new("ShaderNodeNormalMap"); n.inputs["Strength"].default_value = nor
    nt.links.new(_img(nt, TEX / f"{tex}_nor_gl.jpg", False, v).outputs[0], n.inputs["Color"])
    nt.links.new(n.outputs[0], b.inputs["Normal"])
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = .12
    return m


_avgs = {}


def _avg(tex):
    if tex not in _avgs:
        im = bpy.data.images.load(str(TEX / f"{tex}_diff.jpg"), check_existing=False)
        im.scale(8, 8)
        p = list(im.pixels)
        s = [sum(p[i::4]) / 64 for i in range(3)]
        _avgs[tex] = tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in s)
        bpy.data.images.remove(im)
    return _avgs[tex]


def mat(name, color="#cccccc", rough=.4, metal=0.0, coat=0.0, trans=0.0, ior=1.45, emit=0.0, bump=0.0, bump_scale=60, sss=0.0, var=0.0):
    """Duz renkli malzeme. bump: metre cinsinden puruz yuksekligi (alci duvar ~0.0004)."""
    if name in _mats:
        return _mats[name]
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = .08
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = ior
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Scale"].default_value = .01
    if emit:
        b.inputs["Emission Color"].default_value = lin(color)
        b.inputs["Emission Strength"].default_value = emit
    if bump or var:
        g = nt.nodes.new("ShaderNodeNewGeometry")
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bump_scale; n.inputs["Detail"].default_value = 4
        nt.links.new(g.outputs["Position"], n.inputs["Vector"])
        if bump:
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = bump; bp.inputs["Strength"].default_value = 1
            nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
        if var:
            n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 2.2; n2.inputs["Detail"].default_value = 5
            nt.links.new(g.outputs["Position"], n2.inputs["Vector"])
            hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Color"].default_value = lin(color)
            mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .3; mr.inputs["From Max"].default_value = .7
            mr.inputs["To Min"].default_value = 1 - var; mr.inputs["To Max"].default_value = 1 + var
            nt.links.new(n2.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], hs.inputs["Value"]); nt.links.new(hs.outputs[0], b.inputs["Base Color"])
    return m


def glass(name="glass_clear", rough=0.0, tint="#ffffff", bump=0.0, bump_scale=120):
    """Ince pencere cami: isigi gecirir (golge isini seffaf) -> gunduz isik iceri girer, gurultu az."""
    if name in _mats:
        return _mats[name]
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = lin(tint)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = 1
    b.inputs["IOR"].default_value = 1.45
    if bump:
        g = nt.nodes.new("ShaderNodeNewGeometry"); n = nt.nodes.new("ShaderNodeTexVoronoi"); n.inputs["Scale"].default_value = bump_scale
        nt.links.new(g.outputs["Position"], n.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = bump
        nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    lp = nt.nodes.new("ShaderNodeLightPath"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = lin(tint)
    mx = nt.nodes.new("ShaderNodeMixShader")
    mth = nt.nodes.new("ShaderNodeMath"); mth.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Shadow Ray"], mth.inputs[0]); nt.links.new(lp.outputs["Is Diffuse Ray"], mth.inputs[1])
    nt.links.new(mth.outputs[0], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def _kayitli(kind, fn):
    """Malzemenin tarifini uzerine yazar (web aktarimi ayni rengi kurabilsin)."""
    import functools, inspect
    sg = inspect.signature(fn)

    @functools.wraps(fn)
    def g(*a, **k):
        m = fn(*a, **k)
        if "tanim" not in m:
            b = sg.bind(*a, **k); b.apply_defaults(); d = dict(b.arguments); d.pop("name", None); m["tanim"] = json.dumps({"kind": kind, **d})
        return m
    return g


mat, wood_mat, tile_mat, glass = _kayitli("flat", mat), _kayitli("wood", wood_mat), _kayitli("tile", tile_mat), _kayitli("glass", glass)


def M(name):
    """Hazir malzemeler. Renkler fotograflardan; palette.json ile degistirilebilir."""
    if name in _mats:
        return _mats[name]
    P = json.loads((ROOT / "data/palette.json").read_text())
    p = P[name]
    k = p.get("kind", "flat")
    a = {x: y for x, y in p.items() if x != "kind"}
    if "rough" in a and isinstance(a["rough"], list):
        a["rough"] = tuple(a["rough"])
    return {"flat": mat, "wood": wood_mat, "tile": tile_mat, "glass": glass}[k](name, **a)


# ---------------------------------------------------------------- sekiller
def _finish(name, bm, m, bevel=0, seg=2, smooth=False, grain="z", world=None, uv=True):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    if uv:
        _box_uv(bm, grain)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    (_coll[-1] or bpy.context.scene.collection).objects.link(o)
    o.matrix_world = world if world is not None else _stack[-1].copy()
    if m is not None:
        for x in (m if isinstance(m, (list, tuple)) else [m]):
            me.materials.append(M(x) if isinstance(x, str) else x)
    if bevel:
        b = o.modifiers.new("Bevel", "BEVEL")
        b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = math.radians(40); b.harden_normals = True
    if smooth or bevel:
        for p in me.polygons:
            p.use_smooth = True
        if not bevel:
            try:
                me.set_sharp_from_angle(angle=math.radians(35))
            except AttributeError:
                pass
    return o


def _box_uv(bm, grain):
    """Metre cinsinden kutu izdusumu. Ahsapta doku damari V ekseni kabul edilir;
    grain='z' damar dikey, 'x' damar yerel X boyunca, 'y' yerel Y boyunca. Fayans/yer icin grain=None."""
    uv = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    off = (hash(round(bm.verts[:][0].co.x * 977 + bm.verts[:][0].co.z * 463, 3)) % 97) / 97 if grain and len(bm.verts) else 0
    for f in bm.faces:
        n = f.normal
        a = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co
            u, v = [(c.y, c.z), (c.x, c.z), (c.x, c.y)][a]
            if grain == "x":
                u, v = [(c.y, c.z), (c.z, c.x), (c.y, c.x)][a]
            elif grain == "y":
                u, v = [(c.z, c.y), (c.x, c.z), (c.x, c.y)][a]
            l[uv].uv = (u + off, v + off * 1.7)


def box(name, x0, y0, z0, x1, y1, z1, m, bevel=.002, seg=2, grain="z"):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]]
    for f in [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        bm.faces.new([vs[i] for i in f])
    mn = min(x1 - x0, y1 - y0, z1 - z0)
    return _finish(name, bm, m, min(bevel, mn * .45), seg, grain=grain)


def prism(name, pts, z0, z1, m, bevel=.002, seg=2, grain="z", holes=()):
    """XY duzleminde cokgen (saat yonu tersi) -> z0..z1 arasi kati."""
    bm = bmesh.new()
    if holes:
        from mathutils.geometry import tessellate_polygon
        loops = [list(pts)] + [list(h) for h in holes]
        flat = [p for lp in loops for p in lp]
        tris = tessellate_polygon([[Vector((x, y, 0)) for x, y in lp] for lp in loops])
        lo = [bm.verts.new((x, y, z0)) for x, y in flat]; hi = [bm.verts.new((x, y, z1)) for x, y in flat]
        for t in tris:
            a, b, c = (Vector(flat[i]) for i in t)
            t = t if (b - a).cross(c - a) > 0 else t[::-1]
            bm.faces.new([hi[i] for i in t]); bm.faces.new([lo[i] for i in t[::-1]])
        k = 0
        for lp in loops:
            n = len(lp)
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new([lo[k + i], lo[k + j], hi[k + j], hi[k + i]])
            k += n
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.dissolve_limit(bm, angle_limit=.001, verts=bm.verts, edges=bm.edges)
    else:
        lo = [bm.verts.new((x, y, z0)) for x, y in pts]; hi = [bm.verts.new((x, y, z1)) for x, y in pts]
        bm.faces.new(hi); bm.faces.new(lo[::-1])
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new([lo[i], lo[j], hi[j], hi[i]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(name, bm, m, bevel, seg, grain=grain)


def plate(name, pts, y0, y1, m, bevel=.002, seg=2, grain="z", holes=()):
    """XZ duzleminde (duvara paralel) cokgen, y0..y1 kalinlik. Kapi kanadi, ayna, cerceve icin."""
    with tilt("X", 90):
        return prism(name, pts, -y1, -y0, m, bevel, seg, {"z": "y", "x": "x", "y": "z", None: None}[grain], holes)


def frame(name, x0, z0, x1, z1, w, y0, y1, m, bevel=.004, bottom=True, w_bottom=None):
    """Dikdortgen cerceve (dort parca, damar yonleri dogru, gonyeli gorunum icin ayri parca)."""
    r = [box(name + "_L", x0, y0, z0, x0 + w, y1, z1, m, bevel), box(name + "_R", x1 - w, y0, z0, x1, y1, z1, m, bevel),
         box(name + "_T", x0 + w, y0, z1 - w, x1 - w, y1, z1, m, bevel, grain="x")]
    if bottom:
        r.append(box(name + "_B", x0 + w, y0, z0, x1 - w, y1, z0 + (w_bottom or w), m, bevel, grain="x"))
    return r


def cyl(name, p, r, h, m, axis="z", seg=48, bevel=.001, r2=None):
    """p: taban merkezi; axis yonunde h kadar uzar."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=abs(h), matrix=Matrix.Translation((0, 0, h / 2)))
    R = {"z": Matrix.Identity(4), "x": Matrix.Rotation(math.pi / 2, 4, "Y"), "y": Matrix.Rotation(-math.pi / 2, 4, "X")}[axis]
    bm.transform(Matrix.Translation(p) @ R)
    return _finish(name, bm, m, bevel, 2, smooth=True)


def lathe(name, prof, m, p=(0, 0, 0), axis="z", seg=64, sx=1.0, sy=1.0):
    """prof: [(yaricap, yukseklik), ...] profili eksen etrafinda dondurur. sx/sy: oval icin."""
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        if r < 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * sx * math.cos(2 * math.pi * i / seg), r * sy * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            q = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            q = list(dict.fromkeys(q))
            if len(q) > 2:
                bm.faces.new(q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    R = {"z": Matrix.Identity(4), "x": Matrix.Rotation(math.pi / 2, 4, "Y"), "y": Matrix.Rotation(-math.pi / 2, 4, "X")}[axis]
    bm.transform(Matrix.Translation(p) @ R)
    return _finish(name, bm, m, 0, smooth=True)


def tube(name, pts, r, m, bend=.03, res=8):
    """Koseleri yuvarlatilmis boru (dogal gaz, kalorifer, hortum, kulp)."""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        d1, d2 = (a - b), (c - b)
        k = min(bend, d1.length * .49, d2.length * .49)
        s, e = b + d1.normalized() * k, b + d2.normalized() * k
        out += [s.lerp(b, t).lerp(b.lerp(e, t), t) for t in [i / 7 for i in range(8)]]
    out.append(P[-1])
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(out) - 1)
    for q, v in zip(sp.points, out):
        q.co = (*v, 1)
    sp.use_smooth = True
    o = bpy.data.objects.new(name, cu)
    (_coll[-1] or bpy.context.scene.collection).objects.link(o)
    o.matrix_world = _stack[-1].copy()
    cu.materials.append(M(m) if isinstance(m, str) else m)
    return o


def sweep(name, path, prof, m, closed=False, grain=None, smooth=True):
    """Profili plan duzlemindeki yol boyunca gonyeli surer (kartonpiyer, supurgelik, tac).
    path: [(x,y)], prof: [(d, z)] d = yolun SOLUNA mesafe (oda konturu saat yonu tersiyse icerisi), z mutlak."""
    n = len(path)
    P = [Vector(p) for p in path]
    off = []
    for i in range(n):
        a = P[i - 1] if (closed or i > 0) else None
        c = P[(i + 1) % n] if (closed or i < n - 1) else None
        d1 = (P[i] - a).normalized() if a is not None else (c - P[i]).normalized()
        d2 = (c - P[i]).normalized() if c is not None else d1
        n1, n2 = Vector((-d1.y, d1.x)), Vector((-d2.y, d2.x))
        b = n1 + n2
        off.append(b / max(b.length_squared / 2, 1e-6))
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    ring = [[bm.verts.new((*(P[i] + off[i] * d), z)) for d, z in prof] for i in range(n)]
    s = [0]
    for i in range(n):
        s.append(s[-1] + (P[(i + 1) % n] - P[i]).length)
    t = [0]
    for (a, b), (c, d) in zip(prof, prof[1:]):
        t.append(t[-1] + math.hypot(c - a, d - b))
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(len(prof) - 1):
            f = bm.faces.new([ring[i][k], ring[j][k], ring[j][k + 1], ring[i][k + 1]])
            for l, (u, v) in zip(f.loops, [(t[k], s[i]), (t[k], s[i + 1]), (t[k + 1], s[i + 1]), (t[k + 1], s[i])]):
                l[uvl].uv = (u, v) if grain else (v, u)
    if not closed:
        for r in (ring[0], ring[-1]):
            if len(prof) > 2:
                bm.faces.new(r)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(name, bm, m, 0, smooth=smooth, uv=False)


def rrect(x0, z0, x1, z1, r, seg=8):
    """Kosesi yuvarlak dikdortgen noktalari."""
    pts = []
    for cx, cz, a0 in ((x1 - r, z0 + r, -90), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180)):
        pts += [(cx + r * math.cos(math.radians(a0 + 90 * i / seg)), cz + r * math.sin(math.radians(a0 + 90 * i / seg))) for i in range(seg + 1)]
    return pts


def arch(x0, z0, x1, z1, rise, seg=28):
    """Ustu kemerli sekil (aynalar): z1 tepe noktasi, rise kemer yuksekligi."""
    cx, a = (x0 + x1) / 2, (x1 - x0) / 2
    return [(x0, z0), (x1, z0)] + [(cx + a * math.cos(math.pi * i / seg), z1 - rise + rise * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
