"""Tablodaki soyut baski (51x76 cm, kare dokuya sikistirilmis) -> textures/tablo_resim.png. Kendi resmin icin bu dosyayi degistir, sonra urun_ekle.py --id tablo"""
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw
W, H = 2040, 3040; im = Image.new("RGB", (W, H), "#efe7d8"); d = ImageDraw.Draw(im); m = 150
d.rectangle((m, m, W - m, H - m), fill="#e9dcc6"); d.ellipse((520, 520, 1500, 1500), fill="#c4694a"); d.rectangle((m, 1500, W - m, H - m), fill="#d9b98a")
d.pieslice((-250, 1180, 1150, 2580), 180, 360, fill="#7f8f78"); d.pieslice((820, 1500, 2260, 2940), 180, 360, fill="#3f5a5a"); d.rectangle((m, 2220, W - m, H - m), fill="#e2c9a2")
d.pieslice((300, 1980, 1300, 2980), 180, 360, fill="#8a4a35"); d.rectangle((m, 2480, W - m, H - m), fill="#efe0c6")
for i in range(5): d.line((m, 2560 + i * 62, W - m, 2560 + i * 62), fill="#b98f63", width=7)
for a in ((0, 0, m, H), (W - m, 0, W, H), (0, 0, W, m), (0, H - m, W, H)): d.rectangle(a, fill="#f4efe6")
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS), np.float32); n = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (1024, 1024)).astype(np.float32), (0, 0), 1.2)
Image.fromarray(np.clip(a + n[..., None] * 9, 0, 255).astype(np.uint8)).save(Path(__file__).resolve().parent.parent / "textures/tablo_resim.png")
