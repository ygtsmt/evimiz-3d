"""Giris holu + koridor + evin butun ic kapilari + celik giris kapisi.

Her sey h (house.json) icindeki oda poligonlari ve kapi p0/p1 degerlerine baglidir; olcu degisince kendini yeniden kurar.
Kapi acilari DOOR_ANGLE sozlugunde (derece, 0 = kapali). Gecici deneme: KAPI_ACI="D_giris=60,D_banyo=0" ortam degiskeni.
"""
import json
import math
import os
import random
import re

import lib as _L
from lib import *
from fixtures import *

DOOR_ANGLE = {
    "D_giris": 0,     # celik kapi kapali
    "D_oda1": 86,
    "D_oda2": 95,
    "D_oda3": 95,
    "D_mutfak": 91,
    "D_salon": 89,
    "D_banyo": 82,    # foto 27: acik, bati duvarina yakin
    "D_wc": 84,
}
for _s in os.environ.get("KAPI_ACI", "").split(","):
    if "=" in _s:
        DOOR_ANGLE[_s.split("=")[0].strip()] = float(_s.split("=")[1])

# ic kapi kanatlari: malzeme, cam tipi, alt bosluk, kol yuksekligi; mil: mentese ekseninin kasa icine gore disari payi (acikken kanat-kasa araligi); gomme: duvar kalinsa kanat kasa icine cekilir
KANAT = {
    "D_oda1": dict(m="kapi_mese_acik", cam="serit"),
    "D_oda2": dict(m="kapi_mese_acik", cam="serit", mil=.022),
    "D_oda3": dict(m="kapi_mese_yipranmis", cam="serit", serit_kenar=True, karsilik_metal=True, kose=.006, mil=.020),
    "D_mutfak": dict(m="kapi_mese_acik", cam="serit", gomme=True, kose=.018),
    "D_salon": dict(m="kapi_mese_salon", cita="kapi_cita_salon", cam="serit"),   # foto 3, 6: digerlerinden acik ve duz
    "D_banyo": dict(m="kapi_mese_bal", cita="kapi_cita_bal", cam="genis", alt=.034, kol=.975, kose=.024),
    "D_wc": dict(m="kapi_wc_kirmizi", cam="genis", alt=.022, kol=.950, cita="kapi_wc_cita"),
}
# esikte hol fayansinin bittigi derinlik (hol yuzunden) ve cita var mi
ESIK = {"D_oda1": ("oda", True), "D_oda3": ("oda", True), "D_oda2": (.036, True), "D_salon": (.105, True),
        "D_mutfak": (None, False), "D_banyo": (.100, False), "D_wc": (.080, False)}

KF = .040    # kasa yuz genisligi (duvara binen); foto 85/47/28: 38 mm
KP = .012    # kasa duvardan cikinti
KR = .015    # kasa dis kose yuvarlakligi (kapi basina "kose")
AD = .020    # kasa ile supurgelik arasindaki alci dolgu
KT = .040    # kanat kalinligi
TG = .135    # hol-mutfak duvari iskelette 18 cm, fotografta ~12.5: gomme kanadin derinligi (T bunun altindaysa etkisiz)


# ------------------------------------------------------------------ malzemeler
def malzemeler():
    kaplama("kapi_mese_acik", "kapi_kaplama_serit.jpg", rough=.40, coat=.60, vernik=.0011, vernik_puruz=.05)
    kaplama("kapi_mese_salon", "kapi_kaplama_salon.jpg", rough=.42, coat=.45, vernik=.0010, vernik_puruz=.07, yedek="#c6965c")
    kaplama("kapi_mese_bal", "kapi_kaplama_banyo.jpg", rough=.32, coat=.65, vernik=.0012, vernik_puruz=.05)
    kaplama("kapi_mese_yipranmis", "kapi_kaplama_yipranmis.jpg", rough=.50, coat=.10, vernik=.0009, vernik_puruz=.24)
    wood_mat("kapi_cita_mese", "oak_veneer_01", "#9a642f", size=1.1, rough=(.25, .40), coat=.3, contrast=.8)
    wood_mat("kapi_cita_bal", "oak_veneer_01", "#b98136", size=1.1, rough=(.25, .40), coat=.35, contrast=.7)
    wood_mat("kapi_cita_salon", "oak_veneer_01", "#b9834a", size=1.1, rough=(.25, .40), coat=.3, contrast=.6)
    wood_mat("kapi_kenar_koyu", "oak_veneer_01", "#94632f", size=.6, rough=(.35, .5), coat=.15, contrast=.7)
    wood_mat("kapi_cam_masif", "oak_veneer_01", "#b98350", size=.45, rough=(.35, .5), contrast=.55)
    mat("kapi_wc_kirmizi", "#86493d", rough=.34, coat=.25, var=.05, bump=.00025, bump_scale=45)
    mat("kapi_wc_cita", "#955a48", rough=.32, coat=.3)
    mat("mentese_eski", "#4a3d28", rough=.45, metal=.75)
    mat("pirinc_kol", "#b89b58", rough=.33, metal=.75, coat=.2)
    mat("kilit_eski", "#8b7750", rough=.42, metal=.85)
    mat("kasa_boya", "#5e3f39", rough=.42, coat=.12, var=.07, bump=.0005, bump_scale=38)
    buzlu_cam("cam_cekic", rough=.34, tint="#e4e9eb", olcek=105)
    buzlu_cam("cam_buzlu", rough=.40, tint="#e2e3df", olcek=150)
    mat("karanlik", "#0b0b0c", rough=.8)
    mat("siyah_oluk", "#0f0c0b", rough=.45)
    mat("vestiyer_bant", "#a9775c", rough=.38)
    mat("vestiyer_beyaz_kenar", "#dedacb", rough=.35)
    mat("koyu_nikel", "#8d8a84", rough=.27, metal=1.0)
    mat("saten_nikel", "#bdb6aa", rough=.26, metal=1.0)
    mat("ppr_beyaz", "#e2e3df", rough=.38)
    mat("derz_acik", "#c9c4ba", rough=.8)
    mat("dolgu_beyaz", "#e2e0da", rough=.75, bump=.0006, bump_scale=160)
    mat("ciplak_metal", "#c9c4b6", rough=.42, metal=.25)
    mat("dolgu_duvar", "#e6e5e1", rough=.8, bump=.0005, bump_scale=180)
    mat("ayak_harci", "#b9b1a8", rough=.85, bump=.0015, bump_scale=140, var=.18)
    mat("siva_krem", "#d9d3bf", rough=.85, bump=.0012, bump_scale=90, var=.05)
    mat("boru_alcisi", "#c9c6bd", rough=.85, bump=.0022, bump_scale=110, var=.16)
    mat("sigorta_krem", "#dbdccb", rough=.36)
    mat("sigorta_beyaz", "#e6e7e8", rough=.35)
    mat("fildisi", "#e5e3d8", rough=.32)
    mat("anahtar_golge", "#6f6c60", rough=.6)
    cekic_boya("celik_kasa_boya", "#332b30", "#5a4e4e")
    kaplama("esik_mermeri", "esik_mermer.jpg", rough=.22, coat=.25, bump=.0001, guc=.2, yedek="#d2cfcc")
    wood_mat("vestiyer_kayin", "cherry_veneer", "#ae794c", size=.85, rot=90, rough=(.30, .45), contrast=.85)
    mat("esik_pirinc", "#c2a86c", rough=.36, metal=.8, bump=.00015, bump_scale=300)
    mat("esik_bej", "#c6b797", rough=.5, bump=.0008, bump_scale=80)
    mat("esik_harc", "#b5ac9d", rough=.75, bump=.0018, bump_scale=70, var=.10)
    mat("vestiyer_krem", "#dbd5b8", rough=.42)
    mat("isik_kapak_opal", "#f1ecdd", rough=.24, coat=.4)
    mat("pas_boru", "#6b5b50", rough=.7, bump=.0008, bump_scale=120, var=.15)
    mat("durbun_cam", "#2e2a12", rough=.06, coat=1.0)
    mat("lastik_fitil", "#141414", rough=.6)
    mat("duvar_izi", "#c9c8c4", rough=.7)
    tile_mat("supurgelik_fayans", tex="floor_beige", tint="#dfdad2", bump=.0004)
    kaplama("celik_ahsap", "celik_kapi_ahsap.jpg", rough=.42, coat=.10, bump=.0010, guc=.35, yedek="#54402f")   # fotograftan duzlestirilmis film
    galvaniz()
    matlastir("kasa_boya", .30)


def kaplama(name, dosya, rough=.35, coat=.2, bump=.0006, guc=.4, yedek="#a87a48", vernik=0.0, vernik_puruz=.10):
    """textures/ icindeki tam boy kapi kaplamasi. UV 0-1 (kanadin tamami). Dosya yoksa mese kaplamaya duser."""
    if name in _L._mats:
        return _L._mats[name]
    if not (TEX / dosya).exists():
        return wood_mat(name, "oak_veneer_01", yedek, size=1.5, rough=(.25, .42), coat=coat, contrast=.8)
    m, nt, b = _L._new(name)
    uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"
    d = _L._img(nt, TEX / dosya, True, uv.outputs[0]); d.extension = "MIRROR"
    nt.links.new(d.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = .16
    if vernik:                                   # firca izli, dikey akmis vernik: parlamalar dusey cizgilere bolunur (foto 85, 29, 28)
        b.inputs["Coat Roughness"].default_value = vernik_puruz
        g = nt.nodes.new("ShaderNodeNewGeometry"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, .16)
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 62; n.inputs["Detail"].default_value = 2.5; n.inputs["Distortion"].default_value = .35
        vb = nt.nodes.new("ShaderNodeBump"); vb.inputs["Distance"].default_value = vernik; vb.inputs["Strength"].default_value = 1
        nt.links.new(g.outputs["Position"], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs["Vector"])
        nt.links.new(n.outputs[0], vb.inputs["Height"]); nt.links.new(vb.outputs[0], b.inputs["Coat Normal"])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Distance"].default_value = bump; bp.inputs["Strength"].default_value = guc
    nt.links.new(d.outputs[0], bw.inputs[0]); nt.links.new(bw.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def matlastir(name, spek):
    """Siyirma acida beyaz parlamayi kisar (yagli boya ipek mat)."""
    b = next(n for n in _L._mats[name].node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Specular IOR Level"].default_value = spek


def buzlu_cam(name, rough=.34, tint="#e4e9eb", olcek=105):
    """Buzlu cam: arkasi yumusak bulanik; cakilli doku yalniz ust yuzey parlamasinda gorunur (foto 28)."""
    if name in _L._mats:
        return _L._mats[name]
    m = glass(name, rough=rough, tint=tint, bump=.0009, bump_scale=olcek)
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Coat Weight"].default_value = 1; b.inputs["Coat Roughness"].default_value = .06
    vo = next(n for n in nt.nodes if n.type == "TEX_VORONOI"); vo.feature = "SMOOTH_F1"; vo.inputs["Smoothness"].default_value = .6
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = .0035; bp.inputs["Strength"].default_value = .8
    nt.links.new(vo.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Coat Normal"])
    return m


def cekic_boya(name, koyu, benek):
    """Cekic desenli (pullu) celik kapi boyasi: koyu kahve zemin, seyrek acik bronz benek, hafif portakal kabugu."""
    if name in _L._mats:
        return _L._mats[name]
    m, nt, b = _L._new(name)
    g = nt.nodes.new("ShaderNodeNewGeometry")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 420; n.inputs["Detail"].default_value = 3
    nt.links.new(g.outputs["Position"], n.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements
    e[0].position, e[0].color = .56, lin(koyu); e[1].position, e[1].color = .74, lin(benek)
    nt.links.new(n.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .52; b.inputs["Specular IOR Level"].default_value = .32
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 260; n2.inputs["Detail"].default_value = 2
    nt.links.new(g.outputs["Position"], n2.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = .0004; bp.inputs["Strength"].default_value = .8
    nt.links.new(n2.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    m["tanim"] = json.dumps(dict(kind="flat", color=koyu, rough=.5, metal=0, coat=0, emit=0))      # gezinti aktarimi icin duz karsilik
    return m


def galvaniz():
    """Ustune siva/boya bulasmis galvaniz boru: yatayda uzayan lekeler."""
    if "boru_galvaniz" in _L._mats:
        return _L._mats["boru_galvaniz"]
    m, nt, b = _L._new("boru_galvaniz")
    g = nt.nodes.new("ShaderNodeNewGeometry"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (5, 7, 30)
    nt.links.new(g.outputs["Position"], mp.inputs[0])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 7; n.inputs["Roughness"].default_value = .62; n.inputs["Distortion"].default_value = 1.2
    nt.links.new(mp.outputs[0], n.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    e = cr.color_ramp.elements
    e[0].position, e[0].color = .36, lin("#7a838a"); e[1].position, e[1].color = .66, lin("#c0c4c7")
    k = cr.color_ramp.elements.new(.50); k.color = lin("#9aa2a8")
    nt.links.new(n.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .5; b.inputs["Metallic"].default_value = .15
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = .002; bp.inputs["Strength"].default_value = .7
    nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


# ------------------------------------------------------------------ yardimcilar
def oda(h, i):
    return next(r for r in h["rooms"] if r["id"] == i)


def kapi(h, i):
    return next(d for d in h["doors"] if d["id"] == i)


def ipucu(h, room, bas):
    """fixtures_hint icinden adi 'bas' ile baslayan kayit."""
    return next((f for f in h.get("fixtures_hint", []) if f["room"] == room and f["drop_or_note"].startswith(bas)), None)


def supur(name, path, prof, m, closed=False):
    """XZ duzleminde (duvara paralel) yol boyunca gonyeli profil. prof: [(d, y)] kapali kesit; d yolun soluna, y yerel y."""
    with tilt("X", 90):
        return sweep(name, path, [(d, -y) for d, y in prof] + [(prof[0][0], -prof[0][1])], m, closed, grain="x")


def yuvarla(pts, rr, n=5):
    """Kapali kesitin secilen koselerini yuvarlatir. rr: {indis: yaricap}."""
    out = []
    for i, p in enumerate(pts):
        r = rr.get(i, 0)
        if not r:
            out.append(p); continue
        a, c = Vector(pts[i - 1]), Vector(pts[(i + 1) % len(pts)]); b = Vector(p)
        s, e = b + (a - b).normalized() * r, b + (c - b).normalized() * r
        out += [tuple(s.lerp(b, t).lerp(b.lerp(e, t), t)) for t in [k / n for k in range(n + 1)]]
    return out


def cubuk(name, pts, rad, m, n=10, res=6, yassi=None):
    """Kalinligi degisen yumusak egri (kulp, aski kancasi). pts: kontrol noktalari, rad: her noktada yaricap."""
    P = [Vector(p) for p in pts]
    if isinstance(rad, (int, float)):
        rad = [rad] * len(P)
    Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    pt, rr = [], []
    for i in range(1, len(Q) - 2):
        for k in range(n):
            t = k / n
            pt.append(.5 * (2 * Q[i] + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
            rr.append(rad[i - 1] * (1 - t) + rad[i] * t)
    pt.append(P[-1]); rr.append(rad[-1])
    # yuvarlak uclar
    for end in (0, -1):
        d = (pt[0] - pt[1]).normalized() if end == 0 else (pt[-1] - pt[-2]).normalized()
        r = rr[end]
        add = [(pt[end] + d * r * f, r * math.sqrt(max(0, 1 - f * f))) for f in (.4, .7, .9, .99)]
        if end == 0:
            pt = [a[0] for a in add[::-1]] + pt; rr = [a[1] for a in add[::-1]] + rr
        else:
            pt += [a[0] for a in add]; rr += [a[1] for a in add]
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1.0; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pt) - 1)
    for q, v, r in zip(sp.points, pt, rr):
        q.co = (*v, 1); q.radius = r
    sp.use_smooth = True
    o = bpy.data.objects.new(name, cu); _L._coll[-1].objects.link(o); o.matrix_world = _L._stack[-1].copy()
    cu.materials.append(M(m) if isinstance(m, str) else m)
    return o


def ofset(pts, d):
    """Kapali cokgeni iceri (d>0) / disari kaydirir; cokgen saat yonu tersi olmali."""
    n = len(pts); out = []
    for i in range(n):
        a, b, c = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        d1, d2 = (b - a).normalized(), (c - b).normalized()
        n1, n2 = Vector((-d1.y, d1.x)), Vector((-d2.y, d2.x)); s = n1 + n2
        k = s / max(s.length_squared / 2, .25)
        out.append(tuple(b + k * d))
    return out


def temizle(pts):
    out = []
    for p in pts:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 1e-4:
            out.append(tuple(p))
    if math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < 1e-4:
        out.pop()
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(out, out[1:] + out[:1]))
    return out if a > 0 else out[::-1]


def yay(x0, x1, z, k, n=26):
    """x0..x1 arasi, uclari z'de, ortasi z+k olan daire yayi."""
    c = (x1 - x0) / 2; R = (c * c + k * k) / (2 * abs(k)); s = 1 if k > 0 else -1; zc = z + k - s * R; a = math.asin(c / R)
    return [((x0 + x1) / 2 + R * math.sin(-a + 2 * a * i / n), zc + s * R * math.cos(-a + 2 * a * i / n)) for i in range(n + 1)]


def egri(pts, n=6):
    """Noktalardan gecen yumusak egri (2B)."""
    p = [pts[0]] + list(pts) + [pts[-1]]; o = []
    for i in range(1, len(p) - 2):
        for k in range(n):
            t = k / n
            o.append(tuple(.5 * (2 * p[i][j] + (p[i + 1][j] - p[i - 1][j]) * t + (2 * p[i - 1][j] - 5 * p[i][j] + 4 * p[i + 1][j] - p[i + 2][j]) * t * t
                                 + (3 * p[i][j] - p[i - 1][j] - 3 * p[i + 1][j] + p[i + 2][j]) * t ** 3) for j in (0, 1)))
    return o + [pts[-1]]


def uv_yaz(o, f):
    """Yerel koordinattan UV: f(co) -> (u, v)."""
    me = o.data; uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for l in me.loops:
        uv.data[l.index].uv = f(me.vertices[l.vertex_index].co)
    return o


def yer_parcasi(name, pts, m, off=(0, 0), grain=None, z=0.0):
    """Kapi altindaki zemin; oda zeminiyle ayni UV (dunya koordinati) -> derzler devam eder."""
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
    pts = pts if a > 0 else pts[::-1]
    me = bpy.data.meshes.new(name); me.from_pydata([(x, y, z) for x, y in pts], [], [tuple(range(len(pts)))])
    uv = me.uv_layers.new(name="UVMap")
    for l in me.loops:
        x, y = pts[l.vertex_index]; x -= off[0]; y -= off[1]
        uv.data[l.index].uv = (y, x) if grain == "x" else (x, y)
    me.materials.append(M(m)); o = bpy.data.objects.new(name, me); _L._coll[-1].objects.link(o)
    return o


def kasa_dis(w, H, r, n=9):
    """Kasa dis hatti (-X ayagindan +X ayagina), ust koseler yuvarlak. Donus: [(x, z, nx, nz)], koseler dahil; ayaklar haric."""
    out = []
    for cx, a0, a1 in ((-KF + r, 180, 90), (w + KF - r, 90, 0)):
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n); out.append((cx + r * math.cos(a), H + KF - r + r * math.sin(a), math.cos(a), math.sin(a)))
    return out


def kasa_cerceve(name, w, H, ay, prof, m, r=KR):
    """Kasa profilini kapi boslugu cevresinde surer. prof: [(d, y)] d<0 duvara binen yuz, d>0 dayama. Ic kose gonyeli, dis kose yuvarlak."""
    n = 9; dis = kasa_dis(w, H, r, n)
    st = [((0, ay), (-1, 0), (1, 0))]                                     # (ic nokta, d<0 icin birim yon, d>0 icin yon)
    for i, (x, z, _, _) in enumerate(dis):
        ic = (0, H) if i <= n else (w, H); g = (1, -1) if i <= n else (-1, -1)
        st.append((ic, ((x - ic[0]) / KF, (z - ic[1]) / KF), g))
    st.append(((w, ay), (1, 0), (-1, 0)))
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); R = []
    for (px, pz), dn, dp in st:
        R.append([bm.verts.new((px + (dn[0] * -d if d < 0 else dp[0] * d), y, pz + (dn[1] * -d if d < 0 else dp[1] * d))) for d, y in prof])
    k = len(prof); t = [0]
    for a, b in zip(prof, prof[1:] + prof[:1]):
        t.append(t[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    u = [0]
    for a, b in zip(R, R[1:]):
        u.append(u[-1] + (a[0].co - b[0].co).length)
    for i in range(len(R) - 1):
        for j in range(k):
            q = (j + 1) % k
            f = bm.faces.new([R[i][j], R[i + 1][j], R[i + 1][q], R[i][q]])
            for l, c in zip(f.loops, ((t[j], u[i]), (t[j], u[i + 1]), (t[j + 1], u[i + 1]), (t[j + 1], u[i]))):
                l[uvl].uv = c
    bm.faces.new(R[0]); bm.faces.new(R[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _L._finish(name, bm, m, 0, smooth=True, uv=False)


def tasma(name, w, H, m, y=.0007, seed=0, r=KR):
    """Elde boyanmis kasanin duvara tasan duzensiz boya kenari ve ustune yer yer bulasmis beyaz alci (foto 100, 103, 85)."""
    rng = random.Random(seed); D = kasa_dis(w, H, r, 6); yol = []
    P = [(-KF, .078, -1, 0)] + D + [(w + KF, .078, 1, 0)]
    for a, b in zip(P, P[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / .0045))
        yol += [tuple(a[j] + (b[j] - a[j]) * i / n for j in range(4)) for i in range(n)]
    yol.append(P[-1])
    V, F, A, G = [], [], [], []; e = .003; dalga = 0; yn = 1 if y > 0 else -1
    for i, (x, z, nx, nz) in enumerate(yol):
        if i % 7 == 0:
            dalga = rng.uniform(.0005, .0032) if rng.random() < .85 else rng.uniform(.003, .0060)
        e += (dalga + rng.uniform(-.0024, .0024) - e) * .6; e = max(.0002, e)
        V += [(x - nx * .003, y, z - nz * .003), (x + nx * e, y, z + nz * e)]
        h = max(0, .0034 * math.sin(i * .11 + seed) + .0030 * math.sin(i * .29 + 2.1 * seed) + rng.uniform(-.0022, .0022) - .0012)   # alci sirti
        A += [(x + nx * (e + .0003), y - yn * .0004, z + nz * (e + .0003)), (x + nx * (e + .0012 + h * .3), y + yn * (.0002 + h * .30), z + nz * (e + .0012 + h * .3)), (x + nx * (e + .003 + h * 1.6), y - yn * .0004, z + nz * (e + .003 + h * 1.6))]
        if i:
            k = 2 * i; F.append((k - 2, k - 1, k + 1, k)); k = 3 * i; G += [(k - 3, k - 2, k + 1, k), (k - 2, k - 1, k + 2, k + 1)]
    for nm, v, f, mm in ((name, V, F, m), (name + "_alci", A, G, "dolgu_duvar")):
        me = bpy.data.meshes.new(nm); me.from_pydata(v, [], f); me.materials.append(M(mm))
        for q in me.polygons:
            q.use_smooth = nm != name
        o = bpy.data.objects.new(nm, me); _L._coll[-1].objects.link(o); o.matrix_world = _L._stack[-1].copy()


def kapi_eksen(h, d):
    """Kapinin yerel ekseni: +Y hole dogru, X duvar boyunca 0..w. Donus: ox, oy, rot, w, T, k (mentese yonu), dunya()"""
    a, b = d["between"]; ic, dis = (b, a) if a == "disari" else (a, b)
    p0, p1 = Vector(d["p0"]), Vector(d["p1"])
    P = oda(h, ic)["polygon"]; c = Vector((sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)))
    yatay = abs(p0.y - p1.y) < abs(p0.x - p1.x)
    n = Vector((0, 1 if c.y > p0.y else -1)) if yatay else Vector((1 if c.x > p0.x else -1, 0))
    X = Vector((n.y, -n.x))
    o, e = sorted((p0, p1), key=lambda p: p.dot(X)); w = (e - o).length
    if dis == "disari":
        T = h["exterior_wall"]
    else:
        Q = oda(h, dis)["polygon"]; T = 9
        for q, r in zip(Q, Q[1:] + Q[:1]):
            q, r = Vector(q), Vector(r)
            if abs((r - q).dot(n)) > 1e-3:
                continue
            u0, u1 = sorted((q.dot(X), r.dot(X))); t = (o - q).dot(n)
            if t > .02 and min(u1, e.dot(X)) - max(u0, o.dot(X)) > .3:
                T = min(T, t)
    s, ax = re.search(r"([+-])([XY])", d["hinge"]).groups()
    v = X["XY".index(ax)] * (1 if s == "+" else -1)
    return o.x, o.y, math.degrees(math.atan2(X.y, X.x)), w, T, (-1 if v > 0 else 1), lambda x, y: tuple(o + X * x + n * y)


# ------------------------------------------------------------------ kapi parcalari
def kol_takimi(name, x, z, y, g, yon, m="pirinc_kol"):
    """Uzun aynali kapi kolu. y: kanat yuzu, g: disa yon (+1/-1), yon: kolun uzandigi taraf."""
    plate(name + "_ayna", rrect(x - .0195, z - .134, x + .0195, z + .084, .013), y, y + g * .0032, m, .0012, 3)
    for dz in (-.120, .070):
        lathe(name + f"_vida{dz}", [(.0042, 0), (.0040, .0008), (.0025, .0016), (0, .0019)], m, (x, y + g * .0032, z + dz), "y", 20) if g > 0 else \
            cyl(name + f"_vida{dz}", (x, y + g * .003, z + dz), .0038, g * .0013, m, "y", 20, .0005)
    cyl(name + "_gobek", (x, y + g * .003, z), .0125, g * .007, m, "y", 40, .002)
    cyl(name + "_mil", (x, y + g * .008, z), .0082, g * .034, m, "y", 32, .0005)
    yy = y + g * .046
    cubuk(name + "_kol", [(x - yon * .004, yy - g * .004, z), (x + yon * .014, yy + g * .003, z - .0015), (x + yon * .045, yy + g * .004, z - .0045), (x + yon * .080, yy + g * .001, z - .003), (x + yon * .110, yy - g * .005, z + .002)],
          [.0092, .0088, .0080, .0078, .0072], m)
    plate(name + "_anahtar", rrect(x - .0036, z - .101, x + .0036, z - .079, .0035), y + g * .0033, y + g * .0036, "karanlik", 0)
    cyl(name + "_anahtar2", (x, y + g * .0033, z - .083), .0048, g * .0003, "karanlik", "y", 24, 0)


def cam_cita(name, x0, z0, x1, z1, y, g, m):
    """Cam cevresi gonyeli profil cita (24 mm)."""
    p = yuvarla([(0, y - g * .001), (0, y + g * .0075), (.0045, y + g * .0105), (.0125, y + g * .0095), (.0235, y - g * .001), (.0235, y - g * (KT / 2 - .0022)), (.012, y - g * (KT / 2 - .0022)), (.012, y - g * .001)],
                {1: .0025, 2: .002, 3: .003, 4: .0015}, 4)
    return supur(name, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], p, m, True)


def kanat(name, w, h, k, m, cam="serit", kol=.945, z0=.01, cita=None, serit_kenar=False, oy=.0045, **_):
    """Ic kapi kanadi. Yerel: mentese ekseni (0,0); s menteseden uzaga (x = k*s), y oy (oda yuzu) .. +KT (hol yuzu). z=0 kanat alti."""
    X = lambda s: k * s
    s0, s1, ya, yb = .0035, .0035 + w, oy, oy + KT
    cita = cita or "kapi_cita_mese"
    if cam == "serit":
        gx = (s1 - .338, s1 - .108, 1.066 - z0, 1.874 - z0)
    else:
        gx = (s0 + .098, s1 - .098, 1.482 - z0, 1.868 - z0)
    a, b, c, d = gx; a, b = sorted((X(a), X(b)))
    e0, e1 = sorted((X(s0 + .006), X(s1 - .006)))
    hol = [(a + .012, c + .012), (b - .012, c + .012), (b - .012, d - .012), (a + .012, d - .012)]
    govde = plate(name + "_govde", [(e0, 0), (e1, 0), (e1, h), (e0, h)], ya, yb, m, .0012, holes=[hol])
    uf = (1, 1) if m == "kapi_mese_bal" else (1 / .80, 1 / 1.98); du = 0 if m == "kapi_mese_bal" else (sum(map(ord, name)) * .137) % 1
    uv_yaz(govde, lambda c: (((k * c.x - s0) / (w if uf[0] == 1 else 1)) * uf[0] + du, c.y / (h if uf[1] == 1 else 1) * uf[1]))
    # kenar masifleri
    km = m if m == "kapi_wc_kirmizi" else "kapi_cam_masif"; kk = m if m == "kapi_wc_kirmizi" else "kapi_kenar_koyu"
    box(name + "_kenar_mentese", X(s0), ya, 0, X(s0 + .006), yb, h, km, .0012)
    box(name + "_kenar_kilit", X(s1 - .006), ya, 0, X(s1), yb, h, kk, .0012)
    if serit_kenar:
        box(name + "_kenar_yuz", X(s0 + .002), yb - .001, .002, X(s0 + .026), yb + .0011, h - .06, km, .0004)
    # cam + citalar
    box(name + "_cam", a + .013, (ya + yb) / 2 - .002, c + .013, b - .013, (ya + yb) / 2 + .002, d - .013, "cam_buzlu" if cam == "serit" else "cam_cekic", 0)
    cam_cita(name + "_cita_oda", a, c, b, d, ya, -1, cita)
    cam_cita(name + "_cita_hol", a, c, b, d, yb, 1, cita)
    # kilit + kol
    hz = kol - z0; hx = X(s1 - .044)
    kol_takimi(name + "_kol_oda", hx, hz, ya, -1, -k)
    kol_takimi(name + "_kol_hol", hx, hz, yb, 1, -k)
    ym = (ya + yb) / 2
    box(name + "_kilit_alin", X(s1 - .0002), ym - .009, hz - .125, X(s1 + .0010), ym + .009, hz + .075, "kilit_eski", .0003)
    box(name + "_kilit_dil", X(s1), ym - .006, hz - .011, X(s1 + .009), ym + .006, hz + .011, "kilit_eski", .002)
    box(name + "_kilit_surgu", X(s1), ym - .005, hz - .098, X(s1 + .0016), ym + .005, hz - .072, "kilit_eski", .0005)
    # menteseler (mil ekseni 0,0)
    for i, z in enumerate((.235, h - .235)):
        cyl(f"{name}_mentese{i}_mil", (0, 0, z - .045), .0062, .090, "mentese_eski", "z", 24, .0006)
        for zz in (z - .015, z + .015):
            cyl(f"{name}_mentese{i}_bogum{zz:.3f}", (0, 0, zz - .0006), .0065, .0012, "karanlik", "z", 24, 0)
        for zz, dz in ((z + .045, .006), (z - .051, .006)):
            cyl(f"{name}_mentese{i}_uc{zz:.3f}", (0, 0, zz), .0045, dz, "mentese_eski", "z", 20, .002)
        box(f"{name}_mentese{i}_yaprak", X(s0 - .0012), .0025, z - .045, X(s0 + .0002), ya + .031, z + .045, "mentese_eski", .0004)
        for q in (-.03, 0, .03):
            cyl(f"{name}_mentese{i}_vida{q}", (X(s0 - .0011), ya + .020 + (.005 if q == 0 else 0), z + q), .0032, -k * .0006, "steel", "x", 16, .0002)


def ic_kapi(h, i):
    d = kapi(h, i); ox, oy, rot, w, T, k, dunya = kapi_eksen(h, d); H = d["height"]; A = KANAT[i]
    ml = A.get("mil", .0125); ge = max(0, T - TG) if A.get("gomme") else 0; ge = ge if ge > .01 else 0; TK = T - ge               # kanadin oturdugu derinlik
    pay, dy = (.007, .017) if ge else (0, .009)      # gomme kanatta mentese payi, dayama kalinligi
    ad = "Kapi_" + i[2:].capitalize()
    with group(ad):
        with group(ad + "_Kasa"), at(ox, oy, rot):
            yr = -(T + KP)                       # oda tarafi yuz
            ys = -(TK - KT + .008) + .0012       # dayama sonu
            prof = yuvarla([(-KF, -.002), (-KF, KP), (dy, KP), (dy, ys), (.004, ys), (.004, yr), (-KF, yr), (-KF, -T + .002), (-.002, -T + .002), (-.002, -.002)],
                           {1: .004, 2: .0045, 3: .0015, 5: .003, 6: .004}, 5)
            ay = .009                             # kasa dosemeden sonra kesilmis: ayaklar harcla doldurulmus
            kasa_cerceve(ad + "_Kasa_cerceve", w, H, ay, prof, "kasa_boya", A.get("kose", KR))
            rng = random.Random(sum(map(ord, i)))
            for tag, xa, xb in (("sol", -KF, .004), ("sag", w - .004, w + KF)):
                yn = lambda v: [(xa + (xb - xa) * n / 7, v + rng.uniform(-.0045, .0010)) for n in range(8)]
                on = yn(KP - .001); ar = [(xx, -T - KP + .001 - (yy - KP + .001)) for xx, yy in yn(KP - .001)]
                prism(f"{ad}_Kasa_ayak_{tag}", ar + on[::-1], .0003, ay + .0006, "ayak_harci", .001, 1, grain=None)
            for tag, x0_, yn_ in (("sol", -KF, -1), ("sag", w + KF, 1)):      # supurgelik ile kasa arasi elle doldurulmus alci (foto 100, 103, 111)
                h_ = rng.uniform(.082, .115); g_ = AD - .0015
                P_ = [(x0_ - yn_ * .003, .0006), (x0_ + yn_ * g_, .0006)] + [(x0_ + yn_ * (g_ * (1 - .75 * t ** 2.2) + rng.uniform(-.0022, .0012)), h_ * t) for t in (.15, .3, .45, .6, .75, .88)] + [(x0_ - yn_ * .003, h_)]
                plate(f"{ad}_Kasa_alci_{tag}", temizle(P_), .0003, .0088, "dolgu_duvar", .0025, 2, grain=None)
            for s, (y, tag) in enumerate(((.0011, "hol"), (-T - .0011, "oda"))):
                sd = sum(map(ord, i)) + s
                tasma(f"{ad}_boya_{tag}", w, H, "kasa_boya", y, sd, A.get("kose", KR))
            # kilit karsiligi (serbest taraf) ve mentese yapraklari
            kz = A.get("kol", .945); fx = w if k == 1 else 0; f = -k
            box(ad + "_karsilik", fx + f * .0038, -(TK + .008) + .009, kz - .11, fx + f * .0048, -(TK + .008) + .031, kz + .05, "kasa_boya", .0003)
            if A.get("karsilik_metal"):          # boyali levhanin dil hizasi ciplak metal, ustunde boyasi dokulmus vida yuvasi (foto 100, 99)
                box(ad + "_karsilik_parlak", fx + f * .0046, -(TK + .008) + .012, kz - .030, fx + f * .0058, -(TK + .008) + .025, kz + .020, "ciplak_metal", .0003)
                cyl(ad + "_karsilik_yuva", (fx + f * .0041, -(TK + .008) + .020, kz + .115), .0065, f * .0010, "karanlik", "x", 20, 0)
            else:
                box(ad + "_karsilik_dil", fx + f * .0047, -(TK + .008) + .013, kz - .013, fx + f * .0058, -(TK + .008) + .027, kz + .013, "karanlik", 0)
                box(ad + "_karsilik_surgu", fx + f * .0047, -(TK + .008) + .014, kz - .100, fx + f * .0058, -(TK + .008) + .026, kz - .070, "karanlik", 0)
            mx = 0 if k == 1 else w
            z0 = A.get("alt", .010); lh = H - .004 - .003 - z0; lw = w - .012 - 2 * pay
            for n, z in enumerate((z0 + .235, z0 + lh - .235)):
                box(f"{ad}_kasa_mentese{n}", mx + k * .0038, -(TK + ml - .003), z - .045, mx + k * .0050, -(TK + .008) + .030, z + .045, "mentese_eski", .0004)
        with group(ad + "_Kanat"), at(ox, oy, rot):
            with at(mx + k * (.0035 + pay), -(TK + ml), -k * DOOR_ANGLE.get(i, 85), z0):
                kanat(ad + "_Kanat", lw, lh, k, z0=z0, oy=ml - .008, **A)
        # esik: hol fayansi -> cita -> oda zemini
        bd, cita = ESIK[i]
        bd = {"oda": T - .012, None: T}.get(bd, bd)
        r0, r1 = oda(h, d["between"][0]), oda(h, d["between"][1])
        with group(ad + "_Esik"):
            q = lambda y0, y1: [dunya(0, y0), dunya(w, y0), dunya(w, y1), dunya(0, y1)]
            yer_parcasi(ad + "_esik_hol", q(0, -bd), r0["floor_mat"], r0.get("floor_off", (0, 0)), r0.get("floor_grain"))
            if bd < T - .001:
                yer_parcasi(ad + "_esik_oda", q(-bd, -T), r1["floor_mat"], r1.get("floor_off", (0, 0)), r1.get("floor_grain"))
            if cita:
                e = .004 if bd > T - KT else .009
                with at(ox, oy, rot):
                    p = [(-.0155, .0003), (-.0155, .0013), (-.0125, .0034), (-.007, .0052), (0, .0058), (.007, .0052), (.0125, .0034), (.0155, .0013), (.0155, .0003)]
                    bm = bmesh.new()
                    R = [[bm.verts.new((x, -bd + a, b)) for a, b in p] for x in (e + .001, w - e - .001)]
                    for j in range(len(p)):
                        n = (j + 1) % len(p); bm.faces.new([R[0][j], R[1][j], R[1][n], R[0][n]])
                    bm.faces.new(R[0]); bm.faces.new(R[1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                    _L._finish(ad + "_esik_cita", bm, "esik_pirinc", 0, smooth=True)
                    for x in (.09, w / 2, w - .09):
                        cyl(f"{ad}_esik_vida{x:.2f}", (x, -bd, .0053), .0034, .0009, "steel", "z", 16, .0003)


# ------------------------------------------------------------------ celik kapi
def celik_kapi(h, i="D_giris"):
    d = kapi(h, i); ox, oy, rot, w, T, k, dunya = kapi_eksen(h, d); H = d["height"]
    ad = "Kapi_Giris_Celik"; MR = .028
    lk = .058                                      # kanat kalinligi
    with group(ad):
        with group(ad + "_Kasa"), at(ox, oy, rot):
            # d: acikliga dogru; y>0 hol
            prof = yuvarla([(-.047, -.002), (-.047, .011), (.013, .011), (.013, -lk), (.034, -lk - .002), (.034, -lk - .022), (.026, -lk - .022), (.026, -lk - .050), (.012, -lk - .056),
                            (.012, -T - .016), (-.080, -T - .016), (-.080, -T + .002), (-.002, -T + .002), (-.002, -.002)],
                           {1: .003, 2: .003, 4: .002, 5: .002, 7: .002, 9: .003, 10: .003}, 3)
            supur(ad + "_Kasa_cerceve", [(w, 0), (w, H), (0, H), (0, 0)], prof, "celik_kasa_boya")
            supur(ad + "_Kasa_fitil", [(w - .0335, MR), (w - .0335, H - .0335), (.0335, H - .0335), (.0335, MR)], [(-.010, -lk + .0045), (-.004, -lk + .0055), (0, -lk + .0035), (-.001, -lk - .003), (-.010, -lk - .003)], "lastik_fitil")
            # emniyet kolu (acik durumda duvara katlanmis)
            zg = 1.590
            fx = w + .017 if k == 1 else -.017; f = 1 if k == 1 else -1
            plate(ad + "_emniyet_taban", rrect(fx - .011, zg - .030, fx + .011, zg + .030, .004), .011, .0135, "saten_nikel", .0006)
            box(ad + "_emniyet_govde", fx - .006, .0135, zg - .017, fx + .006, .026, zg + .017, "saten_nikel", .003, 3)
            for zz in (-.022, .022):
                cyl(f"{ad}_emniyet_vida{zz}", (fx, .013, zg + zz), .0035, .0015, "steel", "y", 16, .0004)
            tube(ad + "_emniyet_halka", [(fx, .021, zg + .008), (fx + f * .075, .017, zg + .008), (fx + f * .083, .017, zg), (fx + f * .075, .017, zg - .008), (fx, .021, zg - .008)], .0028, "saten_nikel", bend=.007)
        with group(ad + "_Esik"), at(ox, oy, rot):
            # mermer esik
            o = prism(ad + "_esik_mermer", [(.001, -.0095), (w - .001, -.0095), (w - .001, -T - .018), (.001, -T - .018)], .0005, MR, "esik_mermeri", .0025, 3, grain=None)
            uv_yaz(o, lambda c: (min(1, max(0, c.x / w)), min(1, max(0, (c.y + T + .018) / (T + .009)))))
            prism(ad + "_esik_harc", [(-.052, -.001), (.001, -.001), (.001, -.0090), (w - .001, -.0090), (w - .001, -.001), (w + .052, -.001), *[(w + .052 - (w + .104) * i / 40, .0125 + .0035 * math.sin(i * .9) * math.sin(i * .37 + 1) + .0012 * math.sin(i * 2.3)) for i in range(41)]], .0005, MR - .0006, "esik_harc", .0035, 3, grain=None)
            for n_, (a_, b_) in enumerate(((-.0505, .010), (w - .010, w + .0505))):      # kasa ayaklarinin altinda beyaz alci takoz
                prism(f"{ad}_esik_alci{n_}", [(a_, .0005), (b_, .0005), (b_ - .003, .0175), (a_ + .004, .0190)], .0006, MR + .0002, "siva_krem", .003, 2, grain=None)
            box(ad + "_esik_burun", .002, -T - .034, -.0005, w - .002, -T - .0185, MR - .007, "esik_bej", .004, 3)
            # kasa ile yan duvar arasindaki kaba siva
            yan = min(abs(p[0] - (kapi(h, i)["p0"][0])) for p in oda(h, "hol")["polygon"])
            if .05 < yan < .12:
                xs = (-yan + .0005, -.046) if dunya(0, 0)[0] < dunya(w, 0)[0] else (w + .046, w + yan - .0005)
                box(ad + "_kaba_siva", xs[0], -.001, MR, xs[1], .0035, H + .055, "siva_krem", .0008)
        # kanat: mentese ekseni hol yuzunde
        with group(ad + "_Kanat"), at(ox, oy, rot):
            mx = 0 if k == 1 else w
            with at(mx + k * .013, .016, k * DOOR_ANGLE.get(i, 0), MR + .008):
                celik_kanat(ad + "_Kanat", w - .026 - .006, H - .013 - .003 - MR - .008, k, lk, MR + .008)
            for n, z in enumerate((.42, 1.497, 1.845)):
                cyl(f"{ad}_mentese{n}", (mx + k * .010, .0145, z - .034), .0085, .068, "celik_kasa_boya", "z", 24, .0015)
                cyl(f"{ad}_mentese{n}_ara", (mx + k * .010, .0145, z - .001), .0087, .002, "karanlik", "z", 24, 0)


def celik_kanat(name, w, h, k, t, z0):
    """Celik kapi kanadi. s menteseden uzaga (x=k*s, s: .003..), y: -.0052 (hol yuzu) .. -.008-t (dis yuz)."""
    X = lambda s: k * (s + .003); S = w / .900
    yi, yo = -.0052, -.008 - t                      # ic yuz kasa yuzuyle ayni duzlemde (foto 87, 71)
    box(name + "_govde", X(0), yi - .003, 0, X(w), yo + .003, h, "celik_kasa_boya", .002)
    # ic yuz: duz film kapli levha
    a, b = sorted((X(.0015), X(w - .0015)))
    o = plate(name + "_ic_yuz", [(a, .012), (b, .012), (b, h - .0015), (a, h - .0015)], yi - .0032, yi, "celik_ahsap", .001)
    uv_yaz(o, lambda c: (1 - (c.x - a) / (b - a), 1 - c.y / h))
    # dis yuz: oluklu
    q = lambda P: temizle([(X(x / 1000 * S), z / 1000 / 1.945 * h) for x, z in P])
    T1 = egri([(143, 1730), (190, 1742), (240, 1765), (300, 1802), (350, 1828), (400, 1841), (445, 1843), (500, 1838), (560, 1818), (620, 1785), (680, 1752), (752, 1730)])
    T2 = egri([(240, 1657), (300, 1682), (340, 1708), (390, 1732), (445, 1741), (500, 1735), (560, 1708), (600, 1682), (650, 1657)])
    A = q(T1 + [(752, 990)] + yay(290, 612, 990, 102)[::-1] + [(145, 990)])
    A2 = q(T2 + yay(245, 652, 1115, 80)[::-1])
    B = q([(147, 845)] + yay(287, 612, 845, -105) + [(752, 845), (752, 103), (147, 103)])
    B2 = q(yay(247, 653, 723, -85) + [(653, 200), (247, 200)])
    g = .0042
    a, b = sorted((X(.012), X(w - .012)))
    parts = [("dis_ana", [(a, .020), (b, .020), (b, h - .010), (a, h - .010)], [ofset(A, -g), ofset(B, -g)]),
             ("dis_ust_cerceve", ofset(A, g), [ofset(A2, -g)]), ("dis_ust_gobek", ofset(A2, g), []),
             ("dis_alt_cerceve", ofset(B, g), [ofset(B2, -g)]), ("dis_alt_gobek", ofset(B2, g), [])]
    for n, P, H in parts:
        o = plate(f"{name}_{n}", P, yo, yo + .0032, "celik_ahsap", .0008, holes=H)
        uv_yaz(o, lambda c: ((c.x - X(0)) / (X(w) - X(0)), c.y / h))
    box(name + "_oluk_dibi", X(.03), yo + .0024, .03, X(w - .03), yo + .0031, h - .03, "siyah_oluk", 0)
    # --- ic donanim
    zz = lambda z: z - z0
    px = X(w * .497)
    lathe(name + "_durbun_ic", [(.0150, 0), (.0150, .0025), (.0125, .0042), (.0095, .0042), (.0088, .0030), (.0060, .0030)], "saten_nikel", (px, yi, zz(1.508)), "y", 40)
    cyl(name + "_durbun_ic_cam", (px, yi, zz(1.508)), .0062, .0032, "karanlik", "y", 24, .0005)
    for s in (.363, .512):
        lathe(f"{name}_civata{s}", [(.0085, 0), (.0085, .0015), (.0065, .0035), (.0060, .0070), (.0035, .0092), (0, .0098)], "saten_nikel", (X(s), yi, zz(.970)), "y", 28)
    lx = X(w - .046)
    for z, tag in ((1.399, "ust"), (.895, "alt")):
        lathe(f"{name}_kilit_{tag}_ic", [(.0370, 0), (.0370, .0030), (.0350, .0070), (.0290, .0082), (.0275, .0035), (.0190, .0035), (.0182, .0070), (0, .0070)], "saten_nikel", (lx, yi, zz(z)), "y", 56)
        cyl(f"{name}_kilit_{tag}_ic_barel", (lx, yi + .0065, zz(z) + .002), .0088, .0055, "saten_nikel", "y", 28, .0008)
        box(f"{name}_kilit_{tag}_ic_yarik", lx - .0009, yi + .0118, zz(z) - .003, lx + .0009, yi + .0123, zz(z) + .007, "karanlik", 0)
    # kol
    kz = zz(.990)
    lathe(name + "_kol_rozet", [(.0235, 0), (.0235, .003), (.0205, .0065), (.0130, .0075), (.0115, .0110), (0, .0110)], "saten_nikel", (lx, yi, kz), "y", 44)
    cyl(name + "_kol_mil", (lx, yi + .010, kz), .0085, .036, "saten_nikel", "y", 28, .001)
    cubuk(name + "_kol", [(lx + k * .008, yi + .046, kz), (lx - k * .014, yi + .049, kz + .001), (lx - k * .050, yi + .049, kz), (lx - k * .090, yi + .045, kz - .002)], [.0092, .0102, .0088, .0074], "saten_nikel")
    for q in range(5):
        cyl(f"{name}_kol_yiv{q}", (lx - k * (.050 + .007 * q), yi + .0485, kz), .0093 - .0002 * q, -k * .0016, "koyu_nikel", "x", 28, .0004)
    # emniyet karsiligi (topuzlu levha)
    ex = X(w - .016)
    plate(name + "_emniyet_levha", rrect(ex - .010, zz(1.590) - .030, ex + .010, zz(1.590) + .030, .005), yi, yi + .0022, "saten_nikel", .0006)
    cubuk(name + "_emniyet_kol", [(ex, yi + .001, zz(1.590)), (ex, yi + .016, zz(1.590)), (ex + k * .014, yi + .026, zz(1.590))], [.0035, .0035, .0042], "saten_nikel")
    # --- dis donanim
    ox = X(.455 * S); oz = 1.465 / 1.945 * h
    plate(name + "_tokmak_ayna", rrect(ox - .016, oz - .052, ox + .016, oz + .050, .010), yo - .004, yo, "saten_nikel", .0015, 3)
    lathe(name + "_durbun_dis", [(.0165, 0), (.0165, -.004), (.0120, -.0075), (.0085, -.0075), (.0078, -.0050), (0, -.0050)], "saten_nikel", (ox, yo - .0035, oz), "y", 40)
    lathe(name + "_durbun_dis_cam", [(.0084, -.0060), (.0078, -.0088), (.0050, -.0100), (0, -.0104)], "durbun_cam", (ox, yo - .0030, oz), "y", 32)
    box(name + "_tokmak_menteseu", ox - .010, yo - .018, oz + .040, ox + .010, yo - .003, oz + .054, "saten_nikel", .003, 3)
    box(name + "_tokmak_mentesea", ox - .009, yo - .014, oz - .054, ox + .009, yo - .003, oz - .044, "saten_nikel", .003, 3)
    tube(name + "_tokmak_halka", [(ox + .050 * math.cos(math.radians(a)), yo - .020 + .004 * math.sin(math.radians(a)), oz - .002 + .049 * math.sin(math.radians(a))) for a in range(90, 451, 10)], .0044, "chrome", bend=.002)
    pz = zz(.970)
    for s in (.363, .512):
        cyl(f"{name}_cekme_ayak{s}", (X(s), yo, pz + .008), .0032, -.0405, "chrome", "y", 20, .0004)
        lathe(f"{name}_cekme_pul{s}", [(.0075, 0), (.0070, -.0012), (.0036, -.0020)], "chrome", (X(s), yo, pz + .008), "y", 28)
    # cekme kolu: burularak donen parlak serit (uclarda yuzu disari, ortada yukari bakar)
    c0, c1 = X(.363), X(.512); cm = (c0 + c1) / 2; hw = abs(c1 - c0) / 2; N = 36
    yol = [(cm - hw * math.cos(math.pi * n / N), yo - .041 - .012 * math.sin(math.pi * n / N), pz + .008 - .068 * math.sin(math.pi * n / N) ** .85) for n in range(1, N)]
    yol = [(cm - hw, yo - .040, pz + .012)] + yol + [(cm + hw, yo - .040, pz + .012)]
    bm = bmesh.new(); R = []
    for n, p in enumerate(yol):
        a, b = Vector(yol[max(0, n - 1)]), Vector(yol[min(N, n + 1)]); tg = (b - a).normalized(); de = Vector((0, 1, 0)); no = tg.cross(de).normalized()
        t = n / N; fi = math.pi / 2 * math.sin(math.pi * t) ** .8; W = no * math.cos(fi) + de * math.sin(fi); K = tg.cross(W).normalized()
        e = (.0078 - .0026 * math.sin(math.pi * t)) * (.45 if n in (0, N) else .85 if n in (1, N - 1) else 1)
        R.append([bm.verts.new(Vector(p) + W * u + K * v) for u, v in ((-e, -.0008), (-e * .6, -.0017), (e * .6, -.0017), (e, -.0008), (e, .0008), (e * .6, .0017), (-e * .6, .0017), (-e, .0008))])
    for u, v in zip(R, R[1:]):
        for n in range(8):
            bm.faces.new([u[n], v[n], v[(n + 1) % 8], u[(n + 1) % 8]])
    bm.faces.new(R[0]); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _L._finish(name + "_cekme_yay", bm, "chrome", 0, smooth=True)
    ox = X(.838 * S)
    for z, tag in ((1.399, "ust"), (.898, "alt")):
        lathe(f"{name}_kilit_{tag}_dis", [(.0325, 0), (.0325, -.0016), (.0310, -.0030), (.0278, -.0036), (.0272, -.0026), (.0266, -.0026), (.0250, -.0092), (.0236, -.0102), (0, -.0102)], "saten_nikel", (ox, yo, zz(z)), "y", 64)
        c = zz(z) + .006                          # profil barel: yuvarlak govde + alt dil
        P = [(ox + .0088 * math.cos(math.radians(t)), c + .0088 * math.sin(math.radians(t))) for t in range(-55, 236, 10)] + [(ox - .0050, c - .0200), (ox + .0050, c - .0200)]
        plate(f"{name}_kilit_{tag}_dis_golge", ofset(P, -.0007), yo - .0104, yo - .0098, "karanlik", 0)
        plate(f"{name}_kilit_{tag}_dis_barel", P, yo - .0112, yo - .0098, "nickel", .0004)
        plate(f"{name}_kilit_{tag}_dis_yarik", rrect(ox - .0011, c - .0045, ox + .0011, c + .0045, .0010), yo - .0115, yo - .0111, "karanlik", 0)
    # kilit alni ve surguler
    ym = (yi + yo) / 2
    box(name + "_alin", X(w - .0002), ym - .014, zz(.70), X(w + .0010), ym + .014, zz(1.55), "steel", .0004)
    for z in (.80, .86, 1.36, 1.42):
        cyl(f"{name}_surgu{z}", (X(w), ym, zz(z)), .0085, k * .0022, "chrome", "x", 24, .0006)
    box(name + "_dil", X(w), ym - .007, kz - .013, X(w + .010), ym + .007, kz + .013, "steel", .002)


# ------------------------------------------------------------------ vestiyer
def kapak(name, x0, x1, z0, z1, y0, y1, m="vestiyer_kayin", r=.0075):
    """Dikey kenarlari yuvarlatilmis (postform) kapak. y1 on yuz."""
    c = lambda cx, a0: [(cx + r * math.cos(math.radians(a0 + 90 * i / 7)), y1 - r + r * math.sin(math.radians(a0 + 90 * i / 7))) for i in range(8)]
    return prism(name, [(x0, y0), (x1, y0)] + c(x1 - r, 0) + c(x0 + r, 90), z0, z1, m, .0008, 2)


def yay_kulp(name, x, z0, z1, y, m="saten_nikel"):
    """Dikey kulp (foto 111): disa acilan konik iki ayak, aralarinda ici duz disi bombeli hilal bant."""
    e = .0125; N = 22; za, zb = z0 + e, z1 - e
    bm = bmesh.new(); R = []
    for i in range(N + 1):
        t = i / N; b = math.sin(math.pi * t); z = za + (zb - za) * t
        ic = y + .0165 + .0035 * b; dk = .0030 + .0062 * b ** .8; g = .0042 + .0014 * b       # ic yuz, kalinlik, yari en
        R.append([bm.verts.new((x + u * g, ic + v * dk, z)) for u, v in ((-1, .12), (-.86, 0), (.86, 0), (1, .12), (.92, .62), (.60, .92), (0, 1), (-.60, .92), (-.92, .62))])
    for a, b in zip(R, R[1:]):
        for n in range(9):
            bm.faces.new([a[n], b[n], b[(n + 1) % 9], a[(n + 1) % 9]])
    bm.faces.new(R[0]); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _L._finish(name + "_bant", bm, m, 0, smooth=True)
    for tag, zk, zu in (("alt", za, z0 + .0045), ("ust", zb, z1 - .0045)):
        d = 1 if tag == "ust" else -1
        cubuk(f"{name}_ayak_{tag}", [(x, y + .0004, zu), (x, y + .0075, zu - d * .0035), (x, y + .0175, zk - d * .0005)], [.0058, .0044, .0034], m, 6)
        lathe(f"{name}_pul_{tag}", [(.0064, 0), (.0062, .0010), (.0050, .0022)], m, (x, y, zu), "y", 24)


def aski_buyuk(name, x, z, y, m="koyu_nikel"):
    """Semsiye bicimli sapkalikli dokum aski. x,z: ust yayin tepesi, y: panel yuzu. (+x duvara bakinca sol)"""
    _L._stack.append(_L._stack[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Diagonal((.82, .94, .92, 1)) @ Matrix.Translation((-x, -y, -z)))
    X = lambda v: x - v                 # fotograftaki sag = -x
    R, zc = .053, z - .047
    arcp = [(X(R * math.cos(math.radians(a))), y + .019 + .006 * abs(math.cos(math.radians(a))), zc + R * .84 * math.sin(math.radians(a))) for a in range(174, 5, -12)]
    n = len(arcp)
    cubuk(name + "_yay", arcp, [.0040 + .0036 * abs(math.sin(math.pi * i / (n - 1))) ** .7 for i in range(n)], m, 4)
    hub = (X(.000), y + .013, z - .052)
    for s in (-1, 1):
        cubuk(f"{name}_kol{s}", [hub, (X(s * .016), y + .017, z - .040), (X(s * .034), y + .021, z - .021)], [.0050, .0040, .0038], m, 6)
    cubuk(name + "_govde", [(X(-.003), y + .012, z - .044), (X(.001), y + .013, z - .057), (X(.009), y + .011, z - .071), (X(.013), y + .009, z - .085), (X(.011), y + .009, z - .126)], [.0056, .0066, .0062, .0066, .0072], m, 6)
    box(name + "_taban", X(.019), y, z - .128, X(.004), y + .008, z - .076, m, .003, 3)
    aski_alt(name, X(.011), z - .128, y, m)
    _L._stack.pop()


def aski_alt(name, x, z, y, m):
    """Ikili alt kanca."""
    for s in (-1, 1):
        cubuk(f"{name}_kanca{s}", [(x, y + .010, z + .002), (x + s * .009, y + .022, z - .003), (x + s * .020, y + .030, z + .003), (x + s * .027, y + .034, z + .018), (x + s * .028, y + .034, z + .026)], [.0055, .0042, .0038, .0036, .0040], m, 6)


def aski_kucuk(name, x, z, y, m="koyu_nikel"):
    """z: govde tepesi."""
    plate(name + "_taban", rrect(x - .008, z - .046, x + .008, z, .003), y, y + .010, m, .003, 3)
    aski_alt(name, x, z - .044, y, m)


def vestiyer(h):
    P = oda(h, "hol")["polygon"]; xE = max(p[0] for p in P); yS = min(p[1] for p in P)
    ip = ipucu(h, "hol", "Portmanto"); y1 = ip["p1"][1] - yS if ip else 1.45
    y0 = .105                              # giris duvarina bosluk
    a = KP + .004                          # kapi kasasinin onunden gecsin
    C, B = "vestiyer_krem", "vestiyer_bant"
    G, D = .500, .520                      # govde onu, kapak onu (duvardan)
    KX = y0 + (y1 - y0) * .654             # boy dolabi / kapak 1 siniri
    zb, zt = .600, 2.032                   # oturma ustu, boy dolabi ustu
    with on_wall((xE, yS), "E"):
        with group("Hol_Vestiyer_Alt"):
            n = "Vestiyer_alt"
            for tag, x in (("sag", y0), ("sol", y1 - .018)):
                box(f"{n}_yan_{tag}", x, a, 0, x + .018, G, zb - .025, C, .0008)
            for tag, x in (("1", y0 + (KX - y0) * .5 - .009), ("2", KX - .009)):
                box(f"{n}_dikme{tag}", x, a + .004, .118, x + .018, G - .0004, zb - .026, C, .0008)
            box(n + "_taban", y0 + .0185, a, .100, y1 - .0185, G - .001, .1175, C, .0008)
            box(n + "_arka", y0 + .0185, a, .118, y1 - .0185, a + .0035, zb - .0255, C, 0)
            box(n + "_baza", y0 + .0185, G - .030, .0005, y1 - .0185, G - .012, .0995, C, .0008)
            box(n + "_ust_tabla", y0 - .008, a, zb - .025, y1 + .018, G + .043, zb, C, .0025, 3)
            box(n + "_ust_tabla_bant", y0 - .0082, G + .0426, zb - .0246, y1 + .0182, G + .0441, zb - .0004, "vestiyer_beyaz_kenar", .0004)
            k2 = y0 + (KX - y0) * .5
            zk0, zk1 = .104, zb - .032
            for i, (u, v, dz) in enumerate(((KX + .0014, y1 - .001, .002), (k2 + .0016, KX - .0014, -.0015), (y0 + .001, k2 - .0014, .0005))):   # mentese ayari kacik
                kapak(f"{n}_kapak{i + 1}", u, v, zk0 + dz, zk1 + dz, G + .0008, D)
            for i, x in enumerate((KX + .036, k2 + .032, k2 - .034)):
                yay_kulp(f"{n}_kulp{i + 1}", x, .434, .548, D)
        with group("Hol_Vestiyer_Boy_Dolap"):
            n = "Vestiyer_boy"; u, v = KX + .012, y1 + .003
            box(n + "_yan_sag", u, a, zb + .0005, u + .018, G, zt, C, .0008)
            box(n + "_yan_sol", v - .018, a, zb + .0005, v, G, zt, C, .0008)
            box(n + "_ust", u + .0185, a, zt - .0185, v - .0185, G - .001, zt - .0005, C, .0008)
            box(n + "_alt", u + .0185, a, zb + .001, v - .0185, G - .001, zb + .019, C, .0008)
            box(n + "_arka", u + .0185, a, zb + .02, v - .0185, a + .0035, zt - .02, C, 0)
            for i, z in enumerate((1.02, 1.40, 1.72)):
                box(f"{n}_raf{i}", u + .0185, a + .005, z, v - .0185, G - .02, z + .018, C, .0008)
            kapak(n + "_kapak", u + .0005, v, zb + .0025, zt, G + .0008, D)
            yay_kulp(n + "_kulp", u + .036, 1.226, 1.342, D)
        with group("Hol_Vestiyer_Askilik"):
            n = "Vestiyer_aski"; f = .150; u0, u1 = y0 + .004, KX + .0115
            box(n + "_panel", u0, f - .018, zb + .0005, u1, f, 1.9545, C, .0008)
            for i, z in enumerate((zb + .25, 1.86)):          # panelin arkasindaki takozlar
                box(f"{n}_takoz{i}", u0 + .02, .001, z, u1 - .02, f - .0185, z + .04, "vestiyer_bant", .001, grain="x")
            strips = [KX - .200 - .2305 * i for i in range(3)]
            for i, x in enumerate(strips):
                box(f"{n}_cita{i + 1}", x - .0085, f, zb + .001, x + .0085, f + .0032, 1.9545, B, .0008)
                box(f"{n}_cita{i + 1}_ust", x - .0085, f - .010, 1.9755, x + .0085, f + .0032, 2.036, B, .0008)
            box(n + "_raf", u0, .002, 1.955, u1, .400, 1.975, C, .0008)
            box(n + "_raf_bant", u0 - .0008, .4001, 1.9548, u1, .4016, 1.9752, "vestiyer_wood_acik", .0005, grain="x")
            box(n + "_raf_bant_yan", u0 - .0010, .002, 1.9548, u0 - .0001, .4016, 1.9752, "vestiyer_wood_acik", .0003, grain="y")
            e = [u1] + strips + [u0]; mid = [(p + q) / 2 for p, q in zip(e, e[1:])]
            aski_buyuk(n + "_kanca1", mid[0] + .010, 1.915, f)
            aski_kucuk(n + "_kanca2", mid[1] + .004, 1.818, f)
            aski_buyuk(n + "_kanca3", mid[2] - .008, 1.882, f)
            aski_buyuk(n + "_kanca4", mid[3] - .014, 1.900, f)
            lathe(n + "_yuvarlak_kapak", [(.0435, 0), (.0438, .0030), (.0428, .0048), (.0405, .0056)] + [(.0405 * math.cos(math.radians(q)), .0056 + .0105 * math.sin(math.radians(q))) for q in range(9, 90, 9)] + [(0, .0161)], "isik_kapak_opal", (strips[2] - .062, f, 1.488), "y", 64)
        with group("Hol_Duvar_Izleri"):
            for i, (y, z) in enumerate(((1.30, 2.285), (.93, 2.265))):
                lathe(f"Duvar_izi{i}", [(.0585, .0004), (.0592, .0012), (.0604, .0012), (.0612, .0004)], "duvar_izi", (y, 0, z), "y", 64)


# ------------------------------------------------------------------ petek
def petek(h):
    P = oda(h, "hol")["polygon"]; xW = min(p[0] for p in P)
    ip = ipucu(h, "hol", "Panel radiator"); y0, y1 = (ip["p0"][1], ip["p1"][1]) if ip else (2.39, 2.92)
    w, m = y1 - y0 + .006, "radiator_white"; z, H = .110, .592
    n = "Hol_Petek"
    with group(n), on_wall((xW, y1), "W"):
        a, b = .045, .145                  # arka / on yuz (duvardan)
        N = round((w - .040) / .0258); p = (w - .040) / N
        prof = [(.004, b - .0105)]
        for i in range(N):
            x = .020 + i * p
            prof += [(x + p * .06, b - .0105), (x + p * .26, b - .0010), (x + p * .34, b), (x + p * .66, b), (x + p * .74, b - .0010), (x + p * .94, b - .0105)]
        prof += [(w - .004, b - .0105), (w - .004, b - .017), (.004, b - .017)]
        prism(n + "_on", prof, z + .024, z + H - .038, m, .0008, 2, grain=None)
        for tag, za, zb2 in (("alt", z, z + .030), ("ust", z + H - .046, z + H - .010)):
            box(f"{n}_bant_{tag}", .001, b - .020, za, w - .001, b - .0015, zb2, m, .006, 4)
        box(n + "_arka", .006, a, z + .010, w - .006, a + .012, z + H - .020, m, .004, 3)
        for tag, x in (("sag", -.0005), ("sol", w - .0010)):
            box(f"{n}_yan_{tag}", x, a - .001, z + .012, x + .0015, b - .006, z + H - .002, m, .0006)
        box(n + "_ust_cerceve_on", 0, b - .011, z + H - .012, w, b - .005, z + H, m, .002)
        box(n + "_ust_cerceve_arka", 0, a - .001, z + H - .012, w, a + .005, z + H, m, .002)
        k = round(w / .018)
        for i in range(k):
            x = (i + .5) * w / k
            box(f"{n}_izgara{i}", x - .0030, a + .0045, z + H - .006, x + .0030, b - .0105, z + H - .0015, m, 0)
        for i in range(1, 4):
            y = a + .005 + (b - a - .016) * i / 4
            box(f"{n}_izgara_boy{i}", .002, y - .0015, z + H - .0065, w - .002, y + .0015, z + H - .003, m, 0)
        for i, x in enumerate((.08, w - .08)):       # duvar konsollari
            box(f"{n}_konsol{i}", x - .012, .0005, z + .06, x + .012, a, z + H - .05, m, .002)
        # --- tesisat: sol (giris) tarafta
        yc = (a + b) / 2; R = .0125
        xv, yv = w + .052, .030
        zu, zl = z + H - .050, z + .052
        tube(n + "_boru_dikey", [(xv, yv, .098), (xv, yv, zu), (xv, yc, zu)], R, "ppr_beyaz", bend=.004)
        for tag, zz, dz in (("ust", zu - .032, .034), ("alt", .088, .034)):
            cyl(f"{n}_mufp_{tag}", (xv, yv, zz), .0172, dz, "ppr_beyaz", "z", 32, .0015)
        cubuk(n + "_dirsek_ust", [(xv, yv, zu - .004), (xv, yv + .010, zu + .001), (xv - .012, yc - .004, zu)], .0168, "ppr_beyaz", 6)
        cyl(n + "_muf_yatay_ust", (xv - .034, yc, zu), .0172, .030, "ppr_beyaz", "x", 32, .0015)
        cyl(n + "_somun_ust", (w + .006, yc, zu), .0140, .014, "steel", "x", 6, .0008)
        cyl(n + "_nipel_ust", (w - .002, yc, zu), .0100, .024, "steel", "x", 24, .0005)
        cyl(n + "_dirsek_alt_duvar", (xv, .0005, .094), .0172, .034, "ppr_beyaz", "y", 32, .003)
        cyl(n + "_dirsek_alt_dip", (xv, yv, .080), .0170, .018, "ppr_beyaz", "z", 32, .006)
        # alt baglanti: duvar -> dirsek -> rakor -> kose vana -> petek
        xb = w + .030
        tube(n + "_boru_alt", [(xb + .010, .0005, .072), (xb + .004, yc - .012, .060), (xb, yc, .060), (xb, yc, .085)], R, "ppr_beyaz", bend=.010)
        cubuk(n + "_dirsek_alt", [(xb + .003, yc - .020, .061), (xb, yc - .002, .060), (xb, yc, .078)], .0165, "ppr_beyaz", 6)
        cyl(n + "_rakor_alt", (xb, yc, .078), .0185, .022, "ppr_beyaz", "z", 8, .0015)
        cyl(n + "_rakor_somun", (xb, yc, .100), .0155, .012, "nickel", "z", 6, .0010)
        cyl(n + "_vana_govde", (xb, yc, .112), .0125, .040, "nickel", "z", 28, .002)
        cyl(n + "_vana_kol", (w - .002, yc, zl - .006 + .002), .0105, .036, "nickel", "x", 24, .001)
        cyl(n + "_vana_somun", (w + .004, yc, zl - .004), .0145, .012, "steel", "x", 6, .0008)
        cyl(n + "_vana_baslik", (xb, yc, .150), .0165, .036, "pvc_white", "z", 32, .003)
        cyl(n + "_purjor", (-.001, yc, z + H - .045), .0090, -.010, "nickel", "x", 6, .001)


# ------------------------------------------------------------------ supurgelik
def dis_kontur(h, ids=("hol", "koridor")):
    """Odalarin birlesik ic konturu (ortak kenarlar cikarilmis, saat yonu tersi)."""
    E = []
    PS = []
    for i in ids:
        P = [tuple(p) for p in oda(h, i)["polygon"]]
        if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1])) < 0:
            P = P[::-1]
        PS.append(P)
    for P in PS:
        for p, q in zip(P, P[1:] + P[:1]):
            p, q = Vector(p), Vector(q); L = (q - p).length; d = (q - p) / L; iv = [(0, L)]
            for Q in PS:
                if Q is P:
                    continue
                for a, b in zip(Q, Q[1:] + Q[:1]):
                    a, b = Vector(a), Vector(b)
                    if abs((a - p).cross(d)) < 2e-3 and abs((b - p).cross(d)) < 2e-3 and (b - a).dot(d) < 0:
                        iv = cikar(iv, (b - p).dot(d), (a - p).dot(d))
            E += [(p + d * s, p + d * e) for s, e in iv]
    out = [E.pop(0)]
    while E:
        j = next((n for n, e in enumerate(E) if (e[0] - out[-1][1]).length < 5e-3), None)
        if j is None:
            break
        e = E.pop(j); f = out[-1]
        if abs((f[1] - f[0]).normalized().cross((e[1] - e[0]).normalized())) < 1e-3:
            out[-1] = (f[0], e[1])
        else:
            out.append(e)
    f, e = out[-1], out[0]
    if len(out) > 1 and abs((f[1] - f[0]).normalized().cross((e[1] - e[0]).normalized())) < 1e-3:
        out[0] = (f[0], e[1]); out.pop()
    return out


def cikar(iv, a, b):
    a, b = sorted((a, b)); out = []
    for s, e in iv:
        if b <= s or a >= e:
            out.append((s, e)); continue
        if a - s > 1e-4:
            out.append((s, a))
        if e - b > 1e-4:
            out.append((b, e))
    return out


def supurgelik(h):
    t, H, boy = .009, .075, .333
    K = dis_kontur(h); n = len(K); rng = random.Random(11); P = oda(h, "hol")["polygon"]; xE = max(p[0] for p in P); yS = min(p[1] for p in P)
    ip = ipucu(h, "hol", "Portmanto"); vy1 = ip["p1"][1] if ip else 1.45
    with group("Hol_Supurgelik"):
        for i, (p, q) in enumerate(K):
            L = (q - p).length; d = (q - p) / L; iv = [(0, L)]
            for dr in h["doors"]:
                a, b = Vector(dr["p0"]), Vector(dr["p1"])
                if abs((a - p).cross(d)) < .02 and abs((b - p).cross(d)) < .02:
                    s, e = sorted(((a - p).dot(d), (b - p).dot(d))); iv = cikar(iv, s - KF - AD, e + KF + AD)
            if abs(p.x - xE) < .01 and abs(q.x - xE) < .01:      # vestiyerin arkasi
                s, e = sorted(((Vector((xE, yS + .097)) - p).dot(d), (Vector((xE, vy1 + .02)) - p).dot(d))); iv = cikar(iv, s, e)
            pr, nx = K[i - 1], K[(i + 1) % n]
            ic0 = (pr[1] - pr[0]).cross(d) > 0; ic1 = d.cross(nx[1] - nx[0]) > 0
            rot = math.degrees(math.atan2(d.y, d.x))
            for s, e in iv:
                if s < 1e-3 and ic0:
                    s += t
                if e > L - 1e-3 and not ic1:
                    e += t
                if e - s < .012:
                    continue
                o = p + d * s
                with at(o.x, o.y, rot):                         # yerel +Y ice bakar
                    ad = f"Supurgelik_{i}_{s:.2f}"; Lg = e - s
                    box(ad + "_derz", .0014, .0015, .0014, Lg - .0014, t - .0022, H - .0022, "derz_acik", 0)
                    x = 0; j = 0
                    while x < Lg - .004:
                        x1 = min(x + boy, Lg)
                        if Lg - x1 < .02:
                            x1 = Lg
                        b = box(f"{ad}_{j}", x + (.0012 if x else 0), .0004, .0004, x1 - (.0012 if x1 < Lg else 0), t, H, "supurgelik_fayans", .0012, 2)
                        cu, cv = rng.randrange(4) * .336 + .010, rng.randrange(4) * .336 + rng.uniform(.012, .24)
                        uv_yaz(b, lambda c, x=x, cu=cu, cv=cv: (cu + min(max(c.x - x, 0), .316), cv + c.z + c.y))
                        x = x1; j += 1
                    dolgu(ad + "_dolgu", Lg, t, H, rng)


def dolgu(name, L, t, H, rng):
    """Supurgelik ustundeki duzensiz beyaz dolgu/boya cizgisi."""
    n = max(2, int(L / .014)); V, F = [], []; a, b = .003, .005
    for i in range(n + 1):
        x = L * i / n
        a += (rng.uniform(.0012, .0072) - a) * .4; b += (rng.uniform(.0025, t - .0008) - b) * .4
        V += [(x, .0004, H + a + .001), (x, .0012, H + a), (x, b, H + .0008), (x, b, H - .0002)]
        if i:
            k = 4 * i; F += [(k - 4 + j, k + j, k + j + 1, k - 3 + j) for j in range(3)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(M("dolgu_beyaz"))
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me); _L._coll[-1].objects.link(o); o.matrix_world = _L._stack[-1].copy()


# ------------------------------------------------------------------ elektrik
def anahtar(name, x, z, m="fildisi", kalin=.016, tus=True, dugme=False, yumusak=False):
    """Siva ustu/alti tekli anahtar: pahli cerceve + egimli tus."""
    with group(name):
        if yumusak:                              # genis tuslu, yuvarlak kenarli (foto 87)
            plate(name + "_cerceve", rrect(x - .0415, z - .0415, x + .0415, z + .0415, .010), 0, .014, m, .0055, 5)
            with tilt("X", 1.6, (x, .014, z)):
                plate(name + "_tus", rrect(x - .0325, z - .0325, x + .0325, z + .0325, .005), .010, .0168, m, .0035, 4)
            return
        plate(name + "_cerceve", rrect(x - .0415, z - .0415, x + .0415, z + .0415, .006), 0, kalin * .62, m, .0030, 4)
        plate(name + "_ic_cerceve", rrect(x - .0325, z - .0325, x + .0325, z + .0325, .004), kalin * .62, kalin * .80, m, .0016, 3)
        plate(name + "_golge", rrect(x - .0285, z - .0285, x + .0285, z + .0285, .003), kalin * .80 - .001, kalin * .80 + .0010, "anahtar_golge", 0)
        if tus:
            with tilt("X", 2.2 if not dugme else 0, (x, kalin * .80, z)):
                plate(name + "_tus", rrect(x - .0276, z - .0276, x + .0276, z + .0276, .003), kalin * .72, kalin + .0012, m, .0022, 3)
        if dugme:
            cyl(name + "_dugme", (x, kalin + .001, z + .004), .0095, .0022, "conduit_grey", "y", 32, .0008)


def elektrik(h):
    H, K = oda(h, "hol")["polygon"], oda(h, "koridor")["polygon"]
    xW, xE, yS = min(p[0] for p in H), max(p[0] for p in H), min(p[1] for p in H)
    g = kapi(h, "D_giris"); gx = max(g["p0"][0], g["p1"][0]); gm = (g["p0"][0] + g["p1"][0]) / 2
    with group("Hol_Elektrik"):
        # bati duvari: petek ile oda2 kapisi arasi
        o2 = kapi(h, "D_oda2"); yo = min(o2["p0"][1], o2["p1"][1])
        with on_wall((xW, yo), "W"):
            anahtar("Hol_Anahtar_Bati_1", 1.065, 1.345, dugme=True)
            anahtar("Hol_Anahtar_Bati_2", .690, 1.345)
        # tuvalet anahtari: koridor dogu duvari, blok kosesi ile kasa arasi
        w = kapi(h, "D_wc"); yw = min(w["p0"][1], w["p1"][1]); yk = min(p[1] for p in K)
        with on_wall((w["p0"][0], (yk + yw - KF) / 2 - .010), "E"):
            anahtar("Koridor_Anahtar_WC", 0, 1.385)
        # banyo anahtari: girintili duvarda oda1 kapisi ile banyo duvari arasi
        o1 = kapi(h, "D_oda1"); y1 = max(o1["p0"][1], o1["p1"][1])
        with on_wall((o1["p0"][0], y1 + .465), "W"):
            anahtar("Koridor_Anahtar_Banyo", 0, 1.408)
        # giris: anahtar + zil
        with on_wall((gx, yS), "S"):
            anahtar("Hol_Anahtar_Giris", .286, 1.411, yumusak=True)
            zil("Hol_Kapi_Zili", .334, .504, 1.361, 1.462)
        with on_wall((gm, yS), "S"):
            sigorta("Hol_Sigorta_Kutusu", .016, .226, 2.186, 2.326)
    with group("Hol_Boru_Giris"):
        r, y, z = .0225, .034, 2.110
        tube("Boru_giris", [(xW + .150, yS + y, z), (xE - y, yS + y, z), (xE - y, yS + .462, z)], r, "boru_galvaniz", bend=.085, res=12)
        cyl("Boru_giris_uc_delik", (xE - y, yS + .4615, z), .0185, .0012, "karanlik", "y", 40, 0)
        lathe("Boru_giris_uc_halka", [(.0185, .000), (.0190, .0035), (.0245, .0035), (.0262, .001), (.0262, -.030), (.0230, -.034)], "boru_galvaniz", (xE - y, yS + .4595, z), "y", 48)
        # duvara giris: kirik siva
        rng = random.Random(5); rs = [.034 * rng.uniform(.8, 1.22) for _ in range(18)]
        with on_wall((xW + .024, yS), "S"):
            plate("Boru_giris_kirik_siva", [(-.026 + a * math.cos(2 * math.pi * i / 18) * .75, z + a * math.sin(2 * math.pi * i / 18)) for i, a in enumerate(rs)], .0004, .012, "siva_krem", .004, 3)
        cubuk("Boru_giris_pasli_uc", [(xW + .062, yS - .010, z - .003), (xW + .068, yS + y * .50, z - .002), (xW + .092, yS + y * .93, z), (xW + .153, yS + y, z)], [r - .0010, r - .0006, r, r + .0003], "pas_boru", 8)
        # dogu ucunda boruya bulasmis alci yigini
        rng = random.Random(9); bm = bmesh.new(); hal = []
        for i, (u, q) in enumerate(((-.078, .0002), (-.071, .0035), (-.060, .0080), (-.049, .0042), (-.036, .0088), (-.024, .0050), (-.012, .0095), (-.003, .0055), (.0005, .0004))):
            hal.append([bm.verts.new((xE - y + (r + q * rng.uniform(.25, 1.3)) * math.cos(t), yS + .462 + u + rng.uniform(-.004, .004) * (0 < i < 8), z + (r + q * rng.uniform(.25, 1.3)) * math.sin(t))) for t in [2 * math.pi * n / 22 for n in range(22)]])
        for a, b in zip(hal, hal[1:]):
            for n in range(22):
                bm.faces.new([a[n], b[n], b[(n + 1) % 22], a[(n + 1) % 22]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); _L._finish("Boru_giris_uc_alci", bm, "boru_alcisi", 0, smooth=True)
        # kelepceler
        with on_wall((gx + .135, yS), "S"):
            kelepce("Boru_giris_kelepce1", 0, z, y, r)
        with on_wall((xE, yS + .430), "E"):
            kelepce("Boru_giris_kelepce2", 0, z, y, r)


def kelepce(name, x, z, y, r):
    n = 28; R = r + .0022
    with at(x, 0, 90):
        # yerel: x -> duvardan disari
        P = [(y + R * math.cos(math.radians(a)), z + R * math.sin(math.radians(a))) for a in [i * 360 / n for i in range(n)]]
        Q = [(y + r * .99 * math.cos(math.radians(a)), z + r * .99 * math.sin(math.radians(a))) for a in [i * 360 / n for i in range(n)]]
        plate(name + "_bant", P, -.017, .017, "boru_galvaniz", .0008, holes=[Q])
        for s in (-1, 1):
            box(f"{name}_kulak{s}", y - .006, -.014, z + s * (r + .001), y + .006, .014, z + s * (r + .017), "boru_galvaniz", .002)
            cyl(f"{name}_vida{s}", (y + .005, 0, z + s * (r + .011)), .0045, .004, "steel", "x", 6, .0006)
        box(name + "_ayak", .0005, -.008, z - .006, y - r + .001, .008, z + .006, "boru_galvaniz", .001)


def zil(name, x0, x1, z0, z1):
    """Kapi zili (ding-dong) kapagi: kivrimli ses yariklari ve delikler."""
    with group(name):
        plate(name + "_taban", rrect(x0, z0, x1, z1, .004), 0, .020, "pvc_white", .0015, 2)
        plate(name + "_kapak", rrect(x0 + .001, z0 + .001, x1 - .001, z1 - .001, .005), .020, .031, "pvc_white", .0055, 5)
        y = .0310; w, H = x1 - x0, z1 - z0
        # duvara bakan kisi icin sag = -x : delikler sagda
        X = lambda u: x1 - u * w; Z = lambda v: z0 + v * H
        plate(name + "_kabarti", rrect(X(.46), Z(.10), X(.06), Z(.62), .003), y - .0005, y + .0012, "pvc_white", .0008, 2)
        for i, P in enumerate(([(.52, .42), (.30, .43), (.19, .50), (.14, .44), (.18, .37)], [(.52, .56), (.30, .57), (.19, .50), (.14, .57), (.18, .64)], [(.60, .48), (.70, .62), (.80, .74)])):
            cubuk(f"{name}_yarik{i}", [(X(u), y + .0006, Z(v)) for u, v in P], .0011, "karanlik", 6, 3)
        for i, (u, v, r) in enumerate(((.62, .36, .0062), (.72, .50, .0062), (.55, .33, .0022), (.62, .52, .0026), (.80, .40, .0016))):
            cyl(f"{name}_delik{i}", (X(u), y - .0002, Z(v)), r, .0005, "karanlik", "y", 28, 0)
        for i, (u, v) in enumerate(((.04, .5), (.96, .5))):
            cyl(f"{name}_vida{i}", (X(u), y - .0008, Z(v)), .0028, .0006, "steel", "y", 16, 0)


def sigorta(name, x0, x1, z0, z1):
    """Siva ustu sigorta kutusu: kalin yuvarlak cerceve, gomulu on yuz, W-otomatlar, kor kapaklar."""
    with group(name):
        D = .074
        plate(name + "_kasa", rrect(x0 + .004, z0 + .004, x1 - .004, z1 - .004, .010), 0, D - .012, "sigorta_krem", .002)
        ic = rrect(x0 + .013, z0 + .012, x1 - .013, z1 - .012, .005)
        plate(name + "_cerceve", rrect(x0, z0, x1, z1, .013), D - .020, D, "sigorta_krem", .0045, 4, holes=[ic[::-1]])
        plate(name + "_on", rrect(x0 + .0125, z0 + .0115, x1 - .0125, z1 - .0115, .005), D - .014, D - .0075, "sigorta_krem", .0008)
        y = D - .0075; w = x1 - x0
        a, b = x0 + .020, x1 - .020; za, zb = z0 + .043, z0 + .090
        box(name + "_pencere", a, y, za, b, y + .0011, zb, "siyah_oluk", 0)
        x = a + .0008
        for i in range(4):                       # kor kapaklar (bakana gore sagda)
            box(f"{name}_kor{i}", x, y, za + .0015, x + .0066, y + .0030, zb - .0015, "sigorta_krem", .0006); x += .0083
        x += .006; i = 0
        while x + .0172 < b:                     # otomatlar
            box(f"{name}_otomat{i}", x, y, za + .002, x + .0168, y + .0055, zb - .002, "sigorta_beyaz", .0008)
            plate(f"{name}_otomat{i}_yuva", rrect(x + .0036, za + .010, x + .0132, zb - .017, .002), y + .0055, y + .0065, "black_plastic", 0)
            box(f"{name}_otomat{i}_tus", x + .0044, y + .0056, za + .012, x + .0124, y + .0115, za + .021, "black_plastic", .0012)
            box(f"{name}_otomat{i}_yazi", x + .004, y + .0055, zb - .012, x + .012, y + .0065, zb - .010, "conduit_grey", 0)
            x += .0176; i += 1
        for i, s in enumerate((.030, .062)):     # basmali kablo giris izleri
            for q in range(4):
                an = math.radians(q * 90 + 45); cx, cz = a + s, z0 + .026
                box(f"{name}_iz{i}_{q}", cx + .005 * math.cos(an) - .0018, y, cz + .005 * math.sin(an) - .0006, cx + .005 * math.cos(an) + .0018, y + .0010, cz + .005 * math.sin(an) + .0006, "conduit_grey", 0)


# ------------------------------------------------------------------ aydinlatma
def lamba(name, x, y, H, zc, gobek, guc, renk=(.80, .895, 1.0)):
    """Tavandan sarkan duy + spiral tasarruflu ampul. zc: ampul merkez yuksekligi."""
    with group("Isik_" + name), at(x, y):
        n = "Lamba_" + name
        zt = H
        if gobek:                                # sekizgen kademeli alci gobek
            R = .247
            with at(0, 0, 22.5):
                lathe(n + "_gobek", [(0, H - .0400), (.060, H - .0400), (.075, H - .0380), (.082, H - .0330), (.110, H - .0315), (.128, H - .0290), (.136, H - .0230), (.166, H - .0215), (.186, H - .0190), (.194, H - .0125),
                                      (.222, H - .0110), (.240, H - .0085), (R, H - .0040), (R, H - .0002)], "gypsum", seg=8)
            zt = H - .040
        lathe(n + "_rozans", [(0, zt - .052), (.014, zt - .052), (.0225, zt - .047), (.0255, zt - .010), (.0320, zt - .003), (.0330, zt + .0005)], "pvc_white")
        zd = zc + .062                           # duy alti
        cyl(n + "_kablo", (0, 0, zd + .050), .0028, zt - .050 - zd - .050, "pvc_white", "z", 12, 0)
        lathe(n + "_duy", [(.0040, zd + .058), (.0095, zd + .055), (.0150, zd + .042), (.0190, zd + .034), (.0195, zd + .002), (.0180, zd), (0, zd)], "pvc_white")
        g = lathe(n + "_ampul_govde", [(.0130, zd + .002), (.0175, zd - .004), (.0215, zd - .012), (.0220, zd - .028), (.0190, zd - .032), (0, zd - .032)], "pvc_white")
        P = [((.0055 + .0125 * min(1, i / 14)) * math.cos(i * math.pi / 8), (.0055 + .0125 * min(1, i / 14)) * math.sin(i * math.pi / 8), zd - .036 - .058 * i / 80) for i in range(81)]
        s = tube(n + "_spiral", P, .0052, "lamp_white", bend=.0015, res=4)
        for o in (g, s):
            o.visible_shadow = False
        li = bpy.data.lights.new(n + "_isik", "POINT"); li.energy = guc; li.color = renk; li.shadow_soft_size = .028
        o = bpy.data.objects.new(n + "_isik", li); o.matrix_world = _L._stack[-1] @ Matrix.Translation((0, 0, zc)); _L._coll[-1].objects.link(o)


def isiklar(h):
    H, K = oda(h, "hol"), oda(h, "koridor")
    xs = [p[0] for p in H["polygon"]]; ks = [p[0] for p in K["polygon"]]; ky = [p[1] for p in K["polygon"]]
    b = next((b for b in h.get("beams", []) if b["room"] == "hol"), None)
    yS = min(p[1] for p in H["polygon"]); yk = b["min"][1] if b else yS + 2.45
    lamba("hol", (min(xs) + max(xs)) / 2 + .060, (yS + yk) / 2 + .115, H["ceiling_h"], 2.300, False, 34)
    lamba("koridor", (min(ks) + max(ks)) / 2 + .045, min(ky) + (max(ky) - min(ky)) * .635, K["ceiling_h"], 2.172, True, 22)


def alcak_tavan(h):
    """Kirisin koridor tarafinda hol tavani koridor kotuna iner (iskelette bu parca bos)."""
    H, K = oda(h, "hol"), oda(h, "koridor"); xs = [p[0] for p in H["polygon"]]; y1 = max(p[1] for p in H["polygon"])
    b = next((b for b in h.get("beams", []) if b["room"] == "hol"), None)
    if b and H["ceiling_h"] - K["ceiling_h"] > .02:
        with group("Hol_Alcak_Tavan"):
            box("Alcak_tavan", min(xs), b["max"][1] - .001, K["ceiling_h"], max(xs), y1, H["ceiling_h"] + .001, "ceiling_paint", 0, grain=None)


# ------------------------------------------------------------------
def build(h):
    malzemeler()
    wood_mat("vestiyer_wood_acik", "cherry_veneer", "#b9826a", size=1.4, rot=90, rough=(.3, .45), contrast=1.0)
    with group("Kapilar"):
        for i in KANAT:
            if any(d["id"] == i for d in h["doors"]):
                ic_kapi(h, i)
        celik_kapi(h)
    vestiyer(h)
    petek(h)
    supurgelik(h)
    elektrik(h)
    alcak_tavan(h)
    isiklar(h)
