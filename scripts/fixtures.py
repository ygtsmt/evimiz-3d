"""Evin her yerinde tekrar eden parcalar. Hepsi yerel eksende: x duvar boyunca, y=0 duvar yuzeyi / +y oda, z yukari."""
import math

from lib import *


def door_frame(name, w, h, wall_t, m="door_frame", face=.075, lip=.018, leaf_t=.04):
    """Kasa + iki yuz pervaz. x: 0..w net aciklik, y: 0 (bu oda yuzeyi) .. -wall_t (diger yuz)."""
    j = .035
    box(name + "_kasa_sol", 0, .002, 0, j, -wall_t - .002, h, m, .003)
    box(name + "_kasa_sag", w - j, .002, 0, w, -wall_t - .002, h, m, .003)
    box(name + "_kasa_ust", j, .002, h - j, w - j, -wall_t - .002, h, m, .003, grain="x")
    for side, y0, y1 in (("on", 0, lip), ("arka", -wall_t, -wall_t - lip)):
        box(f"{name}_pervaz_{side}_sol", -face + .02, y0, 0, .022, y1, h + face - .02, m, .005, 3)
        box(f"{name}_pervaz_{side}_sag", w - .022, y0, 0, w + face - .02, y1, h + face - .02, m, .005, 3)
        box(f"{name}_pervaz_{side}_ust", .022, y0, h - .022, w - .022, y1, h + face - .02, m, .005, 3, grain="x")
    return j


def lever(name, x, z, y, m="brass", d=1, side=1):
    """Kol: x menteseden uzak kenar, d=+1/-1 kolun uzandigi yon, side: kanadin hangi yuzu."""
    box(name + "_ayna", x - .019, y, z - .14, x + .019, y + side * .006, z + .075, m, .006, 3)
    cyl(name + "_mil", (x, y, z), .009, side * .045, m, "y")
    tube(name + "_kol", [(x, y + side * .043, z), (x + d * .03, y + side * .048, z + .002), (x + d * .115, y + side * .046, z - .004)], .0085, m, bend=.012)
    cyl(name + "_anahtar", (x, y + side * .005, z - .085), .006, side * .003, "black_plastic", "y", 16)


def leaf(name, w, h, kind="strip", m="door_oak", t=.04, handle_m="brass", glass_m="glass_frosted", bead_m=None):
    """Kanat, mentese x=0'da, x: 0..w, y: 0..-t. kind: strip (dar dikey cam), window (ust genis cam), solid."""
    bead_m = bead_m or m
    if kind == "solid":
        gx = None
    elif kind == "strip":
        gx = (w * .60, w * .60 + .135, h * .50, h * .92)
    elif kind == "strip_left":
        gx = (w * .60 - .02, w * .60 + .115, h * .50, h * .92)
    else:
        gx = (w * .17, w * .83, h * .70, h * .925)
    pts = [(0, 0), (w, 0), (w, h), (0, h)]
    if gx:
        x0, x1, z0, z1 = gx
        plate(name + "_kanat", pts, -t, 0, m, .002, holes=[[(x0, z0), (x1, z0), (x1, z1), (x0, z1)]])
        box(name + "_cam", x0 - .001, -t / 2 - .002, z0 - .001, x1 + .001, -t / 2 + .002, z1 + .001, glass_m, 0)
        for s, y0, y1 in (("on", -.012, .009), ("arka", -t + .012, -t - .009)):
            frame(f"{name}_cita_{s}", x0 - .012, z0 - .012, x1 + .012, z1 + .012, .024, y0, y1, bead_m, .005)
    else:
        box(name + "_kanat", 0, -t, 0, w, 0, h, m, .002)
    hx = w - .055
    lever(name + "_kulp_on", hx, h * .51, 0, handle_m, -1, 1)
    lever(name + "_kulp_arka", hx, h * .51, -t, handle_m, -1, -1)
    for z in (.22, h - .22):
        cyl(name + "_mentese", (-.004, .004, z - .045), .007, .09, handle_m)


def interior_door(name, w, h, wall_t, hinge="L", swing="in", angle=0, frame_m="door_frame", **kw):
    """Ic kapi. Yerel x: 0..w aciklik. hinge: 'L' -> x=0 tarafinda, 'R' -> x=w tarafinda.
    swing 'in': +y (bu oda) tarafina acilir, 'out': -y tarafina."""
    with group(name):
        j = door_frame(name, w, h, wall_t, frame_m)
        lw, lh = w - 2 * j - .006, h - j - .010
        y = -.004 if swing == "in" else -wall_t + .004
        hx = j + .003 if hinge == "L" else w - j - .003
        base = 0 if hinge == "L" else 180
        s = 1 if swing == "in" else -1
        rot = base + (angle * s if hinge == "L" else -angle * s)
        with at(hx, y, rot, .008):
            # kanat her zaman acildigi yuzle ayni hizada; kalinlik duvarin icine dogru
            inward = (s == 1) == (hinge == "L")
            with at(0, 0 if inward else .04, 0):
                leaf(name, lw, lh, **kw)
        return name


def sash_window(name, w, h, wall_t, cols=3, transom=.30, m="mahogany", depth=.07, setback=.10, sill=True, handles=(1,), sill_out=.035, glass_m="glass_clear", col_w=None):
    """Kasali pencere: ustte sabit/vasistas, altta kanatlar. x 0..w, z 0..h (0 = denizlik hizasi), y=0 ic duvar yuzeyi."""
    y1, y0 = -setback, -setback - depth
    f = .055
    with group(name):
        frame(name + "_kasa", 0, 0, w, h, f, y0, y1, m, .005)
        tz = h - transom
        box(name + "_kayit", f, y0, tz - .03, w - f, y1 + .004, tz + .03, m, .005, grain="x")
        ws = col_w or [1 / cols] * cols
        xs = [f]
        for k in ws[:-1]:
            xs.append(xs[-1] + (w - 2 * f) * k)
        xs.append(w - f)
        for i, x in enumerate(xs[1:-1]):
            box(f"{name}_dikme{i}", x - .024, y0, f, x + .024, y1 + .002, h - f, m, .004)
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            a2, b2 = a + (0 if i == 0 else .024), b - (0 if i == len(xs) - 2 else .024)
            for part, lo, hi in (("alt", f, tz - .03), ("ust", tz + .03, h - f)):
                sw = .042 if part == "alt" else .03
                frame(f"{name}_kanat{i}_{part}", a2 + .002, lo + .002, b2 - .002, hi - .002, sw, y0 + .012, y1 + .014, m, .005)
                box(f"{name}_cam{i}_{part}", a2 + sw - .004, y0 + .034, lo + sw - .004, b2 - sw + .004, y0 + .038, hi - sw + .004, glass_m, 0)
        for i in handles:
            hx = xs[i] + .045
            z = (tz) * .5
            box(f"{name}_kol{i}_t", hx - .013, y1 + .014, z - .035, hx + .013, y1 + .024, z + .035, "steel", .004)
            box(f"{name}_kol{i}", hx - .010, y1 + .040, z - .11, hx + .010, y1 + .054, z + .012, "steel", .005, 3)
            cyl(f"{name}_kol{i}_m", (hx, y1 + .02, z), .008, .03, "steel", "y", 20)
        if sill:
            box(name + "_denizlik", -.05, -setback - .01, -.032, w + .05, sill_out, 0, "sill_marble", .004, 3, grain=None)


def plaster_trim(name, w, h, face=.05, out=.012, m="gypsum", bottom=False):
    """Pencere/kapi cevresindeki beyaz sivali silme."""
    frame(name, -face, 0 if not bottom else -face, w + face, h + face, face, 0, out, m, .005, bottom=bottom)


def balcony_door(name, w, h, m="mahogany", setback=.04, depth=.07, panel=.40, hinge="L", handle="steel", glass_m="glass_clear"):
    """Balkon kapisi: kasa, altta lambri panel, ustte cam."""
    f = .05
    y1, y0 = -setback, -setback - depth
    with group(name):
        frame(name + "_kasa", 0, 0, w, h, f, y0, y1, m, .005, w_bottom=.03)
        a, b, lo, hi = f + .002, w - f - .002, .034, h - f - .002
        s = .085
        frame(name + "_kanat", a, lo, b, hi, s, y0 + .010, y1 + .016, m, .006)
        pz = lo + (hi - lo) * panel
        box(name + "_orta", a + s, y0 + .010, pz - .045, b - s, y1 + .016, pz + .045, m, .006, grain="x")
        box(name + "_cam", a + s - .004, y0 + .034, pz + .04, b - s + .004, y0 + .038, hi - s + .004, glass_m, 0)
        frame(name + "_cita", a + s - .001, pz + .044, b - s + .001, hi - s + .001, .014, y0 + .03, y1 + .010, m, .004)
        n = max(3, round((b - a - 2 * s) / .09))
        k = (b - a - 2 * s) / n
        for i in range(n):
            box(f"{name}_lambri{i}", a + s + i * k + .001, y0 + .02, lo + s - .003, a + s + (i + 1) * k - .001, y1 - .008, pz - .042, m, .004)
        x = b - .042 if hinge == "L" else a + .042
        d = -1 if hinge == "L" else 1
        lever(name + "_kulp", x, 1.02, y1 + .016, handle, d, 1)


def radiator(name, w, h=.60, d=.10, off=.035, valve="R", m="radiator_white", z=.12, pipes=True):
    """Panel petek: on yuzde dikey oluklar, ustte izgara, vana ve borular."""
    with group(name):
        y0, y1 = off, off + d
        pitch = .0266
        n = max(4, round((w - .03) / pitch))
        p = (w - .03) / n
        prof = [(0, y1 - .012)]
        for i in range(n):
            x = .015 + i * p
            prof += [(x + p * .10, y1 - .012), (x + p * .28, y1), (x + p * .72, y1), (x + p * .90, y1 - .012)]
        prof += [(w, y1 - .012), (w, y1 - .02), (0, y1 - .02)]
        with at(z=0):
            prism(name + "_on", prof, z + .025, z + h - .02, m, .0015, 2, grain=None)
        box(name + "_ust_serit", 0, y1 - .02, z + h - .028, w, y1 - .001, z + h - .004, m, .005, 3)
        box(name + "_alt_serit", 0, y1 - .02, z, w, y1 - .001, z + .03, m, .005, 3)
        box(name + "_yan_sol", -.002, y0, z + .015, .001, y1 - .008, z + h - .004, m, .001)
        box(name + "_yan_sag", w - .001, y0, z + .015, w + .002, y1 - .008, z + h - .004, m, .001)
        box(name + "_arka", .005, y0, z + .02, w - .005, y0 + .015, z + h - .02, m, .003)
        k = round(w / .025)
        for i in range(k):
            x = (i + .5) * w / k
            box(f"{name}_izgara{i}", x - .0025, y0 + .002, z + h - .012, x + .0025, y1 - .010, z + h - .004, m, 0)
        if pipes:
            s = 1 if valve == "R" else -1
            x = w if valve == "R" else 0
            yc = (y0 + y1) / 2
            for zz, nm in ((z + h - .06, "ust"), (z + .06, "alt")):
                tube(f"{name}_boru_{nm}", [(x, yc, zz), (x + s * .075, yc, zz), (x + s * .075, .0, zz)], .009, m, bend=.02)
                cyl(f"{name}_vana_{nm}", (x + s * .02, yc, zz), .015, s * .035, "steel", "x", 24)
                cyl(f"{name}_rozet_{nm}", (x + s * .075, 0, zz), .022, .006, m, "y", 32)
            cyl(name + "_volan", (x + s * .038, yc, z + h - .06), .019, .05, "pvc_white", "y", 24)


def switch(name, x, z, kind="switch", m="pvc_white"):
    """Anahtar / priz / cihaz kutusu, duvar yuzeyinde."""
    with group(name):
        plate(name + "_cerceve", rrect(x - .041, z - .041, x + .041, z + .041, .007), 0, .009, m, .0025, 3)
        if kind == "switch":
            plate(name + "_tus", rrect(x - .028, z - .028, x + .028, z + .028, .004), .009, .0135, m, .002, 3)
        elif kind == "socket":
            cyl(name + "_yuva", (x, .0092, z), .0205, .0012, "pvc_cream", "y", 48)
            for s in (-1, 1):
                cyl(name + "_delik", (x + s * .0095, .0095, z), .0026, .0014, "black_plastic", "y", 16)
                box(name + "_toprak", x - .003, .0095, z + s * .0195 - .002, x + .003, .012, z + s * .0195 + .002, "brass", 0)


def skirting(name, path, m="skirting_beige", h=.08, t=.010, closed=False):
    """Supurgelik. path oda ic konturunun parcasi, saat yonu tersi (ic taraf solda)."""
    return sweep(name, path, [(0, 0), (t, 0), (t, h - .006), (t - .003, h - .001), (t - .006, h), (0, h)], m, closed, grain="x", smooth=False)


def cornice(name, path, H, m="gypsum", s=.12, closed=True):
    """Cok kademeli alci kartonpiyer (salon ve mutfaktaki gibi)."""
    def arc(cx, cz, r, a0, a1, n=8):
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    k = s / .12
    p = [(0, -.120), (.010, -.120), (.014, -.112), (.014, -.104)] + arc(.050, -.104, .036, 180, 90) + [(.056, -.068), (.056, -.058)] \
        + arc(.056, -.040, .018, -90, 0, 6) + [(.080, -.040), (.080, -.028)] + arc(.108, -.028, .028, 180, 90) + [(.120, 0)]
    return sweep(name, path, [(d * k, H + z * k) for d, z in p], m, closed, smooth=True)


def ceiling_bulb(name, x, y, H, drop=.35, rose=True, power=60, color=(1, .93, .84)):
    """Tavanda alci gobek + duy + ampul + gercek isik kaynagi."""
    with group(name), at(x, y):
        if rose:
            lathe(name + "_gobek", [(0, H - .02), (.05, H - .024), (.09, H - .016), (.12, H - .02), (.17, H - .012), (.20, H - .014), (.225, H - .004), (.23, H)], "gypsum")
        if drop > .05:
            cyl(name + "_kablo", (0, 0, H - drop + .06), .003, drop - .06, "pvc_white", seg=12, bevel=0)
        cyl(name + "_duy", (0, 0, H - drop), .017, .06, "pvc_white", seg=24)
        prof = [(0, -.095)] + [(.03 * math.sin(math.radians(a)), -.065 - .03 * math.cos(math.radians(a))) for a in range(15, 131, 12)] + [(.014, -.022), (.013, 0)]
        b = lathe(name + "_ampul", [(r, H - drop + z) for r, z in prof], "lamp_warm")
        b.visible_shadow = False
        li = bpy.data.lights.new(name + "_isik", "POINT"); li.energy = power; li.color = color; li.shadow_soft_size = .035
        o = bpy.data.objects.new(name + "_isik", li)
        o.matrix_world = _world() @ Matrix.Translation((0, 0, H - drop - .06))
        import lib
        (lib._coll[-1] or bpy.context.scene.collection).objects.link(o)


def _world():
    import lib
    return lib._stack[-1].copy()
