import json, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "py", "scripts"))
from uc import SINIR, Uc, link


class handler(Uc):
    def do_POST(self):
        n = self.headers.get("Content-Length") or ""; n = int(n) if re.fullmatch(r"[0-9]{1,12}", n) else 0
        if not self.bizden() or not (self.headers.get("Content-Type") or "").startswith("application/json"): return self.yaz(403, {"hata": "olmaz"})
        if not 0 < n < SINIR: return self.yaz(413, {"hata": "Yapıştırılan sayfa çok büyük."})
        try:
            q = json.loads(self.rfile.read(n)); a = [q.get(k) if isinstance(q.get(k), str) else "" for k in ("url", "html", "metin")]
            self.yaz(200, link.linkten(a[0], a[1] or None, a[2]))
        except link.Hata as e: self.yaz(200, {"ok": 0, "hata": str(e)})
        except Exception as e: print("link:", type(e).__name__, file=sys.stderr); self.yaz(200, {"ok": 0, "hata": "Bu sayfadan bilgi çıkaramadım."})
