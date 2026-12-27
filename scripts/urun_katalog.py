"""data/urun_kayit/*.json + npy -> gezinti/data/katalog.json 'urun' listesi ve webp golgeler."""
import json, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image
R = Path(__file__).resolve().parent.parent; K = R / "data/urun_kayit"; O = R / "gezinti/data/urun"; p = R / "gezinti/data/katalog.json"; k = json.loads(p.read_text()); sira = {}
import re
for i, m in enumerate(re.finditer(r'^    \("([a-z0-9_]+)", ', "\n".join((R / f"scripts/{a}.py").read_text() for a in ("takimlar", "urunler")), re.M)): sira[m[1]] = i
L = []
for f in K.glob("*.json"):
    u = json.loads(f.read_text()); id = u["id"]
    for e in ("ao", "g"):
        n = K / f"{id}_{e}.npy"
        if n.exists():
            a = np.load(n); a = cv2.GaussianBlur(a, (0, 0), 1.0 if e == "ao" else 1.6); a = a ** (1.15 if e == "ao" else 1) * (.92 if e == "g" else 1); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(O / f"{id}_{e}.webp", quality=82)
    u["resim"] = f"urun/{id}.webp"; L.append(u)
L.sort(key=lambda u: sira.get(u["id"], 999)); k["urun"] = L; p.write_text(json.dumps(k, ensure_ascii=False, indent=0)); print(len(L), "esya", sum(f.stat().st_size for f in O.iterdir()) // 1024, "KB")
