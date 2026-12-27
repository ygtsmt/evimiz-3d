"""Vercel uclari icin ortak parca (yereldeki karsiligi scripts/sunucu.py)."""
import json, os, sys
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import link

SINIR = 4_300_000   # Vercel istek ve yanit siniri 4,5 MB
IMZA = ((b"\xff\xd8\xff", "image/jpeg"), (b"\x89PNG", "image/png"), (b"GIF8", "image/gif"), (b"glTF", "model/gltf-binary"))


def tur(b):
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP": return "image/webp"
    if b[4:12] in (b"ftypavif", b"ftypavis"): return "image/avif"
    return next((t for i, t in IMZA if b.startswith(i)), None)


class Uc(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def yaz(self, kod, veri, ct="application/json; charset=utf-8"):
        if not isinstance(veri, bytes): veri = json.dumps(veri).encode()
        self.send_response(kod); self.send_header("Content-Type", ct); self.send_header("Content-Length", str(len(veri))); self.send_header("Cache-Control", "no-store"); self.send_header("Cross-Origin-Resource-Policy", "same-origin"); self.end_headers(); self.wfile.write(veri)

    def bizden(self):
        """istek bu sayfanin kendisinden mi: baska bir site bu ucu kullanamasin"""
        o, h = self.headers.get("Origin"), self.headers.get("x-forwarded-host") or self.headers.get("Host"); return self.headers.get("Sec-Fetch-Site") == "same-origin" and (o is None or urlsplit(o).netloc == h)
