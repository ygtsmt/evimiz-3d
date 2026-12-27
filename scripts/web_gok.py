"""Pencereden gorunen gokyuzu: textures/sky_day.hdr (Poly Haven, CC0) -> gezinti/data/gok.jpg. Ufkun alti notr pus: gercek manzaranin fotografi yok."""
from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parent.parent
a = cv2.imread(str(R / "textures/sky_day.hdr"), -1).astype(np.float32); H, W = a.shape[:2]
a = a / np.median(a[:H // 2]) * .42; a = a / (1 + a * .55) * 1.45          # parlak bulutlar patlamadan
s = np.clip(a, 0, 1) ** (1 / 2.2); s = s * .84 + .16                        # icerden bakinca disarisi acik durur
y = (np.arange(H) / H - .5)[:, None, None]; pus = np.array([.80, .80, .77], np.float32)   # BGR
k = np.clip(1 - np.abs(y) / .035, 0, 1) ** 1.5 * .55; s = s * (1 - k) + np.array([.90, .89, .87], np.float32) * k
alt = np.clip(y / .012, 0, 1); koyu = 1 - np.clip(y / .5, 0, 1) * .30; s = s * (1 - alt) + pus * koyu * alt
cv2.imwrite(str(R / "gezinti/data/gok.jpg"), (np.clip(s, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88]); print("gok", W, H)
