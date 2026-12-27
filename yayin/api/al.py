import os, sys
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "py", "scripts"))
from uc import SINIR, Uc, link, tur


class handler(Uc):
    def do_GET(self):
        if not self.bizden(): return self.yaz(403, {"hata": "olmaz"})
        try:
            _, _, b = link.indir((parse_qs(urlsplit(self.path).query).get("u") or [""])[0], "resim", 25, 12); t = tur(b)
            if not t: self.yaz(415, {"hata": "Bu bir fotoğraf değil."})
            elif len(b) > SINIR: self.yaz(413, {"hata": "Fotoğraf çok büyük."})
            else: self.yaz(200, b, t)
        except link.Hata as e: self.yaz(502, {"hata": str(e)})
        except Exception as e: print("al:", type(e).__name__, file=sys.stderr); self.yaz(502, {"hata": "Fotoğraf alınamadı."})
