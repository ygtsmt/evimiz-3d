"""Evdeki fayanslari yuksek cozunurlukte uretir (fotograflardaki desene ve renge gore).
Her doku icin: <ad>_diff.png, <ad>_rough.png, <ad>_height.png  +  data/tiles.json (gercek boyutlar, metre)
"""
import json, sys
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "textures"
PX = 1600  # piksel / metre


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def noise(h, w, scales, rng):
    """Dikissiz (tileable) cok olcekli gurultu, ortalama 0, std 1."""
    f = np.fft.rfft2(rng.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None] * PX
    fx = np.fft.rfftfreq(w)[None] * PX
    r = np.hypot(fy, fx)
    amp = sum(a * np.exp(-((r * s) ** 2) / 2) * s for s, a in scales)
    amp[0, 0] = 0
    n = np.fft.irfft2(f * amp, (h, w))
    return (n / n.std()).astype(np.float32)


def grid(name, tw, th, nx, ny, base, spec, grout, gw=0.0025, var=0.02, seed=1, rough=0.12, offset=False):
    """nx*ny fayanslik dikissiz parca. spec: [(renk, olcekler, esik, yumusaklik, guc), ...] lekeler."""
    rng = np.random.default_rng(seed)
    W, H = round(tw * nx * PX), round(th * ny * PX)
    img = np.ones((H, W, 3), np.float32) * hexrgb(base)
    for i, (col, sc, th0, soft, k) in enumerate(spec):
        # her fayansin kendi lekesi olsun: gurultuyu fayans basina kaydir
        n = noise(H, W, sc, rng)
        cell = np.zeros((H, W), np.float32)
        for iy in range(ny):
            for ix in range(nx):
                y0, y1 = round(iy * H / ny), round((iy + 1) * H / ny)
                x0, x1 = round(ix * W / nx), round((ix + 1) * W / nx)
                src = np.roll(n, (rng.integers(H), rng.integers(W)), (0, 1))
                if rng.random() < .5:
                    src = src[::-1]
                if rng.random() < .5:
                    src = src[:, ::-1]
                cell[y0:y1, x0:x1] = src[y0:y1, x0:x1]
        a = (1 / (1 + np.exp(-(cell - th0) / soft)) * k)[..., None]
        img = img * (1 - a) + hexrgb(col) * a
    xs = (np.arange(W) + .5) / PX
    ys = (np.arange(H) + .5) / PX
    for iy in range(ny):
        for ix in range(nx):
            y0, y1 = round(iy * H / ny), round((iy + 1) * H / ny)
            x0, x1 = round(ix * W / nx), round((ix + 1) * W / nx)
            img[y0:y1, x0:x1] *= 1 + rng.normal(0, var)
    dx = np.abs((xs / tw + .5) % 1 - .5) * tw
    dy = np.abs((ys / th + .5) % 1 - .5) * th
    d = np.minimum(dx[None, :], dy[:, None]) - gw / 2
    edge = np.clip(d / 0.0018, 0, 1)
    height = np.where(d < 0, 0, .35 + .65 * np.sqrt(edge)).astype(np.float32)
    height += .012 * noise(H, W, [(.02, 1), (.006, .4)], rng) * (d > 0)
    g = np.clip(d / .0005 + .5, 0, 1)[..., None]
    dirt = 1 + .05 * noise(H, W, [(.05, 1), (.004, .5)], rng)[..., None]
    img = img * g + hexrgb(grout) * dirt * (1 - g)
    ro = np.where(g[..., 0] > .5, rough + .015 * noise(H, W, [(.03, 1)], rng), .85)
    save(name, img, ro, height, tw * nx, th * ny)


def save(name, img, ro, hgt, w, h):
    # v yukari dogru: goruntuyu ters cevirmeye gerek yok (Blender alt satiri v=0 alir)
    cv2.imwrite(str(OUT / f"{name}_diff.png"), (np.clip(img[..., ::-1], 0, 1) * 255).astype(np.uint8))
    cv2.imwrite(str(OUT / f"{name}_rough.png"), (np.clip(ro, 0, 1) * 255).astype(np.uint8))
    cv2.imwrite(str(OUT / f"{name}_height.png"), (np.clip(hgt, 0, 1) * 65535).astype(np.uint16))
    META[name] = {"w": round(w, 5), "h": round(h, 5)}
    print(name, img.shape[1], "x", img.shape[0], "px ->", round(w, 3), "x", round(h, 3), "m")


def border_blue(name, tw, th, c):
    """Banyo/WC bordur: spiraller, kareler, parcali mavi sekiller."""
    S = 4 * PX
    W, H = round(tw * S), round(th * S)
    rng = np.random.default_rng(5)
    im = np.ones((H, W, 3), np.float32) * hexrgb(c["ground"])
    P = lambda pts: np.int32([[x * W, y * H] for x, y in pts])

    def fill(pts, col, a, blur=5):
        m = np.zeros((H, W), np.float32)
        cv2.fillPoly(m, [P(pts)], 1.0, cv2.LINE_AA)
        n = cv2.resize(noise(H // 4, W // 4, [(.02, 1), (.006, .6)], rng), (W, H))
        m = cv2.GaussianBlur(m, (blur | 1, blur | 1), 0) * np.clip(a + .13 * n, 0, 1)
        im[:] = im * (1 - m[..., None]) + hexrgb(col) * m[..., None]

    fill([(.17, .30), (.24, .20), (.33, .06), (.36, .20), (.38, .55), (.33, .92), (.27, .72), (.17, .66)], c["mid"], .75)
    fill([(.36, .42), (.40, .35), (.42, .62), (.37, .70)], c["light"], .6)
    fill([(.65, .15), (.72, .28), (.83, .12), (.80, .42), (.84, .62), (.73, .72), (.69, .93), (.66, .70), (.62, .45)], c["mid"], .6)
    fill([(.455, .42), (.535, .28), (.585, .60), (.505, .74)], c["dark"], .80)
    fill([(.475, .45), (.53, .36), (.565, .58), (.51, .67)], c["mid"], .55)
    ink = np.zeros((H, W), np.float32)

    def line(pts, t):
        cv2.polylines(ink, [P(pts)], False, 1.0, max(1, round(t * H)), cv2.LINE_AA)
    ar = W / H

    def spiral(cx, cy, r0, turns, sgn, start):
        a = np.linspace(0, turns * 2 * np.pi, 160)
        r = r0 * (1 - a / a[-1] * .82)
        return [(cx + sgn * rr * np.cos(t + start) / ar, cy + rr * np.sin(t + start)) for t, rr in zip(a, r)]
    line([(.02, .58), (.045, .48), (.07, .43)] + spiral(.135, .58, .235, 1.6, 1, -2.6), .042)
    line([(.31, .52), (.35, .44), (.39, .42), (.42, .52), (.455, .60)], .040)
    line([(.455, .42), (.535, .28), (.585, .60), (.505, .74), (.455, .42)], .034)
    line([(.56, .42), (.60, .50), (.635, .66), (.70, .77), (.78, .74), (.86, .72), (.93, .70), (.985, .60)], .042)
    line([(.80, .73), (.85, .66)] + spiral(.885, .44, .20, 1.5, -1, 2.0), .040)
    xs = np.linspace(-.01, 1.01, 60)
    for y0, ph, t in ((.085, .3, .040), (.93, 1.7, .036)):
        line([(x, y0 + .022 * np.sin(2 * np.pi * 2 * x + ph)) for x in xs], t)
    fill([(0, 0), (.45, 0), (.30, .07), (0, .10)], c["mid"], .5)
    fill([(.55, 1), (1, 1), (1, .92), (.7, .95)], c["mid"], .5)
    k = np.clip(cv2.GaussianBlur(ink, (5, 5), 0), 0, 1)[..., None] * .88
    im = im * (1 - k) + hexrgb(c["ink"]) * k
    finish_border(name, im, tw, th, c["grout"], S)


def border_kitchen(name, tw, th, c):
    """Mutfak bordur: iki ince cizgi arasinda soluk bej-gri ovaller ve yapraklar."""
    S = 4 * PX
    W, H = round(tw * S), round(th * S)
    rng = np.random.default_rng(9)
    im = np.ones((H, W, 3), np.float32) * hexrgb(c["ground"])
    im *= (1 + .025 * cv2.resize(noise(H // 4, W // 4, [(.02, 1)], rng), (W, H)))[..., None]

    def ell(cx, cy, rx, ry, ang, col, a, t=-1):
        m = np.zeros((H, W), np.float32)
        cv2.ellipse(m, (round(cx * W), round(cy * H)), (round(rx * H), round(ry * H)), ang, 0, 360, 1.0, t, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (7, 7), 0)[..., None] * a
        im[:] = im * (1 - m) + hexrgb(col) * m
    for y in (.10, .20, .82, .92):
        im[round((y - .022) * H):round((y + .022) * H)] = im[round((y - .022) * H):round((y + .022) * H)] * .35 + hexrgb(c["mid"]) * .65
    ell(.5, .51, .17, .25, 0, c["mid"], .8)
    ell(.5, .51, .11, .17, 0, c["dark"], .7)
    ell(.5, .51, .19, .27, 0, c["dark"], .7, 6)
    for s in (-1, 1):
        for d, r in ((.13, .15), (.23, .12), (.33, .15), (.42, .10)):
            ell(.5 + s * d, .51 - .07 * s * (1 if r > .13 else -1), r, .07, s * 24, c["mid"], .75)
            ell(.5 + s * d, .51 + .10 * s * (1 if r > .13 else -1), r * .7, .045, -s * 24, c["dark"], .45)
    finish_border(name, im, tw, th, c["grout"], S)


def finish_border(name, im, tw, th, grout, S):
    H, W = im.shape[:2]
    gw = .0025 * S
    x = np.minimum(np.arange(W), W - 1 - np.arange(W))[None, :] - gw / 2
    y = np.minimum(np.arange(H), H - 1 - np.arange(H))[:, None] - gw / 2
    d = np.minimum(x, y).astype(np.float32)
    g = np.clip(d + .5, 0, 1)[..., None]
    im = im * g + hexrgb(grout) * (1 - g)
    hgt = np.where(d < 0, 0, .35 + .65 * np.sqrt(np.clip(d / (.0018 * S), 0, 1)))
    ro = np.where(d < 0, .85, .13)
    half = lambda a: cv2.resize(a.astype(np.float32), (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    save(name, half(im), half(ro), half(hgt), tw, th)


def marble(name, w, h, base, veins, seed):
    """Tezgah/denizlik mermeri: boyuna akan gri bulutlar ve ince damarlar (fotograftaki gibi)."""
    rng = np.random.default_rng(seed); W, H = round(w * PX), round(h * PX)
    img = np.ones((H, W, 3), np.float32) * hexrgb(base); img *= (1 + .010 * noise(H, W, [(.08, 1), (.01, .3)], rng))[..., None]
    for i, (fr, col, sharp, k) in enumerate(veins):
        # x yonunde uzatilmis gurultu = akan bulut; esik keskinlestikce ince damar
        s = 1.0 / fr; n = cv2.resize(noise(H, W // 6, [(s * .35, 1), (s * .1, .35)], rng), (W, H), interpolation=cv2.INTER_CUBIC)
        sh = (np.arange(W) * .10 + 18 * np.sin(np.arange(W) / W * 2 * np.pi)).astype(int); n = np.take_along_axis(n, (np.arange(H)[:, None] + sh[None]) % H, 0)
        a = np.exp(-np.abs(n - .3 * i) * sharp * .35) * np.clip(noise(H, W, [(.15, 1)], rng) * .5 + .5, 0, 1) * k
        img = img * (1 - a[..., None]) + hexrgb(col) * a[..., None]
    save(name, img, np.full((H, W), .16) + .02 * noise(H, W, [(.03, 1)], rng), np.full((H, W), .5, np.float32), w, h)


def main():
    c = json.loads((ROOT / "data/tile_spec.json").read_text())
    for k, v in c["grid"].items():
        grid(k, **v)
    border_blue("border_blue", **c["border_blue"])
    border_kitchen("border_kitchen", **c["border_kitchen"])
    for k, v in c["marble"].items():
        marble(k, **v)
    (ROOT / "data/tiles.json").write_text(json.dumps(META, indent=1))


META = {}
if __name__ == "__main__":
    main()
