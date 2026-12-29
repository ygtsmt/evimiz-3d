"""Gezintiyi yalniz bu bilgisayara sunar; tarayici her acilista dosya degismis mi diye sorar (eski surum takilip kalmasin).
Bir de urun linki okur: POST /api/link {url, html, metin} -> esya bilgisi, GET /api/al?u=... -> urun fotografi ya da acik .glb.
Gercek 3D: POST /api/model3d {resim} -> {id}, GET /api/model3d?id= -> {durum} | {glb} (fal.ai Tripo; anahtar ~/.fal_key, gunde en fazla 20 model).
python3 sunucu.py <klasor> <port>"""
import datetime, json, os, re, sys, urllib.error, urllib.request
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import BoundedSemaphore
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import link

PORT = int(sys.argv[2]); BIZ = {"localhost:%d" % PORT, "127.0.0.1:%d" % PORT}; FOTO, SAYFA = BoundedSemaphore(5), BoundedSemaphore(3)
GUNLUK, UC = 20, "https://queue.fal.run/tripo3d/h3.1"; SAYAC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".model3d_sayac.json")
AYAR = dict(face_limit=40000, texture=True, pbr=True, texture_quality="standard", geometry_quality="standard", auto_size=False, enable_safety_checker=True)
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


def fal(u, g=None):
    """fal.ai kuyruguna istek; anahtar her seferinde dosyadan okunur, hicbir yere yazilmaz -> (kod, json)"""
    try: k = open(os.path.expanduser("~/.fal_key")).read().strip()
    except OSError: raise link.Hata("Gerçek 3D bu bilgisayarda açılmadı (anahtar yok).")
    q = urllib.request.Request(u, data=g and json.dumps(g).encode(), method="POST" if g else "GET", headers={"Authorization": "Key " + k, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=20) as r: return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        t = e.read().decode("utf-8", "replace")
        if re.search(r"balance|credit|billing|payment|exhausted|locked", t, re.I): raise link.Hata("fal.ai hesabında bakiye bitmiş.")
        if e.code in (401, 403): raise link.Hata("3D model anahtarı kabul edilmedi.")
        if e.code == 422: raise link.Hata("Bu fotoğraftan model yapılamadı, başka bir fotoğraf dene.")
        if e.code == 404: raise link.Hata("Bu model bulunamadı, yeniden başlat.")
        print("model3d:", e.code, t[:300], file=sys.stderr); raise link.Hata("3D model şu an yapılamıyor, birazdan tekrar dene.")
    except (urllib.error.URLError, TimeoutError): raise link.Hata("fal.ai'ye ulaşamadım. İnternetine bak.")


def sayac():
    """bugun kac model yapildi; doluysa False (dosya repoya girmez)"""
    g = datetime.date.today().isoformat()
    try: d = json.load(open(SAYAC))
    except (OSError, ValueError): d = {}
    n = d.get(g, 0) if isinstance(d.get(g), int) else 0
    if n >= GUNLUK: return False
    json.dump({g: n + 1}, open(SAYAC, "w")); return True


def resim_mi(r):
    return isinstance(r, str) and len(r) < 3_000_000 and bool(re.fullmatch(r"data:image/(?:jpeg|png|webp);base64,[\w+/]+=*", r) or re.fullmatch(r"https://[^\s\"'<>]{4,2000}", r) and not re.match(r"https://(?:localhost|127\.|10\.|192\.168\.|\[)", r, re.I))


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
        if u.path == "/api/model3d" and self.bizden(): return self.model3d_durum((parse_qs(u.query).get("id") or [""])[0])
        if u.path != "/api/al" or not self.bizden(): return self.yaz(403, {"hata": "olmaz"})
        try:
            with sira(FOTO): _, _, b = link.indir((parse_qs(u.query).get("u") or [""])[0], "resim", 25, 60)
            t = tur(b); self.yaz(200, b, t) if t else self.yaz(415, {"hata": "Bu bir fotoğraf değil."})
        except link.Hata as e: self.yaz(502, {"hata": str(e)})
        except ConnectionError: self.close_connection = True   # sayfa kapatildi, bekleyen yok
        except Exception as e: print("al:", repr(e), file=sys.stderr); self.yaz(502, {"hata": "Fotoğraf alınamadı."})

    def model3d_durum(self, id):
        if not re.fullmatch(r"[\w-]{8,64}", id): return self.yaz(400, {"hata": "olmaz"})
        try:
            _, d = fal("%s/requests/%s/status" % (UC, id)); st = d.get("status")
            if st in ("IN_QUEUE", "IN_PROGRESS"): return self.yaz(200, {"durum": "sira" if st == "IN_QUEUE" else "yapiliyor", "sira": d.get("queue_position")})
            if st != "COMPLETED": return self.yaz(502, {"hata": "Olmadı, tekrar dene."})
            try: _, o = fal("%s/requests/%s" % (UC, id))
            except link.Hata as e: return self.yaz(502, {"hata": str(e) if "bakiye" in str(e) else "Olmadı, tekrar dene."})   # is bitti ama model cikmadi: beklemek bosuna
            m = o.get("model_mesh") or {}; mu = o.get("model_urls") or {}
            g = m.get("url") or (mu.get("glb") or {}).get("url") or (mu.get("pbr_model") or {}).get("url") or ""
            self.yaz(200, {"glb": g}) if re.match(r"https://[\w.-]+\.fal\.(?:media|ai|run)/", g) else self.yaz(502, {"hata": "Olmadı, tekrar dene."})
        except link.Hata as e: self.yaz(502, {"hata": str(e)})
        except ConnectionError: self.close_connection = True
        except Exception as e: print("model3d:", type(e).__name__, file=sys.stderr); self.yaz(502, {"hata": "Olmadı, tekrar dene."})

    def model3d_baslat(self, q):
        if not resim_mi(q.get("resim")): return self.yaz(400, {"hata": "olmaz"})
        try:
            if not os.path.exists(os.path.expanduser("~/.fal_key")): raise link.Hata("Gerçek 3D bu bilgisayarda açılmadı (anahtar yok).")
            if not sayac(): return self.yaz(429, {"hata": "Bugünlük %d model hakkı doldu, yarın yeniden dene." % GUNLUK})
            _, d = fal(UC + "/image-to-3d", {**AYAR, "image_url": q["resim"]}); id = d.get("request_id") or ""
            self.yaz(200, {"id": id}) if re.fullmatch(r"[\w-]{8,64}", id) else self.yaz(502, {"hata": "3D model başlatılamadı."})
        except link.Hata as e: self.yaz(502, {"hata": str(e)})
        except Exception as e: print("model3d:", type(e).__name__, file=sys.stderr); self.yaz(502, {"hata": "3D model başlatılamadı."})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0) if re.fullmatch(r"[0-9]{1,12}", self.headers.get("Content-Length") or "") else 0
        if self.path == "/api/model3d" and self.bizden() and (self.headers.get("Content-Type") or "").startswith("application/json") and 0 < n < 3_000_000:
            try: q = json.loads(self.rfile.read(n))
            except ValueError: return self.yaz(400, {"hata": "olmaz"})
            return self.model3d_baslat(q if isinstance(q, dict) else {})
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
