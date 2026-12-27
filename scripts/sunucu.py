"""Gezintiyi yalniz bu bilgisayara sunar; tarayici her acilista dosya degismis mi diye sorar (eski surum takilip kalmasin).
Bir de urun linki okur: POST /api/link {url, html, metin} -> esya bilgisi, GET /api/al?u=... -> urun fotografi ya da acik .glb.
python3 sunucu.py <klasor> <port>"""
import json, os, re, sys
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import BoundedSemaphore
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import link

PORT = int(sys.argv[2]); BIZ = {"localhost:%d" % PORT, "127.0.0.1:%d" % PORT}; FOTO, SAYFA = BoundedSemaphore(5), BoundedSemaphore(3)
IMZA = ((b"\xff\xd8\xff", "image/jpeg"), (b"\x89PNG", "image/png"), (b"GIF8", "image/gif"), (b"glTF", "model/gltf-binary"))


def tur(b):
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP": return "image/webp"
    if b[4:12] in (b"ftypavif", b"ftypavis"): return "image/avif"
    return next((t for i, t in IMZA if b.startswith(i)), None)


@contextmanager
def sira(s):
    """ayni anda sinirli is: sira 30 sn'de gelmezse bekletme, soyle"""
    if not s.acquire(timeout=30): raise link.Hata("Şu an çok iş var, birazdan tekrar dene.")
    try: yield
    finally: s.release()


class Y(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".mjs": "text/javascript", ".glb": "model/gltf-binary", ".webp": "image/webp"}; timeout = 60

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache"); super().end_headers()

    def log_message(self, *a): pass

    def yaz(self, kod, veri, ct="application/json; charset=utf-8"):
        if not isinstance(veri, bytes): veri = json.dumps(veri).encode()
        self.send_response(kod); self.send_header("Content-Type", ct); self.send_header("Content-Length", str(len(veri))); self.send_header("X-Content-Type-Options", "nosniff"); self.send_header("Cross-Origin-Resource-Policy", "same-origin"); self.end_headers(); self.wfile.write(veri)

    def bizden(self):
        """istek bu sayfanin kendisinden mi geliyor: baska bir site bu ucu kullanamasin"""
        o = self.headers.get("Origin"); return self.headers.get("Host") in BIZ and self.headers.get("Sec-Fetch-Site", "same-origin") == "same-origin" and (o is None or urlsplit(o).netloc in BIZ)

    def send_head(self):
        """dosyalar da yalniz bu bilgisayarin kendi adresinden: baska bir ad buraya yonlendirilip okunamasin"""
        return super().send_head() if self.headers.get("Host") in BIZ else self.send_error(403)

    def do_GET(self):
        if not self.path.startswith("/api/"): return super().do_GET()
        u = urlsplit(self.path)
        if u.path != "/api/al" or not self.bizden(): return self.yaz(403, {"hata": "olmaz"})
        try:
            with sira(FOTO): _, _, b = link.indir((parse_qs(u.query).get("u") or [""])[0], "resim", 25, 60)
            t = tur(b); self.yaz(200, b, t) if t else self.yaz(415, {"hata": "Bu bir fotoğraf değil."})
        except link.Hata as e: self.yaz(502, {"hata": str(e)})
        except ConnectionError: self.close_connection = True   # sayfa kapatildi, bekleyen yok
        except Exception as e: print("al:", repr(e), file=sys.stderr); self.yaz(502, {"hata": "Fotoğraf alınamadı."})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0) if re.fullmatch(r"[0-9]{1,12}", self.headers.get("Content-Length") or "") else 0
        if self.path != "/api/link" or not self.bizden() or not (self.headers.get("Content-Type") or "").startswith("application/json"): self.close_connection = True; return self.yaz(403, {"hata": "olmaz"})
        if not 0 < n < 25_000_000: self.close_connection = True; return self.yaz(413, {"hata": "Yapıştırılan sayfa çok büyük."})
        try:
            q = json.loads(self.rfile.read(n)); a = [q.get(k) if isinstance(q.get(k), str) else "" for k in ("url", "html", "metin")]
            with sira(SAYFA): r = link.linkten(a[0], a[1] or None, a[2])
            self.yaz(200, r)
        except link.Hata as e: self.yaz(200, {"ok": 0, "hata": str(e)})
        except ConnectionError: self.close_connection = True
        except Exception as e: print("link:", repr(e), file=sys.stderr); self.yaz(200, {"ok": 0, "hata": "Bu sayfadan bilgi çıkaramadım."})


ThreadingHTTPServer(("127.0.0.1", PORT), partial(Y, directory=sys.argv[1])).serve_forever()
