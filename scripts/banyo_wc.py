"""Banyo (klozetli) ve WC (alaturka): sabit vitrifiye, armatur, ayna, raf, dus teknesi, kucuk pencereler, isik.

Butun yerler house.json'daki oda konturu / pencere kimliklerinden turetilir; asagidaki sayilar yalnizca
odanin kosesine gore uzaklik ve urun olcusudur. Olcum: foto 14,15,17,18,19,22,25,27 (banyo) 47,61,63,65 (wc).
Yerel eksen hatirlatmasi (on_wall): W duvari +x = -Y, E duvari +x = +Y, N duvari +x = -X, S duvari +x = +X.
"""
import json
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import lib
from fixtures import *
from lib import *
from lib import _finish


# ---------------------------------------------------------------- malzemeler
def _malzeme():
    mat("vitrifiye", "#eceae5", .06, coat=.7)
    mat("klozet_kapak", "#efe6e7", .22, coat=.35)
    mat("silikon_beyaz", "#d9d8d2", .45)
    mat("pvc_profil", "#dcdcd6", .35)
    mat("pvc_profil_kirli", "#b4b6b1", .42, var=.08)
    mat("raf_plastik", "#ecedea", .26, coat=.2)
    _ince_seffaf("seffaf_plastik", "#e9ebe8", .30, .15)
    mat("krem_plastik", "#d8ce9f", .38)
    mat("fildisi_plastik", "#dedac6", .35)
    mat("fildisi_tus", "#e2dbb8", .35)
    mat("krom_eski", "#c9ccd0", .16, metal=1, var=.05, bump=.00008, bump_scale=220)
    mat("krom_mat", "#aeb2b6", .34, metal=1)
    mat("hortum_altin", "#b57a3c", .30, metal=.85, bump=.0004, bump_scale=420)
    mat("hortum_siyah", "#1d1e20", .5, bump=.0003, bump_scale=500)
    mat("pas", "#7d5240", .8, var=.2)
    mat("delik_siyah", "#0b0b0c", .7)
    mat("cimento", "#a9aca6", .85, bump=.0008, bump_scale=130, var=.08)
    mat("alci_dolgu", "#d3d1cb", .85, bump=.004, bump_scale=45, var=.06)
    _ince_seffaf("bant_seffaf", "#eef0ec", .10, .07, .0030, 55)
    mat("naylon_siyah", "#141619", .30, bump=.0006, bump_scale=30)
    mat("boya_kiremit", "#7f4a3d", .36, coat=.25, var=.05, bump=.0004, bump_scale=60)
    mat("tavan_sivasi", "#d2d1cc", .42, var=.035, bump=.0014, bump_scale=75)
    mat("bant_boru", "#8f866c", .8, var=.22, bump=.0014, bump_scale=70)
    mat("vitrifiye_eski", "#dbd8d0", .16, coat=.45, var=.025)
    mat("bronz_eski", "#6d5a48", .38, metal=.8, var=.15)
    mat("mavi_plastik", "#3b5168", .5)
    mat("kirmizi_plastik", "#a92a25", .4)
    mat("sari_silikon", "#c3b593", .75, var=.16)
    mat("cam_kenar", "#7fa398", .15)
    mat("cam_gece", "#565956", .24, coat=.5, bump=.0004, bump_scale=140)
    mat("naylon_gri", "#332e2b", .55, bump=.0006, bump_scale=30)
    eski_vernik("ahsap_vernik", "#5f3b33", "#84543f", "#b7a18e", .16)
    eski_vernik("ahsap_vernik_asinmis", "#6b4438", "#86583f", "#b7a18e", .52)
    eski_vernik("ahsap_vernik_wc", "#83594a", "#94654f", "#c0a793", .12)
    eski_vernik("ahsap_vernik_wc_asinmis", "#83594a", "#94654f", "#c0a793", .32)
    _ince_seffaf("cam_buzlu_sicak", "#ebe6dc", .74, .30)
    mat("demir_eski", "#57504a", .5, metal=.65, var=.12)
    mat("pirinc_eski", "#8f6f3c", .42, metal=.8, var=.12)


def eski_vernik(name, koyu, acik, ciplak, asinma, rough=.33):
    """Fircayla surulmus, yer yer dokulmus koyu vernik/boya. UV'nin V ekseni damar yonu (lib._box_uv)."""
    if name in lib._mats:
        return lib._mats[name]
    m, nt, b = lib._new(name)
    L = nt.links.new
    uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"

    def gur(sx, sy, det):
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (sx, sy, 1)
        L(uv.outputs[0], mp.inputs[0])
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1; n.inputs["Detail"].default_value = det
        L(mp.outputs[0], n.inputs["Vector"])
        return n.outputs[0]

    def aralik(x, a, c, lo=0.0, hi=1.0):
        q = nt.nodes.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"
        for k, v in (("From Min", a), ("From Max", c), ("To Min", lo), ("To Max", hi)):
            q.inputs[k].default_value = v
        L(x, q.inputs["Value"])
        return q.outputs[0]

    def karis(f, x, y):
        q = nt.nodes.new("ShaderNodeMix"); q.data_type = "RGBA"
        L(f, q.inputs[0])
        for i, v in ((6, x), (7, y)):
            if isinstance(v, str):
                q.inputs[i].default_value = lin(v)
            else:
                L(v, q.inputs[i])
        return q.outputs[2]
    damar = gur(140, 7, 5)
    govde = karis(aralik(damar, .30, .70), koyu, acik)
    leke = nt.nodes.new("ShaderNodeHueSaturation"); L(govde, leke.inputs["Color"]); L(aralik(gur(14, 4, 3), .3, .7, .82, 1.14), leke.inputs["Value"])
    t = nt.nodes.new("ShaderNodeMath"); t.operation = "MULTIPLY_ADD"; t.inputs[1].default_value = .45
    k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = .55
    L(gur(16, 5, 4), k.inputs[0]); L(gur(150, 11, 6), t.inputs[0]); L(k.outputs[0], t.inputs[2])
    e = .66 - .24 * asinma
    dok = aralik(t.outputs[0], e, e + .055)
    L(karis(aralik(t.outputs[0], e, e + .07, 0, .82), leke.outputs[0], ciplak), b.inputs["Base Color"])
    L(aralik(dok, 0, 1, rough, .72), b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = .12
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = .0004; bp.inputs["Strength"].default_value = .7
    L(damar, bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    ort = lambda a, b_, t: "#" + "".join(f"{round(int(a[k:k + 2], 16) * (1 - t) + int(b_[k:k + 2], 16) * t):02x}" for k in (1, 3, 5))
    m["tanim"] = json.dumps({"kind": "wood", "tex": "oak_veneer_01", "target": ort(ort(koyu, acik, .5), ciplak, asinma * .6), "size": 1.2, "rough": rough, "coat": .12, "contrast": .9})   # tarayici icin yakin karsilik
    return m


def _ince_seffaf(name, tint="#f4f6f5", sut=.06, parlak=.10, bump=0.0, scale=60):
    """Tek kat seffaf plastik/bant: kirilma yok, yalniz parlama + hafif sut rengi."""
    if name in lib._mats:
        return lib._mats[name]
    m, nt, b = lib._new(name)
    b.inputs["Base Color"].default_value = lin(tint)
    b.inputs["Roughness"].default_value = parlak
    b.inputs["Coat Weight"].default_value = .6
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    fr = nt.nodes.new("ShaderNodeLayerWeight"); fr.inputs[0].default_value = .22
    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = .55; ma.inputs[2].default_value = sut
    nt.links.new(fr.outputs["Facing"], ma.inputs[0]); nt.links.new(ma.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2])
    if bump:
        g = nt.nodes.new("ShaderNodeNewGeometry"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale
        nt.links.new(g.outputs["Position"], n.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = bump
        nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); nt.links.new(bp.outputs[0], fr.inputs["Normal"])
    out = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL"); nt.links.new(mx.outputs[0], out.inputs[0])
    return m


# ---------------------------------------------------------------- yardimcilar
def loft(name, rings, m, cap0=True, cap1=True, sharp=False):
    """Esit nokta sayili kapali kesitlerden yuzey."""
    bm = bmesh.new()
    R = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(R[0])
    for a, b in zip(R, R[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([a[i], a[j], b[j], b[i]])
    if cap0:
        bm.faces.new(R[0][::-1])
    if cap1:
        bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(name, bm, m, 0, smooth=not sharp, grain=None)


def oval(z, hw, yb, ym, yf, nb=2.0, nf=2.0, bow=0.0, n=80):
    """x: +-hw; y: yb (arka) .. yf (on), en genis yer ym. nb/nf: arka/on yarinin koseliligi (2 = elips)."""
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        k = nf if s >= 0 else nb
        x = math.copysign(abs(c) ** (2 / k), c)
        y = abs(s) ** (2 / k)
        y = ym + (yf - ym) * y if s >= 0 else ym - (ym - yb) * y
        if s > 0:
            y += bow * (1 - x * x) * s
        out.append(Vector((hw * x, y, z)))
    return out


def yari(sag):
    """(x>=0) yari kontur, arka ortadan on ortaya -> simetrik kapali kontur (saat yonu tersi)."""
    return [Vector(q) for q in sag] + [Vector((-x, y)) for x, y in sag[-2:0:-1]]


def yay(cx, cy, r, a0, a1, n=6, ry=None):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + (ry or r) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def ice(P, e):
    """Kapali konturu (saat yonu tersi) e kadar iceri alir (kucuk e icin)."""
    out, n = [], len(P)
    for i in range(n):
        d1, d2 = (P[i] - P[i - 1]), (P[(i + 1) % n] - P[i])
        d1 = d1.normalized() if d1.length > 1e-9 else d2.normalized()
        d2 = d2.normalized() if d2.length > 1e-9 else d1
        b = Vector((-d1.y, d1.x)) + Vector((-d2.y, d2.x))
        out.append(P[i] + b / max(b.length_squared / 2, .6) * e)
    return out


def kat(P, z, f=1.0, c=(0, 0)):
    return [Vector((c[0] + (p.x - c[0]) * f, c[1] + (p.y - c[1]) * f, z(c[0] + (p.x - c[0]) * f, c[1] + (p.y - c[1]) * f) if callable(z) else z)) for p in P]


def yumus(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def topak(name, x, y, z, r, m, seed=0, ez=1.0, det=2, pur=.45):
    """Duzensiz alci/harc topagi."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=det, radius=1)
    for v in bm.verts:
        p = v.co.copy()
        k = 1 + pur * noise.noise(p * 1.3 + Vector((seed * 7.1, seed * 3.3, 1))) + pur * .5 * noise.noise(p * 3.1 + Vector((seed, 5, 2)))
        v.co = Vector((x + p.x * r * k, y + p.y * r * k, z + p.z * r * k * ez))
    return _finish(name, bm, m, 0, smooth=True, grain=None)


def macun(name, p, q, r, m, seed=0, n=40, pur=.55):
    """p->q boyunca elle surulmus, kalinligi degisen macun/alci fitili."""
    p, q = Vector(p), Vector(q)
    d = (q - p).normalized(); u = d.orthogonal().normalized(); v = d.cross(u)
    R = []
    for i in range(n + 1):
        t = i / n; c = p.lerp(q, t); L = (q - p).length * t
        g = r * (1 + pur * 1.6 * noise.noise(Vector((L * 38, seed * 5.1, 0))) + pur * noise.noise(Vector((L * 120, seed, 4)))) * min(1, .25 + 6 * min(t, 1 - t))
        R.append([c + (u * math.cos(2 * math.pi * k / 10) + v * math.sin(2 * math.pi * k / 10)) * g * (1 + .35 * noise.noise(Vector((L * 60, k * .9, seed)))) for k in range(10)])
    return loft(name, R, m)


def polar(poly, c, n=96, smooth=2):
    """Yildiz bicimli konturu merkezden esit acilarla yeniden ornekler (loft kesitleri birbirine denk gelsin)."""
    r = []
    P = [Vector(p) - Vector(c) for p in poly]
    for i in range(n):
        a = 2 * math.pi * i / n
        d = Vector((math.cos(a), math.sin(a)))
        best = 0
        for p, q in zip(P, P[1:] + P[:1]):
            e = q - p
            den = d.x * e.y - d.y * e.x
            if abs(den) < 1e-12:
                continue
            t = (p.x * e.y - p.y * e.x) / den
            u = (p.x * d.y - p.y * d.x) / den
            if t > 0 and -1e-9 <= u <= 1 + 1e-9:
                best = max(best, t)
        r.append(best)
    for _ in range(smooth):
        r = [(r[i - 1] + 2 * r[i] + r[(i + 1) % n]) / 4 for i in range(n)]
    return [(c[0] + r[i] * math.cos(2 * math.pi * i / n), c[1] + r[i] * math.sin(2 * math.pi * i / n)) for i in range(n)]


def egri(pts, k=10):
    """Catmull-Rom: hortum gibi yumusak egriler icin ara noktalar."""
    P = [Vector(p) for p in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(k):
            t = i / k
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-2]]


def hortum(name, pts, r, m, k=10):
    return tube(name, egri(pts, k), r, m, bend=.0005, res=5)


def kes(o, *cutters):
    """o - kesiciler. Sonuc tek temiz mesh; kesiciler silinir."""
    for i, c in enumerate(cutters):
        b = o.modifiers.new(f"kes{i}", "BOOLEAN")
        b.operation = "DIFFERENCE"; b.object = c; b.solver = "EXACT"
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    for c in cutters:
        bpy.data.objects.remove(c, do_unlink=True)
    for p in me.polygons:
        p.use_smooth = True
    try:
        me.set_sharp_from_angle(angle=math.radians(35))
    except AttributeError:
        pass
    return o


def pah(o, w, seg=3, ang=40):
    b = o.modifiers.new("Bevel", "BEVEL")
    b.width = w; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = math.radians(ang); b.harden_normals = True
    return o


def rozet(name, x, z, r, m="krom_eski", y=0, h=.012):
    """Duvar rozeti (kubbeli)."""
    return lathe(name, [(r, 0), (r, .002), (r * .93, h * .55), (r * .7, h * .9), (r * .45, h), (0, h)], m, (x, y, z), "y", 40)


def kose_profili(name, p0, p1, sx, sy, m="pvc_profil", r=.0055):
    """Fayans dis kosesindeki yuvarlak PVC profil. sx, sy: kosenin duvar icine dogru yonu."""
    k = r * .68
    a = (p0[0] + sx * k, p0[1] + sy * k, p0[2]); b = (p1[0] + sx * k, p1[1] + sy * k, p1[2])
    return tube(name, [a, b], r, m, res=4)


def kabartma(name, x0, y0, x1, y1, z, m, amp=.003, step=.010, seed=0):
    """Elle cekilmis siva tavan: asagi bakan, gercek kabartmali yuzey."""
    bm = bmesh.new()
    nx, ny = max(2, round((x1 - x0) / step)), max(2, round((y1 - y0) / step))
    V = []
    for i in range(nx + 1):
        row = []
        for j in range(ny + 1):
            x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
            p = Vector((x, y, seed))
            q = Vector((x * 1.0 + .06 * noise.noise(p * 6), y * 2.1, seed + 9))     # mala izi: tek yonde uzamis
            kat = noise.noise(p * 7) + .45 * noise.noise(p * 19)                     # kalkmis boya: keskin kenarli basamak
            d = noise.noise(p * 3.2) * .5 + noise.noise(q * 8) * .45 + max(0, noise.noise(q * 17) - .08) * 1.5 + max(0, noise.noise(p * 31) - .1) * 1.1
            d += .40 * min(1, max(0, (kat - .22) / .05))
            row.append(bm.verts.new((x, y, z - amp * (1.2 + d))))
        V.append(row)
    for i in range(nx):
        for j in range(ny):
            bm.faces.new([V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]])
    bm.normal_update()
    return _finish(name, bm, m, 0, smooth=True, grain=None)


def ampul(name, x, y, z, power, color=(1, .975, .94), up=False, r=.03):
    """Soguk beyaz ampul + gercek isik. z: ampul merkezi, up: duyu altta."""
    s = -1 if up else 1
    prof = [(0, -.034)] + [(r * math.sin(math.radians(a)), -r * math.cos(math.radians(a))) for a in range(12, 132, 12)] + [(.015, .034), (.0135, .048), (0, .048)]
    b = lathe(name + "_ampul", [(q, z + s * k) for q, k in prof], "lamp_white", (x, y, 0), seg=40)
    b.visible_shadow = False
    li = bpy.data.lights.new(name + "_isik", "POINT"); li.energy = power; li.color = color; li.shadow_soft_size = r
    o = bpy.data.objects.new(name + "_isik", li)
    o.matrix_world = lib._stack[-1] @ Matrix.Translation((x, y, z))
    lib._coll[-1].objects.link(o)


# ---------------------------------------------------------------- klozet
def oturak_konturu(hw=.172, hb=.141, yb=.294, ym=.53, yf=.754, r=.026):
    """Klozet kapagi: arkasi duz ve genis, yanlari hafif acilan, onu elips."""
    a = [(i * (hb - r) / 4, yb) for i in range(4)] + yay(hb - r, yb + r, r, -90, -8, 6)
    y0 = a[-1][1]
    a += [(a[-1][0] + (hw - a[-1][0]) * math.sin(math.pi / 2 * i / 14) ** 1.15, y0 + (ym - y0) * i / 14) for i in range(1, 14)]
    a += [(hw * math.cos(math.radians(t)) ** .97, ym + (yf - ym) * math.sin(math.radians(t))) for t in [i * 90 / 24 for i in range(24)]] + [(0, yf)]
    return yari(a)


def rezervuar_kesiti(hw, yf, y0=.020, bow=.013, r=.013):
    """Ust gorunus: duz arka/yanlar, keskin on koseler, hafif bombeli on yuz. yf: on kosedeki derinlik."""
    a = [(i * (hw - .012) / 4, y0) for i in range(4)] + yay(hw - .012, y0 + .012, .012, -90, 0, 4)
    a += [(hw, y0 + .012 + (yf - r - y0 - .012) * i / 6) for i in range(1, 6)] + yay(hw - r, yf - r, r, 0, 78, 6)
    x1, y1 = a[-1]
    b = lambda x: bow * (1 - (x / x1) ** 2)
    a += [(x1 * (1 - i / 12), y1 + b(x1 * (1 - i / 12))) for i in range(1, 13)]
    return yari(a)


def klozet():
    """Rezervuarli klozet. x=0 eksen, y duvardan odaya, on ucu y=.772. Olcu: foto 21 + 25 ucgenlemesi."""
    c = "vitrifiye"
    # canak + ayak: tek parca, zeminden kenara (ayak one dogru hafif acilir, canak alti ayaga sert doner)
    R = [(0, .101, .10, .47, .668, 3.4, 2.4), (.012, .1035, .10, .47, .671, 3.4, 2.4), (.03, .101, .10, .47, .664, 3.4, 2.4), (.09, .098, .10, .47, .650, 3.2, 2.35),
         (.16, .0965, .09, .47, .641, 3.2, 2.3), (.215, .098, .08, .47, .640, 3.1, 2.25), (.255, .105, .06, .46, .650, 3.0, 2.15), (.285, .121, .045, .46, .675, 3.0, 2.1),
         (.312, .144, .038, .46, .711, 3.0, 2.05), (.335, .163, .035, .46, .742, 3.1, 2.0), (.353, .1755, .035, .465, .762, 3.2, 2.0), (.366, .1805, .035, .47, .770, 3.2, 2.0),
         (.380, .1825, .035, .47, .7735, 3.2, 2.0), (.3885, .1815, .036, .47, .7725, 3.2, 2.0), (.393, .178, .040, .47, .7685, 3.2, 2.0), (.3945, .170, .05, .47, .759, 3.2, 2.0)]
    rings = []
    for z, hw, yb, ym, yf, nb, nf in R:
        q = oval(z, hw, yb, ym, yf, nb, nf)
        w = min(1, max(0, (z - .22) / .12))      # ustte arka taraf (rezervuar oturagi) daha dar
        rings.append([Vector((p.x * (1 - w * .26 * yumus(0, 1, (.45 - p.y) / .24)), p.y, p.z)) for p in q])
    loft("Klozet_canak", rings, c)
    for s in (-1, 1):                            # yan vida delikleri
        cyl("Klozet_vida_deligi", (s * .0945, .50, .105), .0070, s * .0060, "delik_siyah", "x", 20, 0)
        lathe("Klozet_vida_halka", [(.0072, .001), (.0098, .0012), (.0102, -.001)], c, (s * .1003, .50, .105), "x", 20)
    loft("Klozet_taban_derz", [oval(.0006, .1055, .096, .47, .675, 3.4, 2.4), oval(.0035, .1022, .099, .47, .670, 3.4, 2.4)], mat("derz_kirli", "#8d877a", .8, var=.2), False, False)

    # oturak halkasi + kapak (kapali)
    K = oturak_konturu(.1745, .142, .296, .53, .757); m = "klozet_kapak"; o = (0, .52)
    loft("Klozet_oturak", [kat(ice(K, e), .3965 + z) for e, z in ((.005, 0), (.0015, .001), (0, .004), (0, .011), (.0015, .0145), (.005, .0165))] + [kat(K, .4128, .5, o)], m)
    K = oturak_konturu()
    loft("Klozet_kapak", [kat(ice(K, e), .4150 + z) for e, z in ((.006, 0), (.002, .0012), (0, .005), (0, .0115), (.0012, .0155), (.0042, .0188), (.0095, .0206), (.0170, .0213))] + [kat(K, .4363 + .0022 * (1 - f * f), f, o) for f in (.80, .60, .38, .16)], m)
    for s in (-1, 1):
        cyl("Klozet_mentese", (s * .078 - .019, .2865, .4085), .0085, .038, m, "x", 24, .002)
        cyl("Klozet_mentese_ayak", (s * .078, .2865, .394), .010, .012, m, "z", 24, .001)

    # rezervuar: ust ve alt kusak, yanlari disa bombeli
    S = [(.3942, .112, .192), (.397, .118, .198), (.402, .121, .200), (.4235, .1290, .203), (.4265, .1312, .2050), (.4295, .1298, .2036), (.46, .1450, .207), (.50, .1600, .210), (.545, .1705, .212), (.59, .1762, .2125),
         (.63, .1770, .212), (.664, .1748, .2105), (.6675, .1770, .2127), (.673, .1770, .2127), (.700, .1738, .2100), (.7035, .170, .206)]
    loft("Klozet_rezervuar", [kat(rezervuar_kesiti(hw, yf), z) for z, hw, yf in S], c)
    T = [(.7050, .172, .208), (.7062, .1768, .2140), (.7090, .1785, .2158), (.7215, .1785, .2158), (.7265, .1772, .2145), (.7298, .1740, .2110), (.7315, .1685, .2055)]
    tepe = lambda x, y: .7315 + .034 * (1 - yumus(.60, 1.20, math.hypot(x / .172, (y - .045) / .135)))
    P = rezervuar_kesiti(.1685, .2055)
    loft("Klozet_rezervuar_kapagi", [kat(rezervuar_kesiti(hw, yf), z) for z, hw, yf in T] + [kat(P, tepe, f, (0, .112)) for f in (.965, .925, .88, .83, .77, .70, .62, .53, .43, .32, .20, .08)], c)
    with at(0, .128, 0, tepe(0, .128) - .0012), tilt("X", -3):
        lathe("Klozet_buton_halka", [(.0265, 0), (.0265, .0030), (.0250, .0048), (.0222, .0050), (.0212, .0025), (0, .0025)], "krom_eski")
        lathe("Klozet_buton", [(.0202, .0022), (.0202, .0085), (.0188, .0103), (.012, .0094), (0, .0088)], "krom_eski")
        box("Klozet_buton_ayrim", -.0192, -.0005, .0092, .0192, .0005, .0106, "delik_siyah", 0)


def klozet_suyu():
    """Rezervuarin yanindaki ara musluk (beyaz-krom kapak) + ustte kirecli eski cikis + siyah dirsek ve hortumlar. +x klozete dogru."""
    h = mat("rakor_kirecli", "#b3ab93", .75, var=.15, bump=.0010, bump_scale=130)
    topak("Klozet_ust_cikis_harci", 0, .006, .381, .0205, h, 3, .85, 3)
    cyl("Klozet_ust_rakor", (0, .010, .379), .0115, .020, "krom_mat", "y", 6, .001)
    tube("Klozet_siyah_dirsek", [(0, .024, .379), (0, .040, .377), (0, .041, .340)], .0098, "hortum_siyah", bend=.012)
    cyl("Klozet_dirsek_bilezik", (0, .041, .334), .0112, .0085, "krom_eski", "z", 24, .001)
    tube("Klozet_ara_boru", [(0, .041, .336), (0, .038, .300), (0, .032, .268)], .0080, "hortum_siyah", bend=.02)
    rozet("Klozet_musluk_rozet", 0, .255, .022)
    cyl("Klozet_musluk_govde", (0, .008, .255), .0105, .032, "krom_eski", "y", 24)
    lathe("Klozet_musluk_baslik", [(.0095, 0), (.0180, .0015), (.0205, .0050), (.0205, .0165), (.0185, .0195), (.0150, .0200), (.0135, .0185), (0, .0180)], "krom_mat", (0, .040, .252), "y", 28)
    cyl("Klozet_musluk_vida", (0, .0578, .252), .0036, .0010, "delik_siyah", "y", 16, 0)
    cyl("Klozet_musluk_cikis", (.008, .030, .264), .0062, .030, "krom_eski", "x", 20, .001)
    cyl("Klozet_musluk_somun", (.028, .030, .264), .0088, .012, "krom_eski", "x", 6, .001)
    hortum("Klozet_spiral_hortum", [(.038, .030, .264), (.075, .034, .262), (.130, .046, .285), (.185, .066, .345), (.212, .080, .398), (.224, .085, .425)], .0060, "hortum_siyah")
    hortum("Klozet_ust_hortum", [(.006, .040, .384), (.030, .043, .396), (.080, .046, .392), (.140, .046, .372), (.200, .048, .345), (.262, .055, .325)], .0060, "hortum_siyah")


# ---------------------------------------------------------------- lavabolar
def lavabo_govde(name, dis, ic, c, zt, derin, alt, gider_y, ledge=.007, rg=.031, esik=(.055, .095)):
    """dis/ic: ust gorunus konturlari (polar ornekli). alt: [(z, yan olcek, on olcek)] alttan uste.
    Kenar yuvarlak kabarik; genis yerde (batarya arkasi) 'ledge' kadar cukur sabunluk duzlugu, dar yerde dogrudan canaga doner.
    Doner: canagin arka orta kesiti [(y, z)] -> tasma deligi yuzeye tam otursun."""
    n = len(dis)
    yc = c[1]
    rings = []
    for dz, sx, sf in alt:
        rings.append([Vector((x * sx, yc + (y - yc) * sf if y > yc else yc + (y - yc) * min(1, sf + .55 * (1 - sf)) if dz < alt[-1][0] - .2 else (yc + (y - yc) * sf if y > yc else y), zt + dz)) for x, y in dis])
    gen = [max(1e-6, math.hypot(x - xi, y - yi)) for (x, y), (xi, yi) in zip(dis, ic)]
    cuk = [ledge * yumus(*esik, L) for L in gen]
    for _ in range(14):                          # koselerde kirisik olmasin
        cuk = [(cuk[i - 1] + 2 * cuk[i] + cuk[(i + 1) % n]) / 4 for i in range(n)]

    def ins(e, pay, z=None):
        r = []
        for (x, y), (xi, yi), L, k in zip(dis, ic, gen, cuk):
            q = min(e, pay * L)
            zz = z if z is not None else -k * yumus(.013, .032, q) - .0055 * (1 - k / ledge) * max(0, (q - .012) / max(.004, L - .012)) ** 2
            r.append(Vector((x + (xi - x) * q / L, y + (yi - y) * q / L, zt + zz)))
        return r
    rings += [ins(0, 0, -.012), ins(.0015, .04, -.0065), ins(.0045, .10, -.0025), ins(.0090, .20, -.0005), ins(.0130, .30, 0)]
    for e, pay in ((.018, .40), (.022, .49), (.026, .58), (.030, .67), (.034, .75), (.045, .83), (.070, .91), (.2, 1)):
        rings.append(ins(e, pay))
    zi = [p.z - zt for p in rings[-1]]           # canak agzi
    daire = [(rg * math.cos(2 * math.pi * i / n), gider_y + rg * math.sin(2 * math.pi * i / n)) for i in range(n)]
    arka = [(rings[-1][3 * n // 4].y, rings[-1][3 * n // 4].z)]
    for f, d in ((.992, .012), (.975, .040), (.950, .095), (.910, .20), (.845, .38), (.750, .58), (.61, .76), (.45, .885), (.30, .955), (.14, .992), (0, 1)):
        rings.append([Vector((u + (x - u) * f, v + (y - v) * f, zt + zi[i] * (1 - d) - (ledge + derin) * d)) for i, ((x, y), (u, v)) in enumerate(zip(ic, daire))])
        arka.append((rings[-1][3 * n // 4].y, rings[-1][3 * n // 4].z))
    loft(name, rings, "vitrifiye")
    return arka


def yuzeyde(arka, z):
    """Canagin arka orta kesitinde z yuksekligindeki nokta ve yuzey normalinin X ekseni acisi (tilt icin)."""
    for (y0, z0), (y1, z1) in zip(arka, arka[1:]):
        if z0 >= z >= z1 and z0 > z1:
            t = (z0 - z) / (z0 - z1)
            return y0 + (y1 - y0) * t, -math.degrees(math.atan2(z0 - z1, y1 - y0))
    return arka[0][0], -45


def gider(name, y, z, r=.0318):
    """Krom sifon suzgeci."""
    with at(0, y, 0, z):
        lathe(name + "_suzgec", [(r, 0), (r, .0022), (r * .92, .0034), (r * .74, .0022), (r * .66, .0010), (0, .0006)], mat("suzgec_gri", "#83868a", .38, metal=.8, var=.08))
        for i in range(7):
            a = 2 * math.pi * i / 6
            q = 0 if i == 6 else r * .42
            cyl(f"{name}_delik{i}", (q * .82 * math.cos(a), q * .82 * math.sin(a), .0004), .0031, .0012, "delik_siyah", "z", 16, 0)


def ayakli_lavabo(zt=.858):
    """Tam ayakli 55x50 lavabo. y=0 duvar, on uc y=.4975. Kontur, gider ve tasma yeri foto 14 + 15 ucgenlemesinden (simetrik)."""
    dis = yari([(0, .003), (.12, .003), (.236, .003), (.2455, .0055), (.2490, .012), (.2500, .025), (.2505, .055), (.2530, .080), (.2580, .105), (.2640, .140), (.2700, .178), (.2740, .212), (.2755, .245), (.2740, .275), (.2685, .305),
                (.2580, .335), (.2410, .365), (.2180, .396), (.1900, .425), (.1580, .4505), (.1310, .4660), (.1050, .4785), (.0700, .4890), (.0350, .4955), (0, .4975)])
    ic = yari([(0, .126), (.064, .1275), (.128, .134), (.183, .150), (.218, .1645), (.238, .183), (.2465, .205), (.2475, .230), (.2400, .268), (.2200, .320), (.1890, .3685), (.1500, .404), (.1050, .4270), (.0750, .4395), (.0370, .4480), (0, .4500)])
    c = (0, .26)
    D, I = polar(dis, c, 144, 1), polar(ic, c, 144, 3)
    alt = [(-.236, .33, .30), (-.223, .41, .39), (-.200, .53, .50), (-.158, .68, .655), (-.115, .79, .765), (-.068, .905, .900), (-.040, .970, .968), (-.022, 1, 1)]     # alt siluet: foto 27 + 15
    gy, dr = .200, .157
    arka = lavabo_govde("Lavabo_canak", D, I, c, zt, dr, alt, gy)
    gider("Lavabo_gider", gy, zt - .007 - dr + .0004)
    # batarya deligi (kullanilmiyor, tapali, pas izi) ve tasma deligi
    with at(0, .067, 0, zt - .0070):
        lathe("Lavabo_delik_pas", [(.0205, .0002), (.018, .0006), (.010, .0008), (0, .0008)], mat("pas_halesi", "#c9b3a2", .35, coat=.3, var=.08))
        lathe("Lavabo_delik_ic", [(.0098, .0006), (.0090, .0013), (0, .0010)], "pas")
    zo = zt - .049; yo, ao = yuzeyde(arka, zo)
    with at(0, yo, 0, zo), tilt("X", ao):
        lathe("Lavabo_tasma_halka", [(.0135, -.004), (.0135, .0006), (.0118, .0022), (.0090, .0018), (.0082, 0), (0, 0)], mat("tasma_seramik", "#cfcaba", .2, coat=.4))
        cyl("Lavabo_tasma_delik", (0, .0008, .0003), .0066, .0008, "delik_siyah", "z", 24, 0)
    # ayak
    k = (zt - .190) / .668
    K = [(0, .094, .10, .342), (.010, .096, .10, .344), (.022, .092, .10, .340), (.12, .086, .10, .344), (.30, .084, .10, .353), (.48, .088, .095, .367), (.60, .098, .09, .383), (.640, .104, .085, .391), (.668, .110, .08, .400)]
    loft("Lavabo_ayak", [oval(z * k, hw, yb, .200, yf, 5, 2.4) for z, hw, yb, yf in K], "vitrifiye")
    loft("Lavabo_ayak_derz", [oval(.0006, .100, .094, .200, .349, 5, 2.4), oval(.004, .0955, .098, .200, .3435, 5, 2.4)], "silikon_beyaz", False, False)


def lavabo_bataryasi(z=1.022):
    """Duvardan iki volanli eski tip batarya, ortada donen ince musluk ucu."""
    for s in (-1, 1):
        x = s * .0735
        lathe("Batarya_rozet", [(.031, 0), (.031, .003), (.028, .006), (.0175, .034), (.0165, .038), (0, .038)], "krom_eski", (x, 0, z), "y", 40)
        with at(x, .036, 0, z), tilt("X", -34):
            cyl("Batarya_rakor", (0, 0, 0), .0125, .020, "krom_eski", "y", 6, .001)
            cyl("Batarya_boyun", (0, .018, 0), .0105, .030, "krom_eski", "y", 28)
            lathe("Batarya_volan", [(.0110, 0), (.0135, .002), (.0125, .006), (.0132, .014), (.0158, .024), (.0158, .029), (.0135, .0325), (.008, .0335), (0, .0325)], "krom_eski", (0, .046, 0), "y", 16)
    yb, zb = .056, z - .020
    cyl("Batarya_govde", (-.0735, yb, zb), .0095, .147, "krom_eski", "x", 28)
    lathe("Batarya_orta", [(.0095, -.018), (.0150, -.014), (.0165, 0), (.0150, .014), (.0095, .018)], "seffaf_plastik", (0, yb, zb), "x", 28)
    cyl("Batarya_somun", (0, yb, zb + .0160), .0125, .012, "krom_eski", "z", 6, .001)
    cyl("Batarya_conta", (0, yb, zb + .0315), .0118, .019, "krem_plastik", "z", 28, .002)
    # musluk ucu: saga (kuzeye) 25 derece donuk, once yukselip duz giden, ucu asagi kivrik boru (foto 14 + 15'ten profil)
    ux, uy = -.419, .908
    u = egri([(ux * L, yb + uy * L, zb + q) for L, q in ((0, .040), (.001, .052), (.012, .0640), (.045, .0695), (.090, .0735), (.130, .0735), (.153, .0665), (.1655, .0500), (.1695, .034))], 6)
    tube("Batarya_uc", u, .0072, "krom_eski", bend=.0005, res=6)
    lathe("Batarya_perlator", [(.0085, 0), (.0104, .002), (.0104, .018), (.0088, .021), (0, .021)], "krom_eski", (ux * .1700, yb + uy * .1700, zb + .019), "z", 28)


def el_lavabosu(zt=.873):
    """WC'deki kucuk duvara asma lavabo + beyaz sifon borusu + sari vana."""
    W, D_ = .173, .292
    dis = [(p.x, p.y) for p in oval(0, W, .003, .115, D_ - .020, 30, 3.6, .020, 160)]
    ic = [(p.x * (1 - .13 * max(0, .16 - p.y) / .11), p.y) for p in oval(0, .150, .040, .165, D_ - .034, 2.0, 2.6, .008, 96)]
    c = (0, .155)
    D, I = polar(dis, c, 144, 0), polar(ic, c, 144, 2)
    alt = [(-.150, .16, .14), (-.146, .22, .20), (-.132, .35, .33), (-.110, .53, .50), (-.085, .70, .67), (-.060, .845, .81), (-.040, .93, .90), (-.026, .975, .955), (-.018, .993, .985), (-.012, 1, 1)]
    arka = lavabo_govde("WC_Lavabo_canak", D, I, c, zt, .090, alt, .132, .005, .030, (0, .001))
    gider("WC_Lavabo_gider", .132, zt - .0946, .0308)
    zo = zt - .0245; yo, ao = yuzeyde(arka, zo)
    with at(0, yo, 0, zo), tilt("X", ao):
        cyl("WC_Lavabo_tasma", (0, 0, 0), .0085, .0036, "delik_siyah", "z", 24, 0)
    # sifon: rakor + boru, ucu egik ve acik
    lathe("WC_Sifon_rakor", [(.026, 0), (.027, .003), (.027, .022), (.021, .026), (.019, .034)][::-1], "pvc_white", (0, .155, zt - .182), "z", 28)
    lathe("WC_Sifon_somun", [(0, 0), (.0215, 0), (.0225, .002), (.0225, .016), (.0205, .019), (0, .019)], "pvc_white", (0, .155, zt - .200), "z", 16)
    tube("WC_Sifon_boru", [(0, .155, zt - .185), (0, .152, zt - .240), (.004, .138, zt - .290), (.010, .112, zt - .338)], .0175, "pvc_white", bend=.03)
    with at(.0102, .1112, 0, zt - .3393), tilt("X", -28):
        cyl("WC_Sifon_agiz", (0, 0, -.0012), .0145, .002, "delik_siyah", "z", 28, 0)
    o = box("WC_Sifon_vana", .018, .118, zt - .286, .050, .154, zt - .240, "yellow_plastic", .004, 3)
    box("WC_Sifon_vana_kol", .024, .124, zt - .300, .044, .144, zt - .2865, "yellow_plastic", .003, 3)


def wc_musluk(z=1.086):
    """El lavabosu ustundeki tek musluk."""
    rozet("WC_Musluk_rozet", 0, z, .027, h=.014)
    cyl("WC_Musluk_govde", (0, .010, z), .0105, .032, "krom_eski", "y", 28)
    lathe("WC_Musluk_gobek", [(0, -.019), (.010, -.017), (.0145, -.008), (.015, 0), (.0135, .010), (.0095, .016), (.0095, .022)], "krom_eski", (0, .050, z), "z", 28)
    lathe("WC_Musluk_topuz", [(.0085, 0), (.0100, .003), (.0165, .008), (.0185, .015), (.0165, .022), (.010, .027), (0, .028)], "krom_eski", (0, .050, z + .021), "z", 28)
    tube("WC_Musluk_uc", egri([(0, .055, z - .006), (0, .074, z - .008), (0, .090, z - .018), (0, .096, z - .036), (0, .096, z - .056)], 6), .0072, "krom_eski", bend=.0005, res=6)
    cyl("WC_Musluk_uc_agiz", (0, .096, z - .060), .0088, .010, "krom_eski", "z", 24, .001)


# ---------------------------------------------------------------- ayna / raf / aksesuar
def cercevesiz_ayna():
    """35.5 x 52 kemerli ayna, 5 seffaf klips. x=0 eksen, z=0 alt kenar."""
    hw, h, zs, fl = .1775, .518, .403, .027
    zc = ((h * h - zs * zs) - (hw * hw - fl * fl)) / (2 * (h - zs))
    R = math.hypot(fl, h - zc)
    a0, a1 = math.asin((zs - zc) / R), math.acos(fl / R)
    yay = [(R * math.cos(a0 + (a1 - a0) * i / 18), zc + R * math.sin(a0 + (a1 - a0) * i / 18)) for i in range(19)]
    P = [(-hw, 0), (hw, 0)] + yay + [(-x, z) for x, z in yay[::-1]]
    plate("Ayna_cam_govde", P, .003, .0068, "cam_kenar", 0)
    k = .0012
    plate("Ayna_yuzey", [(x * (1 - k / hw), k + z * (1 - 2 * k / h)) for x, z in P], .00685, .0078, "mirror", 0)
    for x, z, g in ((0, h + .010, 0), (hw + .006, .249, 0), (-hw - .006, .249, 0), (.126, -.005, 0), (-.126, -.005, 0)):
        box("Ayna_klips", x - .008, .0008, z - .0075, x + .008, .0125, z + .0075, "seffaf_plastik", .002, 3)
        cyl("Ayna_klips_vida", (x, .0122, z), .0036, .0022, "krom_mat", "y", 16, .0005)


def kose_rafi(ad, z, r=.186, delikli=False):
    """Yerel eksen: kose (0,0), +x ve -y duvar boyunca. Ceyrek daire plastik raf + dantel konsollar."""
    n = 28
    Y = [(r * math.cos(math.pi / 2 * i / n), -r * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    def kontur(e):
        k = .0015 + max(0, e - .004) * .5
        q = [(max(k, x - e * x / r), min(-k, y - e * y / r)) for x, y in Y]
        return [(k, -k)] + q
    lp = []
    for z0, e in ((-.017, .006), (-.0165, .003), (-.014, .0005), (-.007, 0), (-.002, .0008), (0, .004), (-.0006, .010), (-.0045, .013)):
        lp.append([Vector((x, y, z + z0)) for x, y in kontur(e)])
    o = loft(f"{ad}_tabla", lp, "raf_plastik")
    if delikli:
        for i in range(4):
            for j in range(4):
                if i + j < 6:
                    with at(.034 + i * .018 + (j % 2) * .004, -.034 - j * .018, 45):
                        box(f"{ad}_su_deligi", -.0065, -.0022, z - .0044, .0065, .0022, z - .0040, "delik_siyah", 0)
    # altta koseye dogru daralan kafes konsol (ceyrek koni) + duvar klipsleri
    kafes(f"{ad}_kafes", z - .016, .112, .010, .078)
    for d in (0, 1):
        with at(0, 0, -90 if d else 0):
            y0, y1 = (.0005, .020) if d else (-.020, -.0005)
            box(f"{ad}_klips{d}", .086, y0, z - .057, .110, y1, z - .044, "raf_plastik", .002)


def kafes(ad, z0, r0, r1, h, m="raf_plastik", k=12, seg=9):
    """Ceyrek koni ustunde iki yonlu capraz citalar, ust ve yan kenar bantlariyla; tek egri nesnesi."""
    def nokta(u, t):
        """u: 0..1 aci, t: 0..1 yukaridan asagi"""
        a = math.pi / 2 * (.02 + .96 * min(1, max(0, u)))
        r = r0 + (r1 - r0) * t ** .8
        return (r * math.cos(a), -r * math.sin(a), z0 - h * t)
    L = []
    for i in range(-k, k + 1):
        for s in (1, -1):
            q = []
            for j in range(seg * 3 + 1):
                t = j / (seg * 3)
                u = i / k + t * .9 if s > 0 else 1 - i / k - t * .9
                if 0 <= u <= 1:
                    q.append(nokta(u, t))
            if len(q) > 1:
                L.append((q, .0028))
    for t, w in ((0, .0036), (.45, .0030), (.98, .0036)):
        L.append(([nokta(i / 16, t) for i in range(17)], w))
    for u in (0, 1):
        L.append(([nokta(u, j / 12) for j in range(13)], .0024))
    cu = bpy.data.curves.new(ad, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1; cu.bevel_resolution = 2
    for q, w in L:
        sp = cu.splines.new("POLY"); sp.points.add(len(q) - 1)
        for p, v in zip(sp.points, q):
            p.co = (*v, 1); p.radius = w
        sp.use_smooth = True
    o = bpy.data.objects.new(ad, cu)
    lib._coll[-1].objects.link(o)
    o.matrix_world = lib._stack[-1].copy()
    cu.materials.append(M(m))
    return o


def cerceveli_ayna():
    """WC aynasi: beyaz plastik cerceve, keskin pahli profil, omuzlu basik kemer. z=0 alt kenar, x=0 eksen."""
    W, H_, rise = .184, .474, .106

    def k(e, y):
        a, zt, rr = W - e, H_ - e, rise - e * .62
        us = 2 / 2.35
        kem = [(math.copysign(abs(math.cos(t)) ** us, math.cos(t)) * a, zt - rr + rr * abs(math.sin(t)) ** us) for t in [math.pi * i / 44 for i in range(45)]]
        q = [(-a, e), (a, e)]
        ara = [(a, e + (kem[0][1] - e) * i / 6) for i in range(1, 6)]
        sol = [(-a, kem[-1][1] + (e - kem[-1][1]) * i / 6) for i in range(1, 6)]
        return [Vector((x, y, z)) for x, z in q + ara + kem + sol]
    loft("WC_Ayna_cerceve", [k(0, .0015), k(0, .0135), k(.0012, .0155), k(.0070, .0192), k(.0082, .0196), k(.0150, .0196), k(.0162, .0190), k(.0272, .0112), k(.0282, .0098)], "pvc_white", False, False)
    plate("WC_Ayna_cam", [(p.x, p.z) for p in k(.024, 0)], .0078, .0100, "mirror", 0)
    plate("WC_Ayna_arka", [(p.x, p.z) for p in k(.004, 0)], .0012, .0072, "pvc_white", 0)


def yuksek_petek(w, h, y0=.022, y1=.098):
    """Kiris altina asilmis celik panel petek: yuvarlak kose bordur, ince dikey oluklar, ustte damga sirasi. x=0 kuzey ucu."""
    m = mat("petek_krem", "#ece9de", .27, coat=.35)
    k = lambda e, y: [Vector((x, y, z)) for x, z in rrect(e, e, w - e, h - e, .018 - min(.012, e * .6), 6)]
    # sac kabuk: yan kapaklar + kivrik on bordur
    loft("Petek_kabuk", [k(.002, y0 + .010), k(0, y0 + .013), k(0, y1 - .005), k(.0015, y1 - .0015), k(.005, y1), k(.0078, y1 - .0008), k(.0092, y1 - .0040), k(.0098, y1 - .0085)], m, True, False)
    # on yuz: 16 mm adimli ince oluk
    n = round((w - .05) / .0163); p = (w - .05) / n; yy = y1 - .0068
    prof = [(.0095, yy)]
    for i in range(n):
        x = .025 + i * p
        prof += [(x + p * .12, yy), (x + p * .34, yy + .0016), (x + p * .66, yy + .0016), (x + p * .88, yy)]
    prof += [(w - .0095, yy), (w - .0095, yy - .003), (.0095, yy - .003)]
    prism("Petek_oluklu_yuz", prof, .050, h - .085, m, .0004, 1, grain=None)
    box("Petek_yuz_ust", .0095, yy - .003, h - .0855, w - .0095, yy + .0003, h - .0095, m, .0008)
    box("Petek_yuz_alt", .0095, yy - .003, .0095, w - .0095, yy + .0003, .0505, m, .0008)
    for i in range(n // 2):
        x = .025 + (i * 2 + 1) * p
        with at(x, yy, 0, h - .046):
            plate("Petek_damga", [(.0062 * math.cos(2 * math.pi * j / 20), .0042 * math.sin(2 * math.pi * j / 20)) for j in range(20)], .0002, .0020, mat("petek_damga", "#cfccc0", .35, coat=.2), .0008, 2)
    # yan yariklar, kor tapalar, purjor
    for x, s in ((0, -1), (w, 1)):
        for j in range(3):
            box("Petek_yan_yarik", x - s * .001, y0 + .026 + j * .015, h - .085, x + s * .0004, y0 + .032 + j * .015, h - .045, "delik_siyah", 0)
        cyl("Petek_kor_tapa", (x - s * .001, .066, .052), .0145, s * .011, "krom_mat", "x", 6, .001)
        cyl("Petek_tapa_ici", (x + s * .009, .066, .052), .006, s * .0015, "delik_siyah", "x", 6, 0)
    cyl("Petek_purjor", (.001, .066, h - .120), .0085, -.011, "krom_mat", "x", 20, .001)
    for x in (.09, w - .09):
        for z in (.10, h - .12):
            box("Petek_konsol", x - .013, .0005, z - .022, x + .013, y0 + .012, z + .022, m, .002)
    for z in (.052, h - .120):       # tesisata giden kisa borular
        tube("Petek_boru", [(w + .008, .066, z), (w + .032, .066, z), (w + .032, .0005, z)], .0085, m, bend=.012)
        rozet("Petek_boru_rozet", w + .032, z, .0185, m, h=.006)


def anahtar(ad, x, z, m="fildisi_plastik", tus="fildisi_tus", s=.0415):
    """Kabarik kare tuslu eski tip sivaustu anahtar."""
    plate(ad + "_govde", rrect(x - s, z - s, x + s, z + s, .009), .0005, .010, m, .003, 3)
    plate(ad + "_cerceve", rrect(x - s * .70, z - s * .70, x + s * .70, z + s * .70, .004), .0095, .0135, m, .0015, 2)
    with at(0, .0135, 0, z), tilt("X", 2.5):
        plate(ad + "_tus", rrect(x - s * .60, -s * .60, x + s * .60, s * .60, .003), -.002, .0045, tus, .002, 3)


def sabunluk():
    """Seramik sabunluk: ustte one tasan yarikli tutamak, altta bombeli dudakli tekne, onu acik. z=0 alt."""
    w = .154; hw = w / 2
    prof = [(.001, .006), (.004, .0015), (.012, 0), (.050, 0), (.064, .004), (.0745, .014), (.0785, .028), (.0745, .040), (.0625, .053), (.0520, .072), (.0485, .094), (.0525, .114), (.0640, .128), (.0750, .135), (.0785, .142),
            (.0785, .157), (.0745, .165), (.0660, .168), (.008, .168), (.001, .163)]
    P = [Vector(q) for q in prof]
    xs = [(-hw, .007), (-hw + .0012, .0030), (-hw + .0040, .0008), (-hw + .0075, 0)] + [(-hw + .0075 + (w - .015) * i / 14, 0) for i in range(1, 14)] + [(hw - .0075, 0), (hw - .0040, .0008), (hw - .0012, .0030), (hw, .007)]
    R = [[Vector((x, q.x + .0055 * (1 - (x / hw) ** 2) * (1 - yumus(.036, .060, q.y)), q.y)) for q in ice(P, e)] for x, e in xs]
    m = mat("seramik_sari", "#ebe8de", .09, coat=.6)
    g = loft("Sabunluk_govde", R, m)
    goz = plate("k1", rrect(-hw + .0135, .040, hw - .0135, .1335, .014, 8), .013, .16, None, 0)
    tekne = prism("k3", rrect(-hw + .0155, .013, hw - .0155, .0655, .014, 8), .0125, .060, None, 0)
    yarik = prism("k2", rrect(-.056, .015, .056, .0635, .017, 8), .120, .20, None, 0)
    kes(g, goz, tekne, yarik)
    pah(g, .0030, 3, 38)
    macun("Sabunluk_ust_derz", (-.071, .0012, .1685), (.071, .0012, .1685), .0020, "derz_kirli", 2)
    macun("Sabunluk_alt_derz", (-.069, .0012, .0010), (.069, .0012, .0010), .0018, "derz_kirli", 5)


# ---------------------------------------------------------------- dus
def dus_teknesi(x0, y0, xk, yk, xg, yN, zh=.080, w=.105):
    """x0,y0: dis bati/guney kenar; (xk,yk): kolon kosesi; xg: girinti duvari; yN: kuzey duvar."""
    t = tile_mat("dus_fayans", "floor_blue", off=(xk - .524, yN - .218))
    t2 = tile_mat("dus_fayans_kenar", "floor_blue", off=(x0 + .002, y0 + .13))
    e = .0005
    zt = .012
    dr = (x0 + .150, y0 + .160)
    delik = [(dr[0] + (.022 + .0045 * math.sin(3 * a) + .003 * math.cos(5 * a)) * math.cos(a), dr[1] + (.022 + .004 * math.cos(2 * a)) * math.sin(a)) for a in [-2 * math.pi * i / 22 for i in range(22)]]
    prism("Dus_zemin", [(x0 + w, y0 + w), (xg - e, y0 + w), (xg - e, yk - e), (xk - e, yk - e), (xk - e, yN - e), (x0 + w, yN - e)], .001, zt, t, 0, grain=None, holes=[delik])
    prism("Dus_gider_cukuru", [(dr[0] + .032 * math.cos(2 * math.pi * i / 20), dr[1] + .032 * math.sin(2 * math.pi * i / 20)) for i in range(20)], .0005, .0025, "delik_siyah", 0)
    prism("Dus_gider_pasi", [(dr[0] + .012 + .040 * math.cos(a) * (1 + .15 * math.sin(3 * a)), dr[1] + .012 + .036 * math.sin(a)) for a in [2 * math.pi * i / 24 for i in range(24)]],
          zt + .0001, zt + .0006, mat("pas_lekesi", "#6d6a5e", .55, var=.15), 0, holes=[[(dr[0] + (x - dr[0]) * 1.02, dr[1] + (y - dr[1]) * 1.02) for x, y in delik]])
    prism("Dus_set", [(x0, y0), (xg - e, y0), (xg - e, y0 + w), (x0 + w, y0 + w), (x0 + w, yN - e), (x0, yN - e)], .0005, zh, t2, .0008, 1, grain=None)
    # ust dis kenarda PVC profil: kosede gonyeli birlesir
    p = .0095
    for ad, a, b in (("bati", [(x0 - .0016, y0 - .0016), (x0 + p, y0 + p), (x0 + p, yN - e), (x0 - .0016, yN - e)], 0), ("guney", [(x0 - .0016, y0 - .0016), (xg - e, y0 - .0016), (xg - e, y0 + p), (x0 + p, y0 + p)], 0)):
        prism(f"Dus_profil_{ad}", a, zh - p, zh + .0018, "pvc_profil_kirli", .0016, 3)
    kose_profili("Dus_profil_dik", (x0, y0, .001), (x0, y0, zh - .010), 1, 1, "pvc_profil_kirli", .005)
    # duvar diplerinde silikon
    r = .004
    for i, (a, b) in enumerate((((x0 + w, yN - r / 2, zt), (xk, yN - r / 2, zt)), ((xk - r / 2, yN, zt), (xk - r / 2, yk, zt)), ((xk, yk - r / 2, zt), (xg, yk - r / 2, zt)), ((xg - r / 2, yk, zt), (xg - r / 2, y0 + w, zt)))):
        tube(f"Dus_silikon{i}", [a, b], r, "cimento", res=3)


def yer_suzgeci(x, y):
    s = .0455
    prism("Suzgec_harc", rrect(x - .064, y - .062, x + .066, y + .064, .006), .0003, .0016, "cimento", 0)
    prism("Suzgec_cerceve", rrect(x - s, y - s, x + s, y + s, .004), .0010, .0040, "krom_mat", .0008, 2)
    with at(x, y, 0, .0040):
        lathe("Suzgec_izgara", [(.037, 0), (.037, .0010), (.0345, .0016), (0, .0010)], "krom_mat")
        for i in range(-3, 4):
            L = math.sqrt(.031 ** 2 - (i * .0085) ** 2)
            box(f"Suzgec_yarik{i}", i * .0085 - .0021, -L, .0012, i * .0085 + .0021, L, .0019, "delik_siyah", 0)


def dus_bataryasi(z=.712):
    """Banyo bataryasi: iki ucta tombul volan, ortada one uzanan musluk ucu, ustte yon degistirici + kanca;
    el dusu kancada yatar, altin renkli spiral hortum batidan dolanir. +x bati. (Foto 19 ve 22'den.)"""
    c = "krom_eski"
    yb = .068
    for s in (-1, 1):
        lathe("Dus_batarya_rozet", [(.0335, 0), (.0335, .003), (.0310, .006), (.0215, .018), (.0200, .021), (0, .021)], c, (s * .075, 0, z), "y", 40)
        cyl("Dus_batarya_rakor", (s * .075, .019, z), .0168, .016, c, "y", 6, .001)
        tube("Dus_batarya_kol", [(s * .075, .034, z), (s * .075, yb - .004, z), (s * .050, yb, z)], .0128, c, bend=.02)
    lathe("Dus_batarya_govde", [(0, -.066), (.0195, -.066), (.0205, -.063), (.0205, -.034), (.0225, -.030), (.0238, -.018), (.0242, 0), (.0238, .018), (.0225, .030), (.0205, .034), (.0205, .063), (.0195, .066), (0, .066)], c, (0, yb, z), "x", 40)
    for s in (-1, 1):       # tombul silindir volanlar
        lathe("Dus_volan", [(.0150, 0), (.0150, .003), (.0200, .0035), (.0212, .0055), (.0214, .020), (.0206, .024), (.0206, .027), (.0214, .031), (.0210, .050), (.0190, .0555), (.0140, .0580), (.0125, .0570), (0, .0570)] if s > 0 else
              [(0, -.0570), (.0125, -.0570), (.0140, -.0580), (.0190, -.0555), (.0210, -.050), (.0214, -.031), (.0206, -.027), (.0206, -.024), (.0214, -.020), (.0212, -.0055), (.0200, -.0035), (.0150, -.003), (.0150, 0)], c, (s * .066, yb, z), "x", 32)
    # musluk ucu
    tube("Dus_musluk_ucu", egri([(0, yb + .008, z - .010), (0, yb + .036, z - .017), (0, yb + .066, z - .022), (0, yb + .084, z - .029), (0, yb + .090, z - .044)], 7), .0118, c, bend=.0005, res=8)
    lathe("Dus_musluk_perlator", [(.0108, 0), (.0130, .002), (.0130, .014), (.0116, .017), (0, .017)], c, (0, yb + .0905, z - .058), "z", 28)
    # yon degistirici + kanca
    cyl("Dus_kanca_boyun", (0, yb, z + .020), .0125, .020, c, "z", 28)
    lathe("Dus_yon_degistirici", [(.0055, 0), (.0055, .014), (.0085, .016), (.0095, .022), (.0080, .027), (0, .0285)], c, (0, yb + .020, z + .008), "y", 24)
    for s in (-1, 1):
        box("Dus_kanca", s * .013 - .004, yb - .013, z + .038, s * .013 + .004, yb + .013, z + .045, c, .002)
        box("Dus_kanca_disi", s * .013 - .004, yb + s * .0140 - .0025, z + .040, s * .013 + .004, yb + s * .0140 + .0025, z + .064, c, .002)
    # el dusu: sap kancada yatar, bas doguda asagi sarkar
    zz = z + .0565
    sap = egri([(.058, yb + .003, zz + .002), (.024, yb + .001, zz + .002), (-.010, yb, zz - .002), (-.040, yb + .002, zz - .020), (-.066, yb + .004, zz - .055), (-.087, yb + .005, zz - .102), (-.103, yb + .006, zz - .155), (-.114, yb + .006, zz - .196)], 8)
    n = len(sap) - 1
    R = []
    for i, p in enumerate(sap):
        d = (sap[min(n, i + 1)] - sap[max(0, i - 1)]).normalized()
        u = Vector((0, 1, 0)); v = d.cross(u).normalized()
        q = i / n
        rr = .0092 + .0032 * math.sin(math.pi * min(1, q * 1.15)) + .0040 * yumus(.82, 1, q)
        R.append([p + u * rr * math.cos(2 * math.pi * k / 24) + v * rr * .92 * math.sin(2 * math.pi * k / 24) for k in range(24)])
    loft("Dus_el_sapi", R, mat("dus_grisi", "#4c5154", .2, metal=.8))
    # bas: arkasi kubbeli, delikli yuzu asagi-iceri bakar
    with at(-.126, yb + .010, 0, zz - .226), tilt("Y", 24), tilt("X", -28):
        lathe("Dus_el_basi", [(0, -.0125), (.0265, -.0125), (.0290, -.0140), (.0325, -.0125), (.0345, -.0070), (.0340, .0010), (.0300, .0100), (.0225, .0180), (.0135, .0240), (.0100, .0290), (0, .0300)], mat("dus_basi", "#8d9496", .22, metal=.55))
        for k in range(3):
            for i in range([1, 6, 12][k]):
                a = 2 * math.pi * i / max(1, [1, 6, 12][k])
                cyl("Dus_basi_delik", (.0105 * k * math.cos(a), .0105 * k * math.sin(a), -.0131), .0012, .0010, "delik_siyah", "z", 8, 0)
    cyl("Dus_hortum_rakor_ust", (.056, yb + .003, zz + .002), .0108, .018, c, "x", 6, .001)
    cyl("Dus_hortum_rakor_alt", (-.026, yb - .002, z - .040), .0108, .024, c, "z", 6, .001)
    hortum("Dus_hortum", [(.072, yb + .003, zz + .002), (.112, yb - .002, zz - .010), (.180, yb - .012, zz - .066), (.250, yb - .030, zz - .165), (.292, yb - .044, zz - .295), (.292, yb - .050, zz - .430), (.246, yb - .050, zz - .565), (.165, yb - .048, zz - .640),
                          (.075, yb - .046, zz - .620), (.000, yb - .040, zz - .515), (-.042, yb - .030, zz - .375), (-.046, yb - .014, zz - .240), (-.034, yb - .004, zz - .145), (-.026, yb - .002, zz - .098)], .0068, "hortum_altin", 9)


def dus_askisi(z=1.635):
    m = "krem_plastik"
    plate("Dus_aski_taban", rrect(-.019, z - .032, .019, z + .028, .012), .0005, .007, m, .002, 3)
    for k in (-.022, .018):
        cyl("Dus_aski_vida", (0, .0068, z + k), .0035, .0018, "krom_mat", "y", 14, .0004)
    cyl("Dus_aski_kol", (0, .006, z), .0115, .026, m, "y", 28, .001)
    o = lathe("Dus_aski_catal", [(.013, -.016), (.0185, -.016), (.0205, .016), (.0150, .016), (.013, -.016)], m, (0, .046, z + .002), "z", 40)
    k = box("k", -.0105, .046, z - .05, .0105, .09, z + .05, None, 0)
    kes(o, k)


# ---------------------------------------------------------------- pencereler
def fayans_sove(ad, w, h, derin, t=.004):
    """Aciklik ici beyaz fayans kaplama + kenar profilleri."""
    m = tile_mat("sove_fayans", "tile_white", off=(.03, .012))
    e = .0006
    box(ad + "_sove_alt", e, -derin, e, w - e, -.0005, t, m, 0, grain=None)
    box(ad + "_sove_ust", e, -derin, h - t, w - e, -.0005, h - e, m, 0, grain=None)
    box(ad + "_sove_sol", e, -derin, t, t, -.0005, h - t, m, 0, grain=None)
    box(ad + "_sove_sag", w - t, -derin, t, w - e, -.0005, h - t, m, 0, grain=None)
    k = .0045
    for p0, p1 in (((k, 0), (k, h)), ((w - k, 0), (w - k, h)), ((0, k), (w, k)), ((0, h - k), (w, h - k))):
        tube(ad + "_profil", [(p0[0], -.0035, p0[1]), (p1[0], -.0035, p1[1])], .0055, "pvc_profil", res=4)


def naylon(ad, w, h, y, amp=.012, m="naylon_siyah", seed=3):
    """Bosluga gerili kirisik siyah naylon."""
    bm = bmesh.new()
    n = 44
    V = [[bm.verts.new((w * i / n, y - amp * (1.1 * (1 - abs(noise.noise(Vector((i * .035 + j * .012, j * .085 + i * .022, seed)))) * 2.4) ** 3 + .8 * noise.noise(Vector((i * .05, j * .04, seed + 5)))), h * j / n)) for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n):
            bm.faces.new([V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]])
    return _finish(ad, bm, m, 0, smooth=True, grain=None)


def cerceve(ad, x0, z0, x1, z1, w, y0, y1, dik, yatay, bevel=.004, w_alt=None, w_ust=None):
    """frame() gibi, ama yatay ve dikey kayitlarin asinmasi (malzemesi) ayri, koseler daha yuvarlak."""
    wa, wu = w_alt or w, w_ust or w
    box(ad + "_L", x0, y0, z0, x0 + w, y1, z1, dik, bevel, 3); box(ad + "_R", x1 - w, y0, z0, x1, y1, z1, dik, bevel, 3)
    box(ad + "_T", x0 + w - .0004, y0 + .0004, z1 - wu, x1 - w + .0004, y1 - .0004, z1 - .0003, yatay, bevel, 3, grain="x")
    box(ad + "_B", x0 + w - .0004, y0 + .0004, z0 + .0003, x1 - w + .0004, y1 - .0004, z0 + wa, yatay, bevel, 3, grain="x")


def kanat(ad, w, h, yuz, m, m2, t=.034, s=.046, g="cam_buzlu_sicak", kalin=False):
    """Mentese x=0, kanat 0..w, z 0..h. yuz=+1: oda yuzu yerel +y. Oda yuzunde bindirme dudagi."""
    cerceve(ad + "_dis", .010, .010, w - .010, h - .010, s - .010, min(-yuz * t * .5, 0), max(-yuz * t * .5, 0), m, m2, .004)
    cerceve(ad + "_ic", 0, 0, w, h, s, min(0, yuz * .020), max(0, yuz * .020), m, m2, .0065)
    k = s - .002
    frame(ad + "_cita", k, k, w - k, h - k, .010, min(-yuz * .013, -yuz * .003), max(-yuz * .013, -yuz * .003), m, .0035)
    y = yuz * .0035
    box(ad + "_cam", s - .006, y - .0015, s - .006, w - s + .006, y + .0015, h - s + .006, g, 0)
    # cevirmeli mandal: serbest kenarin ortasinda paslanmis pirinc plaka + kisa demir dil
    z = h * .52
    yy = yuz * .020
    plate(ad + "_mandal_plaka", rrect(w - .028, z - .021, w - .009, z + .021, .003), min(yy, yy + yuz * .0022), max(yy, yy + yuz * .0022), "pirinc_eski", .0008)
    for q in (-.014, .014):
        cyl(ad + "_mandal_vida", (w - .0185, yy + yuz * .0020, z + q), .0028, yuz * .0010, "demir_eski", "y", 12, .0003)
    cyl(ad + "_mandal_mil", (w - .0185, yy, z), .0050, yuz * .011, "pirinc_eski", "y", 20)
    a, b = yy + yuz * .0075, yy + yuz * .0112
    if kalin:       # WC: kisa kalin demir mandal, kanat kenarindan basamakli cikinti
        b = yy + yuz * .0150
        dil = [(w - .024, z - .010), (w + .001, z - .012), (w + .001, z - .036), (w + .0065, z - .036), (w + .0075, z - .013), (w + .0165, z - .010), (w + .0180, z), (w + .0165, z + .010), (w + .0075, z + .013), (w + .0065, z + .034), (w + .001, z + .034), (w + .001, z + .012), (w - .024, z + .010)]
    else:
        dil = [(w - .026, z - .0055), (w + .004, z - .0050), (w + .017, z - .0030), (w + .0185, z), (w + .017, z + .0035), (w + .004, z + .0055), (w - .026, z + .0055)]
    plate(ad + "_mandal_dil", dil, min(a, b), max(a, b), "demir_eski", .0010)
    for zz in (.055, h - .055):
        cyl(ad + "_mentese", (-.002, 0, zz - .025), .0055, .05, "demir_eski", "z", 20)


def acik_pencere(ad, w, h, mentese, aci, m, m2, setback, kz, ku, dT=.026, dB=.007, d=.010, f=.040, ekw=.038, film="naylon_siyah", civi=False, kalin=False):
    """Tek kanatli kucuk ahsap pencere, kanat odaya acik. mentese: 'L' -> x=0, 'R' -> x=w.
    dT/dB/d: kasa ile fayans arasindaki ust/alt/yan bosluk; kz, ku: kanadin aciklik altindan/ustunden payi."""
    with group(ad):
        fayans_sove(ad, w, h, setback + .034)
        y1, y0 = -setback, -setback - .050
        cerceve(ad + "_kasa", d, dB, w - d, h - dT, f, y0, y1, m, m2, .0045)
        q = f - .001
        frame(ad + "_kasa_lamba", d + q, dB + q, w - d - q, h - dT - q, .008, y0 + .002, y0 + .020, m, .002)
        with at(0, 0, 0, .001):
            naylon(ad + "_naylon", w - .001, h - .002, y0 - .012, .0045, film)
        # kasa ile fayans arasi: geride kalan puturlu dolgu
        yd = y1 - .014
        box(ad + "_ust_dolgu", .0045, y1 - .040, h - dT - .003, w - .0045, y1 - .009, h - .0045, "alci_dolgu", .0015)
        for i, (a, b, rr) in enumerate(( ((.006, y1 - .003, .0065), (w - .006, y1 - .003, .0065), .0036), ((.0075, yd, dB), (.0075, yd, h - dT), .0055), ((w - .0075, yd, dB), (w - .0075, yd, h - dT), .0055))):
            macun(f"{ad}_dolgu{i}", a, b, rr, "alci_dolgu", i + 3)
        sw, sh = w - 2 * d - 2 * f + ekw, h - kz - ku
        if mentese == "L":
            with at(d + f - .008, y1 + .018, aci, kz):
                kanat(ad + "_kanat", sw, sh, 1, m, m2, kalin=kalin)
            kx, yn = w - d - f * .45, -1
        else:
            with at(w - d - f + .012, y1 + .018, 180 - aci, kz):
                kanat(ad + "_kanat", sw, sh, -1, m, m2, kalin=kalin)
            kx, yn = d + f * .45, 1
        zk = h * .50
        plate(ad + "_karsilik", rrect(kx - .006, zk - .017, kx + .006, zk + .017, .002), y1 - .0005, y1 + .0022, "demir_eski", .0006)
        box(ad + "_karsilik_kopru", kx - .005, y1 + .0015, zk - .006, kx + .005, y1 + .0075, zk + .006, "demir_eski", .0018)
        if civi:        # kasadan bosluga uzanan ince surgu mili
            cyl(ad + "_surgu", (d + f if mentese == "R" else w - d - f, y1 - .008, zk + .020), .0019, yn * .030, "krom_eski", "x", 12, .0004)


def bant(ad, p, q, n, y1, yg, seed):
    """p->q kenari boyunca kirismis seffaf bant: ahsabin kenarina biner (y1), sonra cama (yg) iner. n: cama dogru yon (x,z)."""
    prof = [(-.0065, y1), (-.0035, y1 + .0003), (-.0005, y1), (.0020, yg + .0052), (.0045, yg + .0020), (.0075, yg + .0007), (.0105, yg + .0009), (.0135, yg + .0004), (.0165, yg + .0008), (.0195, yg + .0003), (.0225, yg + .0002)]
    bm = bmesh.new(); N = 110; V = []
    for i in range(N + 1):
        t = i / N
        x, z = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        row = []
        for j, (o, y) in enumerate(prof):
            v = Vector((t * 11, j * .42, seed * 3.1))
            o2 = o + (.0040 if j in (0, 1) else .0052 if j > 7 else .0012) * noise.noise(Vector((t * 13, seed * 2.7, j > 5)))
            kiris = abs(noise.noise(Vector((t * 5 + j * .35, j * .9 + t * 3, seed)))) ** 1.5 * .0042 if j > 2 else .0004 * abs(noise.noise(v * 3))
            row.append(bm.verts.new((x + n[0] * o2, y + kiris, z + n[1] * o2)))
        V.append(row)
    for i in range(N):
        for j in range(len(prof) - 1):
            bm.faces.new([V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]])
    return _finish(ad, bm, "bant_seffaf", 0, smooth=True, grain=None)


def kapali_pencere(ad, w, h, setback=.088):
    """Banyo kuzey penceresi: kirmizi-kahve yagli boyali tek kanat, etrafi dokulmus alci, cam kenari bantli."""
    with group(ad):
        fayans_sove(ad, w, h, setback + .03)
        # +x bati. kanat olculeri: batida 5 cm, doguda 3 cm, ustte 6.5 cm bosluk
        x0, x1, z0, z1 = .030, w - .046, .015, h - .062
        y1, y0 = -setback, -setback - .036
        s = .066
        a, b, c, d = x0 + s, x1 - s, z0 + .070, z1 - s
        # boya ek yerlerini kapatmis: tek parca gorunur, koseler hafif yuvarlak
        plate(ad + "_kanat", rrect(x0, z0, x1, z1, .004, 3), y0, y1, mat("boya_kiremit", "#7f4a3d"), .0042, 3, "z", holes=[rrect(a, c, b, d, .003, 3)])
        box(ad + "_cam", a - .001, y0 + .012, c - .001, b + .001, y0 + .016, d + .001, "cam_gece", 0)
        plate(ad + "_cam_arkasi", [(x0 + .01, z0 + .01), (x1 - .01, z0 + .01), (x1 - .01, z1 - .01), (x0 + .01, z1 - .01)], y0 - .030, y0 - .026, mat("disari_koyu", "#3a3d38", .8), 0)
        # cam kenarina bulasmis boya (duzensiz ince serit)
        g = y0 + .0163
        for i, (p, q) in enumerate((((a + .0012, g + .0006, c), (a + .0012, g + .0006, d)), ((b - .0012, g + .0006, c), (b - .0012, g + .0006, d)), ((a, g + .0006, d - .0012), (b, g + .0006, d - .0012)))):
            macun(f"{ad}_boya_tasmasi{i}", p, q, .0030, "boya_kiremit", i + 11, 60, .7)
        # seffaf koli bandi: ahsap kenarindan cama inen kirisik seritler
        for i, (p, q, n) in enumerate((((a, c - .010), (a, d + .006), (1, 0)), ((b, c - .006), (b, d + .010), (-1, 0)), ((a - .004, c), (b + .003, c), (0, 1)), ((a - .003, d), (b + .004, d), (0, -1)))):
            bant(f"{ad}_bant{i}", p, q, n, y1 + .0007, g + .0010, i)
        # dolgu: batida ve ustte duz alci, doguda oyulmus karanlik bosluk + topaklar
        y2 = y1 - .016
        for i, (p, q, u, t, k) in enumerate(((x1 - .012, .004, w - .004, h - .004, .004), (x0 + .012, z1 - .012, x1 - .012, h - .004, .002), (x0 + .012, .004, x1 - .012, z0 + .012, -.004))):
            box(f"{ad}_dolgu{i}", p, y2 - .03, q, u, y2 + k, t, "alci_dolgu", .002)
        box(ad + "_dogu_bosluk", .004, y2 - .028, .004, x0 + .012, y2 - .010, h - .004, mat("bosluk_alci", "#8e8a83", .9, var=.22, bump=.004, bump_scale=60), .001)
        macun(ad + "_dogu_dolgu", (.0085, y2 - .004, .012), (.0085, y2 - .004, h * .60), .0085, "alci_dolgu", 21, 60, .8)
        macun(ad + "_dogu_dolgu_ust", (.0085, y2 - .012, h * .66), (.0085, y2 - .012, h - .01), .0060, "alci_dolgu", 22, 40, .8)
        macun(ad + "_ust_dolgu", (x0 + .004, y1 - .006, z1 + .006), (x1, y1 - .006, z1 + .006), .0060, "alci_dolgu", 23, 80, .7)
        plate(ad + "_kapama", [(.001, .001), (w - .001, .001), (w - .001, h - .001), (.001, h - .001)], y2 - .036, y2 - .031, "alci_dolgu", 0)
        # denizlikte dokulmus alci kirintilari: kume kume, aralarda karanlik bosluk
        box(ad + "_alt_golge", x0 + .004, y1 - .012, .0042, x1 - .004, y1 - .004, z0 + .003, mat("bosluk_koyu", "#2b2a28", .9, bump=.004, bump_scale=60), 0)
        for i in range(34):
            v = noise.noise_vector(Vector((i * 1.73, 2.1, 1.3)))
            t = i / 33
            if noise.noise(Vector((t * 9, 3.3, .5))) < -.16:
                continue
            x = x0 + .004 + t * (x1 - x0 - .008) + .006 * v.x
            q = .0026 + .0052 * abs(v.y)
            topak(f"{ad}_kirinti{i}", x, y1 + .004 * v.z - .001, .0040 + q * .55, q, "alci_dolgu" if i % 5 else "boya_kiremit", i, .8, 2, .8)
        # ust kayitta tahta takoz + demir dil mandal
        xm = w - .241
        box(ad + "_mandal_takoz", xm - .019, y1 - .001, z1 - .032, xm + .017, y1 + .011, z1 + .002, mat("ham_ahsap", "#94694f", .6, var=.12, bump=.0006, bump_scale=160), .0035, 3)
        box(ad + "_mandal_dil", xm - .010, y1 + .0105, z1 - .012, xm + .005, y1 + .0145, z1 + .024, "demir_eski", .0018)
        cyl(ad + "_mandal_vida", (xm - .002, y1 + .0142, z1 - .004), .0038, .0018, "pirinc_eski", "y", 16, .0004)


# ---------------------------------------------------------------- alaturka tas
def uzaklik(P, X, Y):
    """Cokgene isaretli uzaklik (icerisi +), numpy izgara."""
    P = np.asarray(P, float); Q = np.roll(P, -1, 0)
    en = np.full(X.shape, 1e9); ic = np.zeros(X.shape, bool)
    for (x0, y0), (x1, y1) in zip(P, Q):
        dx, dy = x1 - x0, y1 - y0
        L = dx * dx + dy * dy
        if L < 1e-14:
            continue
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / L, 0, 1)
        en = np.minimum(en, np.hypot(X - x0 - t * dx, Y - y0 - t * dy))
        if abs(dy) > 1e-12:
            ic ^= ((y0 > Y) != (y1 > Y)) & (X < dx * (Y - y0) / dy + x0)
    return np.where(ic, en, -en)


HELA = dict(hw=.256, guney=-.312, kuzey=.318, dx=-.024, dy=-.426, aci=-3.2)


def hela_deligi(h, pay=.030):
    """Zemin ve dosemede acilmasi gereken delik (dunya koordinati). house.json wc odasina "floor_holes": [bu] yazilir, build.py onu keserse tas gercek derinligine iner."""
    x0, y0, x1, y1 = sinir(next(q for q in h["rooms"] if q["id"] == "wc"))
    cx, cy, a = (x0 + x1) / 2 + HELA["dx"], y1 + HELA["dy"], math.radians(HELA["aci"])
    k = HELA["hw"] - pay
    return [[round(cx + x * math.cos(a) - y * math.sin(a), 4), round(cy + x * math.sin(a) + y * math.cos(a), 4)] for x, y in ((-k, HELA["guney"] + pay), (k, HELA["guney"] + pay), (k, HELA["kuzey"] - pay), (-k, HELA["kuzey"] - pay))]


def hela_tasi(gomme):
    """Alaturka tas, tek parca kabartma yuzey. Merkez (0,0), +y kuzey. gomme=True: zeminde delik var, tas yere gomulu
    (rim 1 cm, canak 5.5 cm); False: zemin yekpare, tas 3 cm kabarik ve canak o kadar sig."""
    hw, L0, L1 = HELA["hw"], HELA["guney"], HELA["kuzey"]
    zu, za, D, gd, kenar = (.012, .0045, .055, .028, .010) if gomme else (.0300, .0205, .0272, .0012, .017)
    nx, ny = 172, 212
    gx = np.linspace(-hw, hw, nx + 1); gy = np.linspace(L0, L1, ny + 1)
    X, Y = np.meshgrid(gx, gy, indexing="ij"); A = np.abs(X)
    ys = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    sag = [(0, .223), (.060, .223)] + yay(.098, .187, .036, 90, 0, 9) + [(.1265, .10), (.119, 0), (.1135, -.10), (.1085, -.19), (.1060, -.238)] + yay(.0840, -.250, .022, 0, -90, 6) + [(0, -.272)]
    kont = [(x, y) for x, y in sag] + [(-x, y) for x, y in sag[-2:0:-1]]
    d = uzaklik(kont, X, Y)
    s = (A - .109) * .343 + (Y + .189) * .94                     # guneydeki capraz basamaga uzaklik
    z = za + (zu - za) * ys(-.0015, .0065, s)
    # ayak yeri tirtillari: icte belirgin, disa dogru sonen egik dalgalar
    faz = (Y + .165 + (A - .128) * .20) / .0345
    dalga = np.clip(np.cos(2 * np.pi * faz), 0, 1) ** 1.4
    z += .0032 * dalga * ys(.125, .140, A) * (1 - ys(.188, .232, A)) * ys(.012, .030, s) * (1 - ys(.226, .254, Y))
    z += .0016 * np.exp(-((d + .008) / .006) ** 2)               # canak agzi dudagi
    gen = .0115
    rampa = ys(-.277, -.125, Y)                                  # guney ucta taban yumusakca yukselir, yan duvarlar soner
    dip = za - .0006 + rampa * (zu - D * (.80 + .20 * ys(-.20, .06, Y)) + (.004 if gomme else .0008) * (A / .12) ** 2 - za + .0006)
    t = ys(-.0025, 1, np.where(d > -.0025, -.0025 + (d + .0025) / gen, -1))
    z = z * (1 - t) + dip * t
    ro = np.hypot(X + .020, Y - .012)
    z -= gd * (1 - ys(.027, .037, ro))
    de = np.minimum(np.minimum(hw - A, Y - L0), L1 - Y)
    k = ys(0, kenar, de)
    z = np.where(de < kenar, .0008 + (z - .0008) * np.sqrt(np.clip(k, 0, 1)), z)
    if not gomme:
        z = np.maximum(z, .0011)
    bm = bmesh.new()
    V = [[bm.verts.new((gx[i], gy[j], float(z[i, j]))) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            bm.faces.new([V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]])
    _finish("Hela_tasi", bm, "vitrifiye_eski", 0, smooth=True, grain=None)
    zg = float(z[int(round((-.020 + hw) / (2 * hw) * nx)), int(round((.012 - L0) / (L1 - L0) * ny))])
    if gomme:
        lathe("Hela_gider_su", [(.0310, .0085), (0, .0085)], mat("gider_su", "#827f77", .03, coat=.8), (-.020, .012, zg))
    else:
        lathe("Hela_gider_su", [(.0215, .0004), (0, .0006)], mat("gider_golge", "#8f8c84", .06, coat=.6), (-.020, .012, zg))
    prism("Hela_derz", [(-hw - .0035, L0 - .0035), (hw + .0035, L0 - .0035), (hw + .0035, L1 + .0035), (-hw - .0035, L1 + .0035)], .0003, .0014, mat("hela_derzi", "#a9a393", .85, var=.2), 0,
          holes=[[(-hw + .006, L0 + .006), (hw - .006, L0 + .006), (hw - .006, L1 - .006), (-hw + .006, L1 - .006)]])


def hela_muslugu(z=.985):
    """Tasin arkasindaki eski yikama vanasi: bantli dusey boru, krom kafa, mavi kol."""
    c = "bant_boru"
    topak("Hela_vana_harci", .012, .003, z - .095, .024, "alci_dolgu", 5, 1, 3, .5)
    tube("Hela_vana_boru", [(.012, .002, z - .095), (.010, .046, z - .092), (.002, .050, z + .062)], .0135, c, bend=.028)
    for i, k in enumerate((-.045, -.012, .02, .045)):
        macun(f"Hela_vana_sargi{i}", (.005 - .003 * i / 3, .0495, z + k - .016), (.004 - .003 * i / 3, .0495, z + k + .018), .0152, c, i + 31, 12, .22)
    with at(0, .050, 0, z + .080):
        lathe("Hela_vana_kafa", [(0, -.024), (.012, -.024), (.0195, -.019), (.0218, -.008), (.0218, .008), (.0190, .014), (.0150, .015), (.0132, .010), (0, .009)], "bronz_eski", axis="y", seg=36)
        lathe("Hela_vana_gobek", [(.0125, .009), (.0115, .0125), (.0070, .0145), (0, .0150)], mat("kirecli_beyaz", "#cbc5b6", .5, var=.12), axis="y", seg=28)
    cyl("Hela_vana_boyun", (.001, .050, z + .046), .0118, .016, "bronz_eski", "z", 6, .001)
    box("Hela_vana_kol", -.066, .047, z + .054, -.010, .0515, z + .0595, "mavi_plastik", .0016, 3)
    cyl("Hela_vana_kol_mil", (-.012, .049, z + .057), .0055, .012, "bronz_eski", "x", 20)


def taharet_muslugu(z=.33):
    rozet("Taharet_rozet", 0, z, .027)
    cyl("Taharet_govde", (0, .010, z), .0085, .052, "krom_eski", "y", 28)
    cyl("Taharet_kelepce", (0, .026, z), .013, .012, "krom_eski", "y", 6, .001)
    cyl("Taharet_bas", (0, .058, z - .016), .0135, .036, "krom_eski", "z", 28, .002)
    cyl("Taharet_boyun", (0, .058, z + .018), .008, .016, "krom_eski", "z", 24)
    lathe("Taharet_volan", [(.010, 0), (.018, .003), (.0195, .008), (.0195, .014), (.017, .018), (.008, .019), (0, .0175)], "krom_eski", (0, .058, z + .032), "z", 12)
    tube("Taharet_uc", egri([(0, .062, z - .004), (0, .086, z - .008), (0, .100, z - .022), (0, .104, z - .044)], 6), .0072, "krom_eski", bend=.0005, res=5)
    cyl("Taharet_uc_halka", (0, .1038, z - .042), .0085, .008, "kirmizi_plastik", "z", 24, .001)


def kagitlik(z=.690):
    m = "pvc_white"
    plate("Kagitlik_plaka", rrect(-.034, z - .036, .034, z + .036, .006), .0006, .010, m, .003, 3)
    # kol: plakanin altindan guneye (yerel -x) doner, sonra kuzeye uzanir
    tube("Kagitlik_kol", [(-.022, .008, z - .026), (-.050, .030, z - .034), (-.056, .062, z - .040), (-.030, .078, z - .042), (.090, .078, z - .042)], .0072, m, bend=.022)
    lathe("Kagitlik_kol_ucu", [(0, 0), (.0072, 0), (.0095, .003), (.0095, .008), (.006, .011), (0, .0115)], m, (.088, .078, z - .042), "x", 24)


def havalandirma(zust):
    """Pencere ustunde tavandan inen beyaz PVC baca borusu: gonye ekli dirsek, ucunda manson, agzi asagi. +x bati."""
    r, y = .0530, .110
    P = [Vector(p) for p in ((.056, y, zust), (.056, y, zust - .088), (.043, y - .001, zust - .160), (.015, y - .003, zust - .252))]

    def halkalar(P, rr):
        """Kose duzlemleri aciortay: gercek gonye ek yeri."""
        R = []
        for i, p in enumerate(P):
            d1 = (p - P[i - 1]).normalized() if i else (P[1] - p).normalized()
            d2 = (P[i + 1] - p).normalized() if i < len(P) - 1 else d1
            d = (d1 + d2).normalized(); u = Vector((0, 1, 0)); v = d.cross(u).normalized()
            k = 1 / max(.5, d.dot(d1))
            R.append([p + (u * math.cos(2 * math.pi * q / 48) + v * k * math.sin(2 * math.pi * q / 48)) * rr for q in range(48)])
        return R
    loft("Baca_borusu", halkalar(P, r) + halkalar(P, r - .0032)[::-1], "pvc_white", False, False)
    for i in (1, 2):        # ek yerlerindeki ince silikon/bant halkasi
        d = (P[i] - P[i - 1]).normalized() + (P[i + 1] - P[i]).normalized(); d.normalize()
        loft(f"Baca_ek{i}", [halkalar([P[i] + d * (o - .02), P[i] + d * o, P[i] + d * (o + .02)], r + e)[1] for o, e in ((-.0035, -.0002), (-.0025, .0010), (0, .0014), (.0025, .0010), (.0035, -.0002))], "silikon_beyaz", False, False)
    d = (P[3] - P[2]).normalized()
    A = [P[3] - d * .030, P[3] - d * .028, P[3] - d * .002, P[3] + d * .001]
    H = [halkalar([a - d * .01, a, a + d * .01], q)[1] for a, q in ((A[0], r + .0002), (A[1], r + .0026), (A[2], r + .0026), (A[3], r + .0012), (A[3], r - .0022), (A[2], r - .0030))]
    loft("Baca_agiz_mansonu", H, "pvc_white", False, False)
    lathe("Baca_tavan_bilezigi", [(r + .0004, .0), (r + .016, 0), (r + .016, -.003), (r + .012, -.0055), (r + .003, -.007), (r + .0004, -.007)], "pvc_white", (.056, y, zust), "z", 48)


def havalandirma_agzi(zust):
    """Tavandaki yuvarlak kor rozet (borunun dogusunda yarim gorunuyor)."""
    lathe("Baca_kor_rozet", [(0, -.024), (.030, -.0235), (.052, -.020), (.064, -.012), (.068, -.004), (.068, .003), (0, .003)], "pvc_white", (0, 0, zust), "z", 56)


# ---------------------------------------------------------------- odalar
def sinir(r):
    xs = [p[0] for p in r["polygon"]]; ys = [p[1] for p in r["polygon"]]
    return min(xs), min(ys), max(xs), max(ys)


def banyo(h):
    r = next(q for q in h["rooms"] if q["id"] == "banyo")
    P = r["polygon"]; H = r["ceiling_h"]
    xW, yS, xG, yN = sinir(r)                                  # xG: girintideki (klozet arkasi) dogu duvari
    xK = min(p[0] for p in P if p[0] > (xW + xG) / 2)          # NE kolon yuzu
    yK = max(p[1] for p in P if abs(p[0] - xG) < .01)          # kolonun guney kosesi
    xA = min(p[0] for p in P if abs(p[1] - yN) < .01)          # NW ayak: kuzey duvarin bati ucu
    yA = max(p[1] for p in P if abs(p[0] - xW) < .01)          # NW ayagin guney yuzu
    kiris = [b for b in h["beams"] if b["room"] == "banyo"]
    bB = min(kiris, key=lambda b: b["min"][0]); bD = max(kiris, key=lambda b: b["min"][0])
    W = {w["id"]: w for w in h["windows"]}
    yL = yA - .604                                             # ayna/lavabo grubu ekseni
    yT = yS + .562                                             # klozet ekseni

    with group("Banyo_Tavan_Siva"):
        kabartma("Banyo_tavan_siva", xW + .02, yS - .004, xG - .02, yN + .004, H, "tavan_sivasi", .0021, .010, 1)

    with group("Banyo_Kose_Profilleri"):
        zb = bB["z0"]; zd = bD["z0"]
        kose_profili("Banyo_profil_NW_ayak", (xA, yA, .001), (xA, yA, zb), -1, 1)
        kose_profili("Banyo_profil_NE_kolon", (xK, yK, .001), (xK, yK, H - .004), 1, 1)
        for ad, xb, s, y0, y1, z in (("bati", bB["max"][0], -1, yS, yN, zb), ("dogu", bD["min"][0], 1, yS, yK, zd)):
            tube(f"Banyo_profil_kiris_{ad}", [(xb + s * .0037, y0, z + .0037), (xb + s * .0037, y1, z + .0037)], .0055, "pvc_profil", res=4)

        # iskelette NW ayagin dogu yuzu ile kiris yuzu ayni duzlemde (cakisma): 1 mm onune fayans yuzu
        box("Banyo_NW_ayak_yuzu", xA + .0002, yA - .001, zb - .001, xA + .0012, yN - .0005, H - .001, tile_mat("sove_fayans", "tile_white", off=(.03, .012)), 0, grain=None)
    with group("Banyo_Klozet"), on_wall((xG, yT), "E"):
        klozet()
    with group("Banyo_Klozet_Su_Baglantisi"), on_wall((xG, yT - .345), "E"):
        klozet_suyu()

    with group("Banyo_Lavabo"), on_wall((xW, yL + .0295), "W"):
        ayakli_lavabo()
    with group("Banyo_Lavabo_Bataryasi"), on_wall((xW, yL + .026), "W"):
        lavabo_bataryasi()
    with group("Banyo_Ayna"), on_wall((xW, yL - .004), "W", 1.345):
        cercevesiz_ayna()
    with group("Banyo_Kose_Raflari"), at(xW, yA):
        for i, (z, d) in enumerate(((1.260, True), (1.428, False), (1.655, False))):
            kose_rafi(f"Kose_raf{i + 1}", z, delikli=d)
        for d in (0, 1):
            with at(0, 0, -90 if d else 0):
                y0, y1 = (.0004, .0020) if d else (-.0020, -.0004)
                if d:
                    box("Kose_raf_serit_bati", .106, y0, 1.19, .121, y1, 1.655, "raf_plastik", .0005)

    ph = .600
    with group("Banyo_Petek"), on_wall((xW, yS + .915), "W", bB["z0"] - .032 - ph):
        yuksek_petek(.490, ph)
    with group("Banyo_Kor_Boru"), on_wall((xW, yS + .342), "W"):
        z = bB["z0"] - .031
        lathe("Kor_boru_kapak", [(.0180, 0), (.0180, .042), (.0197, .043), (.0197, .058), (.0180, .0605), (.0150, .0600), (.0142, .0570), (0, .0570)], "pvc_white", (0, .0005, z), "y", 40)

    with group("Banyo_Elektrik_Kapagi"), on_wall((xW, yS + .800), "W"):
        anahtar("Banyo_anahtar", 0, 1.350, mat("sari_plastik_eski", "#d6c88f", .4), mat("sari_plastik_tus", "#dccf98", .38))
    with group("Banyo_Duvar_Askisi"), on_wall((xW, yS + .965), "W"):
        plate("Aski_plaka", [(x * .0165, 1.372 + z * .026) for x, z in [(math.cos(2 * math.pi * i / 32), math.sin(2 * math.pi * i / 32)) for i in range(32)]], .0005, .0055, "pvc_white", .0015, 2)
        for z in (1.362, 1.382):
            cyl("Aski_vida", (0, .0052, z), .0035, .0016, "krom_mat", "y", 14, .0004)
        tube("Aski_kanca", [(0, .003, 1.354), (0, .006, 1.322), (0, .026, 1.312), (0, .032, 1.330)], .0052, "pvc_white", bend=.012, res=5)

    with group("Banyo_Fayans_Delikleri"):
        for y in (yL + .264, yL + .383):
            with on_wall((xW, y), "W"):
                cyl("Fayans_deligi", (0, .0002, 1.340), .0035, .0006, "delik_siyah", "y", 14, 0)
        with on_wall((xG, yS + .125), "E"):
            cyl("Fayans_deligi", (0, .0002, 1.312), .0035, .0006, "delik_siyah", "y", 14, 0)
        with on_wall((xG - .085, yS), "S"):
            cyl("Fayans_deligi", (0, .0002, 1.312), .0035, .0006, "delik_siyah", "y", 14, 0)

    with group("Banyo_Dus_Teknesi"):
        ip = next((f for f in h.get("fixtures_hint", []) if f["room"] == "banyo" and "plinth" in f.get("drop_or_note", "")), None)
        x0, y0 = (ip["p0"][0] - .006, ip["p0"][1] + .004) if ip else (xK - .915, yN - .956)
        dus_teknesi(x0, y0, xK, yK, xG, yN)
    with group("Banyo_Yer_Suzgeci"):
        yer_suzgeci(x0 - .118, y0 + .118)
    with group("Banyo_Dus_Bataryasi"), on_wall((xK - .312, yN), "N"):
        dus_bataryasi()
    with group("Banyo_Dus_Askisi"), on_wall((xK - .305, yN), "N"):
        dus_askisi()
    with group("Banyo_Sabunluk"), on_wall((xG, yK - .147), "E", .728):
        sabunluk()

    w = W["W_banyo_N"]
    x0, x1 = sorted((w["p0"][0], w["p1"][0]))
    with on_wall((x1, w["p0"][1]), "N", w["sill"]):
        kapali_pencere("Banyo_Pencere_Kuzey", x1 - x0, w["head"] - w["sill"])
    w = W["W_banyo_S"]
    x0, x1 = sorted((w["p0"][0], w["p1"][0]))
    with on_wall((x0, w["p0"][1]), "S", w["sill"]):
        acik_pencere("Banyo_Pencere_Aydinlik", x1 - x0, w["head"] - w["sill"], "R", 66, "ahsap_vernik", "ahsap_vernik_asinmis", .046, .049, .033, dT=.032, d=.008, f=.036, ekw=.040, civi=True)

    with group("Isik_banyo"):
        lx, ly = xG - 1.112, yS + .765                          # foto 25 + 27 yansimalarinin kesisimi
        with at(lx, ly):
            lathe("Banyo_lamba_rozans", [(0, H - .026), (.026, H - .026), (.034, H - .022), (.040, H - .008), (.042, H + .002)], "pvc_white")
            cyl("Banyo_lamba_duy", (0, 0, H - .068), .0185, .044, "pvc_white", "z", 28, .002)
            ampul("Banyo_lamba", 0, 0, H - .110, 30)


def wc(h):
    r = next(q for q in h["rooms"] if q["id"] == "wc")
    H = r["ceiling_h"]
    xW, yS, xE, yN = sinir(r)
    b = next(q for q in h["beams"] if q["room"] == "wc")
    dr = next(d for d in h["doors"] if d["id"] == "D_wc")
    yL = (dr["p0"][1] + dr["p1"][1]) / 2 + .046               # lavabo ekseni: kapinin karsisi
    pw = next(w for w in h["windows"] if w["id"] == "W_wc")

    with group("WC_Tavan_Siva"):
        kabartma("WC_tavan_siva", xW - .004, yS - .004, b["min"][0] + .02, yN + .004, H, "tavan_sivasi", .0022, .010, 7)
    with group("WC_Kose_Profilleri"):
        tube("WC_profil_kiris", [(b["min"][0] + .0037, yS, b["z0"] + .0037), (b["min"][0] + .0037, yN, b["z0"] + .0037)], .0055, "pvc_profil", res=4)

    # zemin yekpare oldugu surece canak sig; house.json odasina "floor_holes" gelirse (hela_deligi) tas yere gomulur
    dl = (r.get("floor_holes") or [None])[0]
    hx, hy = (xW + xE) / 2 + HELA["dx"], yN + HELA["dy"]
    if dl:                                                     # canak ortasi delik ortasina
        hx, hy = (min(p[0] for p in dl) + max(p[0] for p in dl)) / 2, (min(p[1] for p in dl) + max(p[1] for p in dl)) / 2 + .0175
    with group("WC_Hela_Tasi"), at(hx, hy, HELA["aci"]):
        hela_tasi(bool(dl))
    with group("WC_Hela_Vanasi"), on_wall((xW + .490, yN), "N"):
        hela_muslugu()
    with group("WC_Taharet_Muslugu"), on_wall((xW, yN - .850), "W"):
        taharet_muslugu()
    with group("WC_Kagitlik"), on_wall((xE, yN - .775), "E"):
        kagitlik()

    with group("WC_Lavabo"), on_wall((xE, yL - .011), "E"):
        el_lavabosu()
    with group("WC_Lavabo_Muslugu"), on_wall((xE, yL - .003), "E"):
        wc_musluk()
    with group("WC_Ayna"), on_wall((xE, yL + .032), "E", 1.359):
        cerceveli_ayna()
    with group("WC_Anahtar"), on_wall((xE, yL + .388), "E"):
        anahtar("WC_anahtar", 0, 1.396)

    x0, x1 = sorted((pw["p0"][0], pw["p1"][0]))
    with on_wall((x1, pw["p0"][1]), "N", pw["sill"]):
        acik_pencere("WC_Pencere_Aydinlik", x1 - x0, pw["head"] - pw["sill"], "L", 113, "ahsap_vernik_wc", "ahsap_vernik_wc_asinmis", .050, .012, .066, dT=.022, d=.012, f=.043, ekw=.036, film="naylon_gri", kalin=True)
    with group("WC_Havalandirma"), on_wall((x1 + .012, yN), "N"):
        havalandirma(H - .002)
        with at(-.064, .185):
            havalandirma_agzi(H)

    with group("WC_Zemin_Derzi"):
        tube("WC_sari_derz", [(xW + .001, yN - .02, .001), (xW + .001, dr["p1"][1] + .16, .001)], .0045, "sari_silikon", res=3)

    # foto 63: isigin altinda 10 cm genis seffaf, koseli bir cam alt goruluyor -> kavanoz camli tavan armaturu (tahmin)
    with group("Isik_wc"), at((x0 + x1) / 2 - .040, yN - .330):
        lathe("WC_lamba_rozans", [(0, H - .040), (.044, H - .040), (.050, H - .036), (.052, H - .012), (.056, H - .008), (.058, H + .001)], "pvc_white", seg=48)
        zc = H - .232
        lathe("WC_lamba_kavanoz", [(0, zc), (.036, zc), (.043, zc + .004), (.049, zc + .013), (.0535, zc + .030), (.0545, zc + .075), (.0535, zc + .140), (.0490, zc + .172), (.0455, zc + .184), (.0455, zc + .1935)],
              _ince_seffaf("lamba_cami", "#eef1f0", .10, .05), seg=12)
        cyl("WC_lamba_duy", (0, 0, H - .058), .0185, .036, "pvc_white", "z", 28, .002)
        ampul("WC_lamba", 0, 0, H - .110, 18)


def build(h):
    _malzeme()
    banyo(h)
    wc(h)
