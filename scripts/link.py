"""Urun linkinden esya bilgisi: ad, tur, olcu, renk, fotograf. Sayfada olmayani ture gore tahmin eder, neyin tahmin oldugunu soyler.
Yalniz Python'un kendisi + macOS'taki curl.  Deneme: python3 scripts/link.py <url> [kayitli.html]
Sayfalar yabanci veridir: ayri bir surecte, sureyle sinirli okunur (ayri)."""
import bisect, html as H, http.client, ipaddress, itertools, json, math, os, re, shutil, socket, ssl, subprocess, sys, tempfile, time, zlib
from urllib.parse import quote, unquote, urljoin, urlsplit

TURLER = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../gezinti/data/turler.json"), encoding="utf-8")); TUR = {t["id"]: t for t in TURLER}
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36"
_K = str.maketrans("äÄçğıöşüâîûÇĞİÖŞÜÂÎÛI×✕*″”“’‘´`\u00a0–—", "aacgiosuaiucgiosuaiuixxx\"\"\"'''' --")
_KUC = {i: i + 32 for i in range(65, 91)}   # yalniz A-Z: "İ".lower() iki harf olup yerleri kaydirir
duz = lambda s: (s or "").translate(_K).translate(_KUC)   # harf sayisi degismez: yerler asil metinle ayni kalir


class Hata(Exception):
    def __init__(self, m, url=""): super().__init__(m); self.url = url   # url: yonlendirmeler sonunda varilan adres


# ------------------------------------------------------------------ indirme
def _adres(url):
    """yalniz internetteki http(s) adresleri; ev agindaki cihazlara istek gitmesin -> (duzgun url, port, ip)"""
    try:
        u = urlsplit(url.strip()); host = (u.hostname or "").encode("idna").decode().lower(); port = u.port or (443 if u.scheme == "https" else 80)
        if u.scheme not in ("http", "https") or u.username or not re.fullmatch(r"[a-z0-9]([a-z0-9.-]*[a-z0-9])?\.[a-z][a-z0-9-]*[a-z0-9]", host): raise Hata("Bu bir internet adresi değil.")
        if port not in (80, 443): raise Hata("Bu bir mağaza adresi değil.")
        ip = sorted({a[4][0] for a in socket.getaddrinfo(host, port, proto=socket.IPPROTO_TCP)}, key=lambda a: ":" in a)
        if not ip or any(not ipaddress.ip_address(a.split("%")[0]).is_global for a in ip): raise Hata("Bu bir internet adresi değil.")
    except OSError: raise Hata("Bu adrese ulaşılamadı. Linki ve interneti kontrol et.")
    except (ValueError, UnicodeError): raise Hata("Bu bir internet adresi değil.")
    guvenli = "%/:=&?~+!$,;'@()*"; return "%s://%s%s%s" % (u.scheme, host, quote(u.path or "/", safe=guvenli), "?" + quote(u.query, safe=guvenli) if u.query else ""), port, ip[0]


def _cek(url, port, ip, kal, mb, kabul, kav):
    """curl'un olmadigi yerde (Vercel) tek istek, Python'un kendisiyle -> (kod, yonlendirme, tur, veri)"""
    u = urlsplit(url); host = u.hostname; son = time.monotonic() + kal; http.client._MAXHEADERS = 400
    try:
        s = socket.create_connection((ip, port), timeout=min(8, kal))
        if u.scheme == "https": s = ssl.create_default_context().wrap_socket(s, server_hostname=host)
        b = http.client.HTTPConnection(host, port); b.sock = s
        try:
            cer = "; ".join("%s=%s" % (k, v) for (al, k), v in kav.items() if host == al or host.endswith("." + al)); s.settimeout(max(1, son - time.monotonic()))
            b.request("GET", (u.path or "/") + ("?" + u.query if u.query else ""), headers={"Host": host, "User-Agent": UA, "Accept": kabul, "Accept-Language": "tr-TR,tr;q=0.9,en;q=0.5", "Accept-Encoding": "gzip, deflate", "Connection": "close", **({"Cookie": cer} if cer else {})}); r = b.getresponse()
            for c in r.headers.get_all("Set-Cookie") or []:
                m = re.match(r"\s*([^=;\s]+)=([^;]*)", c); a = re.search(r"(?i);\s*domain=\.?([a-z0-9.-]+)", c); al = a.group(1).lower() if a else host
                if m and "." in al and (host == al or host.endswith("." + al)) and len(kav) < 80: kav[al, m.group(1)] = m.group(2)
            tur, yon = r.headers.get("Content-Type") or "", r.headers.get("Location") or ""
            if 300 <= r.status < 400 and yon: return str(r.status), yon.encode("latin-1", "replace").decode("utf-8", "replace"), tur, b""
            sik = (r.headers.get("Content-Encoding") or "").lower(); z = zlib.decompressobj(47) if sik in ("gzip", "deflate", "x-gzip") else None; veri, sinir = bytearray(), mb << 20
            if sik and not z and sik != "identity": raise Hata("Sayfa açılmadı.")
            while len(veri) <= sinir:
                if r.isclosed(): return str(r.status), "", tur, bytes(veri)   # icerik bitince baglanti kapanir
                kaldi = son - time.monotonic()
                if kaldi <= 0: raise Hata("Sayfa çok yavaş, açılmadı.")
                s.settimeout(kaldi); p = r.read1(65536)
                if not p: return str(r.status), "", tur, bytes(veri)
                veri += z.decompress(p, sinir + 1 - len(veri)) if z else p
            raise Hata("Sayfa açılmadı.")
        finally: s.close()
    except (OSError, http.client.HTTPException, zlib.error, ValueError): raise Hata("Sayfa çok yavaş, açılmadı." if time.monotonic() >= son else "Sayfa açılmadı.")


def indir(url, tur="sayfa", sn=20, mb=12):
    """-> (son adres, icerik turu, bayt). Yonlendirmeyi elle izler ki her durak denetlensin; hepsinin toplam suresi sn."""
    son = time.monotonic() + sn; curl, kav = shutil.which("curl") and not os.environ.get("CURLSUZ"), {}
    with tempfile.TemporaryDirectory() as d:
        kap, cer = os.path.join(d, "g"), os.path.join(d, "c")
        for _ in range(8):
            url, port, ip = _adres(url); kal = son - time.monotonic()
            if kal < 1: break
            kabul = "image/avif,image/webp,image/png,image/jpeg,*/*;q=.5" if tur == "resim" else "text/html,application/xhtml+xml;q=.9,*/*;q=.8"
            if not curl: kod, yon, ct, veri = _cek(url, port, ip, kal, mb, kabul, kav)
            else:
                # ulimit: sikistirilmis yanit acilinca da sinir gecilmesin; -g: adresteki [1-9] coklu istek olmasin; --connect-to: denetlenen adrese baglansin
                try: r = subprocess.run(["/bin/sh", "-c", 'ulimit -f %d; exec curl "$@"' % (mb * 2048), "sh", "-q", "-g", "-sS", "--compressed", "--proto", "=http,https", "--connect-timeout", "8", "-m", "%.1f" % kal, "--max-filesize", str(mb << 20), "-A", UA, "-H", "Accept-Language: tr-TR,tr;q=0.9,en;q=0.5", "-H", "Accept: " + kabul,
                                         "-b", cer, "-c", cer, "--connect-to", "::%s:%d" % ("[%s]" % ip if ":" in ip else ip, port), "-o", kap, "-w", "%{http_code}\n%{redirect_url}\n%{content_type}", "--url", url], capture_output=True, text=True, errors="replace", timeout=kal + 3)
                except subprocess.TimeoutExpired: break
                if r.returncode: raise Hata("Sayfa açılmadı.")
                kod, yon, ct = (r.stdout.split("\n") + ["", "", ""])[:3]
            if kod.startswith("3") and yon: url = _bagla(url, yon); continue
            if curl: veri = open(kap, "rb").read((mb << 20) + 1) if os.path.exists(kap) else b""
            if kod != "200": raise Hata("yogun" if kod == "429" else "okutmuyor" if kod in ("202", "401", "403", "405", "503") else "Sayfa bulunamadı." if kod in ("404", "410") else "Sayfa açılmadı.", url)
            return url, ct, veri
    raise Hata("Sayfa çok yavaş, açılmadı.")


# ------------------------------------------------------------------ sayfayi metne cevirme
def _bagla(url, x):
    try: return urljoin(url, H.unescape(x.strip()))
    except ValueError: return ""


_BLOK = re.compile(r"</?(?:p|div|li|ul|ol|tr|table|tbody|thead|section|article|h[1-6]|br|hr|dl|dt|header|footer|main|aside|nav|button|figure|option|select|label)\b[^<>]*>", re.I); _AC = re.compile(r"<!--|<(style|noscript|svg|template|script)\b([^<>]{0,2000})>", re.I)


def ayir(h):
    """-> (betiksiz html, [(betik ozellikleri, icerik)]). Bir geciste, kapanmamis etikette takilmadan."""
    out, bet, i, yok, k, ek = [], [], 0, set(), h.translate(_KUC), []
    for m in iter(lambda: _AC.search(h, i), None):
        t = (m.group(1) or "!").lower(); son = "-->" if t == "!" else "</" + t; j = -1 if t in yok else k.find(son, m.end()); out += [h[i:m.start()], " "]
        if j < 0: yok.add(t); i = m.end(); continue
        if t == "script": bet.append((m.group(2) or "", h[m.end():j]))
        if t == "template" and j - m.end() < 60000: ek.append(ayir(h[m.end():j])[0])
        g = h.find(">", j); i = g + 1 if g >= 0 else len(h)
    return "".join(out) + h[i:] + "".join("<div>%s</div>" % x for x in ek[:40]), bet


def metne(h):
    if "<!--" in h or re.search(r"<(?:style|noscript|svg|template|script)\b", h, re.I): h = ayir(h)[0]
    h = re.sub(r"\s+", " ", h); h = re.sub(r"(?i)<t[dh]\b[^<>]*>(?:(?!</?t[dhr]\b|</?table).){0,400}?</t[dh]>", lambda m: re.sub(r"(?i)<(?:br|/?p|/?div)\b[^<>]*>", " ", m.group(0)), h); h = re.sub(r"(?i)</dt> ?<dd[^<>]*>|</t[dh]> ?<t[dh][^<>]*>", " : ", h); h = _BLOK.sub("\n", h); h = re.sub(r"<[^<>]+>", " ", h)
    return "\n".join(x for x in (re.sub(r"[ \t]+", " ", s).strip() for s in H.unescape(h).replace("\u00a0", " ").replace("\u200b", "").split("\n")) if x)


def _json(bet):
    """ld+json parcalari, duz liste"""
    out = []

    def gez(x):
        if isinstance(x, list): [gez(i) for i in x]
        elif isinstance(x, dict): out.append(x); [gez(v) for v in x.values() if isinstance(v, (list, dict))]
    for oz, t in bet:
        if "ld+json" not in oz.lower(): continue
        t = t.strip().rstrip(";")
        for a in (t, H.unescape(t), re.sub(r"[\x00-\x1f]+", " ", t)):
            try: gez(json.loads(a, strict=False)); break
            except (ValueError, RecursionError): continue
    return out


def _tip(x, *ad):
    t = x.get("@type") or ""; return any(a.lower() in [str(i).lower().replace("\\/", "/").rsplit("/", 1)[-1] for i in (t if isinstance(t, list) else [t])] for a in ad)


_oz = lambda t: {k.lower(): H.unescape(b or c) for k, b, c in re.findall(r"""([\w:-]+)\s*=\s*(?:"([^"]*)"|'([^']*)')""", t)}


def _meta(h):
    m = {}
    for t in re.findall(r"(?i)<meta\b([^<>]{0,4000})>", h):
        a = _oz(t); k = a.get("property") or a.get("name") or a.get("itemprop")
        if k and a.get("content"): m.setdefault(k.lower(), []).append(a["content"].strip())
    return m


def betik_ciftleri(bet):
    """script icindeki {"name":"Genislik","value":"80 cm"} turu ciftler -> 'Genislik : 80 cm' satirlari"""
    s = "\n".join(t for _, t in bet if len(t) < 6_000_000); s = s.replace('\\\\"', '"').replace('\\"', '"').replace("\\/", "/"); s = re.sub(r"\\\\?u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), s); s = s.encode("utf-16", "surrogatepass").decode("utf-16", "replace")
    ad = r'"(?:name|key|label|title|attributeName|attribute|displayName|propertyName|text|header|Name|Key|Title)"\s*:\s*"([^"]{1,60})"'; dg = r'"(?:value|values|valueName|displayValue|attributeValue|description|text|content|Value|valueText)"\s*:\s*\[?\s*(?:\{[^{}]{0,120}?"(?:name|value)"\s*:\s*)?"?([^"\]}{]{1,120})"?'
    out = []
    for a, b in ((ad, dg), (dg, ad)):
        for m in re.finditer(a + r'\s*,(?:\s*"[\w]+"\s*:\s*(?:"[^"]{0,80}"|[\w.\-]+|\[\])\s*,){0,5}\s*' + b, s):
            x, y = m.groups(); x, y = (x, y) if a is ad else (y, x)
            if re.search(r"\d", y) or re.search(r"renk|colou?r", duz(x)): out.append("%s : %s" % (x.strip(), y.strip()))
    for k, v in re.findall(r'"(width|height|depth|genislik|yukseklik|derinlik|Width|Height|Depth|Length|length)"\s*:\s*"(\d[\d.,]*\s*(?:cm|mm|m))"', s): out.append("%s : %s" % (k, v))
    return "\n".join(H.unescape(re.sub(r"<[^<>]+>", " ", i)) for i in dict.fromkeys(out)), s


# ------------------------------------------------------------------ olcu bulma
SAYI = r"(\d{1,4}(?:[.,]\d{1,3})?)"; BR = r"((?:cm|mm|mt|m|santim\w*|inch(?:es)?|inc|in)(?![a-wyz])|\")?"
EKSEN = {"w": "genislik|genisligi|width|breite|en|eni|g|w", "l": "uzunluk|uzunlugu|length|boy|boyu|u|l|b", "d": "derinlik|derinligi|depth|tiefe|d", "h": "yukseklik|yuksekligi|height|hohe|y|h", "c": "cap|capi|diameter|ø|r"}
_EK = {a: k for k, v in EKSEN.items() for a in v.split("|")}
KOTU = re.compile(r"paket|koli\b|kolisi|kutu olcu|ambalaj|package|packaging|karton|carton|monte edilmemis|demonte|\boturma|\boturum|oturak|koltuk ici|kolcak|kol yuksek|kol genis|\bsirt|ayak yuksek|ayak boy|ayak ucu|\bbacak|minder|yastik|kirlent|cekmece|\braf(?!ia|ya)|\bic (?:olcu|genis|derin|yuksek|hacim)|\(ic\)|kablo|kordon|hav yuk|kalinli|\bmax|\bmaks|minimum|en fazla|tasima|agirlik|serbest|montaj|\bkurulum|govde ici|ekran|kapasite|\bnis\b|delik|bosluk|acik (?:hali|olcu|genis|uzun|en\b|boy|konum|pozisyon)|\(acik\)|acildigi|acilmis|yatak (?:olcu|genis|uzun|boy|yuzey|hali|konum)|\(yatak\)|\btabla|sunger|profil|\bboru|cikis cap|\bbaca|\bsifon|saksi (?:olcu|ozel|yuk|gen|cap)|\bkaide|dis unite"
                  r"|\bseat|\barms?\b|armrest|\blegs?\b|\bback ?(?:height|rest)|mattress|drawer|\bshelf|shel(?:f|ves)\b|cushion|under furniture|clearance|cable|cord\b|opened|extended|as a bed|pile|thickness|\bload|weight|internal|inner|inside")
BASLIK = re.compile(r"(?:net )?(?:weights?|agirlik\w*) ?(?:&|and|ve|/) ?(?:dimensions?|sizes?|boyut\w*|olcu\w*)|(?:dimensions?|boyut\w*|olcu\w*) ?(?:&|and|ve|/) ?(?:weights?|agirlik\w*)"); PAKET = re.compile(r"paket|koli\b|ambalaj|package|packaging|kutu olcu|monte edilmemis|demonte|saksi (?:olcu|ozel)"); DAHIL = re.compile(r"(?:arka )?(?:yastik\w*|minder\w*) dahil|including back cushions?|incl\w*\.? back cushions?|saksi dahil")


def cm(s, b, etiket=""):
    s = s.replace(".", "").replace(",", ".") if re.fullmatch(r"\d{1,3}\.\d{3}", s) and not (b and (b == '"' or b.startswith("in"))) else s.replace(",", "."); v = float(s); b = b or ""
    if not b: b = "mm" if re.search(r"\bmm\b", etiket) else "m" if re.search(r"\((?:m|mt)\)", etiket) else "cm"
    return v / 10 if b == "mm" else v * 100 if b in ("m", "mt") else v * 2.54 if b == '"' or b.startswith("in") else v


_S2 = SAYI + r"(?:\s*[/\-]\s*\d{2,4}(?:[.,]\d+)?)?"   # 210/289x105: acilan masa, 121-131: ayarli yukseklik; ilki alinir
_AX = "|".join(sorted((a for a in _EK if a not in "ø"), key=len, reverse=True)); _SN = r"[ \t]*(?:\(?[ \t]*(%s)\b[ \t]*\)?[ \t]*)?" % _AX; _ON = r"[ \t]*(?:(%s)[ \t]*[:.]?[ \t]*)?" % _AX
UCLU = re.compile(r"(?:(?<![a-z0-9])(%s)[ \t]*[:.]?[ \t]*)?(?<![\d.,x/])" % _AX + _S2 + r"[ \t]*" + BR + _SN + "x" + _ON + _S2 + r"[ \t]*" + BR + _SN + "(?:x" + _ON + _S2 + r"[ \t]*" + BR + r"(?:[ \t]*\(?[ \t]*(%s)\b(?![ \t]*(?:\(?cm\)?)?[ \t]*[x/\-]))?)?(?![\dx])" % _AX)
SIRA = re.compile(r"\b(%s)\b\.?\s*(?:\(?cm\)?)?\s*[x/\-]\s*\b(%s)\b\.?\s*(?:\(?cm\)?)?(?:\s*[x/\-]\s*\b(%s)\b)?" % ((_AX,) * 3)); SIRA3 = re.compile(r"\b([gwdhyube])[x.]?([gwdhyube])(?:[x.]?([gwdhyube]))?\b")
UZUN = "|".join(sorted((a for a in _EK if len(a) > 1), key=len, reverse=True))
ETIKET = re.compile(r"(?:\b|(?<=sol)|(?<=sag))(%s)\b((?:\s*\([^)\d]{0,20}\))?[^\n\d:=|x]{0,28}?)\s*([:=|\-]*)\s*(?:yaklasik\s*|~\s*)?" % UZUN + SAYI + r"[ \t]*" + BR + r"(?![\dx%])(?!\s*x\s*\d)(?!\s*(?:px|rem|em|vh|vw|pt)\b)"); HARF = re.compile(r"(?<![a-z\d])([gwdhyub])\s*[:=.]?\s*" + SAYI + r"[ \t]*(cm|mm|m)\b"); HARF2 = re.compile(r"(?<![a-z\d])([gwdhyub])\s*[:=.]\s*" + SAYI + r"(?![\d%])(?!\s*(?:px|rem|em|cm|mm|m)\b)")
SECENEK = re.compile(r"^\s*(\d{2,4}\s*x\s*\d{2,4})\s*(?:cm|mm)?\s*(?:\([^)]{0,30}\))?\s*$"); TERS = re.compile(r"(?<![\d.,x])" + SAYI + r"\s*(cm|mm|m)\s+(%s|capinda\w*|eninde\w*|genisliginde\w*|yuksekliginde\w*|boyunda\w*|derinliginde\w*|uzunlugunda\w*|wide|deep|high|tall)\b(?!\s*[:=]?\s*\d)" % UZUN)
TEKBAS = re.compile(r"^(?:[^\d]{0,24}?\b(%s)\b[^\d]{0,16}|([gwdhyu])\s*:?)$" % UZUN); TEKDEG = re.compile(r"^:?\s*" + SAYI + r"[ \t]*" + BR + r"\s*$"); YALIN = re.compile(r"(?<![\d.,x*/])(\d{2,3})\s*(?:cm|santim)\b(?!\s*x)"); OLCU1 = re.compile(r"\b(?:olcu|ebat|boyut|size)\w*\s*(?:\(cm\))?\s*[:|]?\s*(\d{2,3})\s*cm\b(?!\s*(?:\([^()\n]{0,40}\)\s*)?x)")


def _eks(s): return next((k for a, k in (("cap", "c"), ("en", "w"), ("genis", "w"), ("wide", "w"), ("yuksek", "h"), ("high", "h"), ("tall", "h"), ("boyu", "l"), ("derin", "d"), ("deep", "d"), ("uzun", "l")) if s.startswith(a)), None)


def kesir(s):
    """19 3/4 " -> 19.75 " (yalniz inch yazan metinde)"""
    if '"' not in s and "inch" not in s: return s
    s = re.sub(r"(\d{1,3})\s+(\d)/(\d{1,2})(?=\s*(?:\"|x|inch))", lambda m: "%g" % (int(m[1]) + int(m[2]) / max(1, int(m[3]))), s); return re.sub(r"(?<!\d)(\d{2})([1357])/([248])(?!\d)", lambda m: "%g" % (int(m[1]) + int(m[2]) / int(m[3])), s)


def olculer(metin, puan, ad=False, izin=None, birim=""):
    """metindeki olcu adaylari: [(puan, {eksen: cm} | {liste, eksen}, parca)]. ad: bu bir urun adi (tek basina '105 cm' da sayilir). izin: bu turde kotu sayilmayan soz (raf)"""
    izin = "|".join(filter(None, (izin, "demonte|montaj|profil" if ad else ""))) or None; metin = re.sub(r"[ \t]{2,}", " ", metin.replace("\r", "")); metin = "\n".join(re.sub(r"(?:[ \t]*:[ \t]*){2,}", " : ", s) for s in kesir(metin).split("\n")); T = re.sub(r"(?<=\d)h(?=\d)", "x", duz(metin)); A = []; satir = T.split("\n"); asil = metin.split("\n")
    kotu = lambda s: any(not (izin and re.search(izin, m.group(0))) for m in KOTU.finditer(BASLIK.sub(" ", DAHIL.sub(" ", s))))
    # 'Paket olculeri' basligi altindaki satirlar urunun kendi olcusu degil
    kot, bas = [], None
    for i, s in enumerate(satir):
        if re.search("monte edilmis|urun olcu|genel olcu|urun boyut", s): bas = None
        elif PAKET.search(s) and "dahil" not in s and not re.search(r"\d\s*(?:cm|mm|x)", s) and len(s) < 60: bas = i
        elif bas is not None and (i - bas > 12 or len(s) < 50 and not re.search(r"\d", s) and re.search(r"olcu|boyut|ozellik|malzeme|bakim|teslim|yorum", s)): bas = None
        kot += [bas is not None] * (len(s) + 1)
    kot += [False] * 3
    sec, dizi = set(), []
    for i, s in enumerate(satir + [""]):
        m = SECENEK.match(s)
        if m: dizi.append((i, m.group(1)))
        elif dizi:
            if len({o for _, o in dizi}) >= 4: sec |= {i for i, _ in dizi}
            dizi = []
    bas_ = [0]
    for s in satir: bas_.append(bas_[-1] + len(s) + 1)
    ac, yr = None, 0
    for i, s in enumerate(satir):
        if len(s) < 40 and s.endswith(":") and not re.search(r"\d", s): ac = i if re.search(r"\bacik\b|\bacilmis|\bopen\b|\bextended\b|ausgezogen", s) else None
        elif ac is not None and i - ac > 6: ac = None
        if ac is not None:
            for q in range(yr, yr + len(s) + 1): kot[q] = True
        yr += len(s) + 1

    def ceza(i, j):
        b = T.rfind("\n", 0, i) + 1; b = T.rfind("\n", 0, b - 1) + 1 if b > 1 and not T[b:i].strip() and T[b - 2] == ":" and b - T.rfind("\n", 0, b - 1) < 60 else b; a = max(b, i - 60 if b < T.rfind("\n", 0, i) + 1 else i - 45); on = re.sub(r"\b(maks?|max|min)\. ", r"\1 ", T[a:i]); on = on if PAKET.search(on) else re.split(r"[;|,/]|\. |\d\s*(?:cm|mm)\b", on)[-1]; b = T[i:j]
        return -6 if kot[i] or kotu(on + b) else (.6 if re.search("dahil|basligi|headboard|toplam|overall|including|total|monte edilmis|urun olcu|kapali|closed", on + b) else 0) - (1.5 if re.search(r"\barka\s*$", on) else 0) - (1 if re.search(r"\b(?:taban|base|abajur|sapka|shade)\b", on) else 0) - (1.5 if re.search(r"footboard|ayak ?ucu", on + b) else 0) - i / (len(T) + 1) * .5
    for m in UCLU.finditer(T):
        g = m.groups(); n = [(g[1], g[2], g[3] or g[0]), (g[5], g[6], g[7] or g[4])] + ([(g[9], g[10], g[11] or g[8])] if g[9] else []); bs = [b for _, b, _ in n if b]
        cev = T[max(0, m.start() - 70):m.start()] + " ~ " + T[m.end():m.end() + 60].split("\n")[0]
        if not bs and not re.search(r"olcu|ebat|boyut|\bcm\b|size|dimension", cev) and not ad and puan < 5: continue
        if sec and bisect.bisect_right(bas_, m.start()) - 1 in sec: continue
        if re.match(r"(?:3840|1920|2560|1366|7680|4096|1280)\s*x\s*(?:2160|1080|1440|768|4320|720)", T[m.start():]): continue
        if re.match(r"\s*(?:mah|w\b|watt|volt|v\b|hz|px|mp\b|lt|kg|adet|taksit)", T[m.end():]): continue
        b = bs[-1] if bs else "mm" if re.search(r"\bmm\b", cev) else birim; v = [cm(x, y or b) for x, y, _ in n]
        if not bs and not birim and len(v) == 3 and min(v) >= 100 and max(v) > 400: v = [x / 10 for x in v]   # birimsiz mm
        et = [_EK.get(e or "") for *_, e in n]; on = T[max(0, m.start() - 60):m.start()].split("\n"); on = " ".join(on[-2:]); ar = T[m.end():m.end() + 60].split("\n")[0]; s = next((q for q in (SIRA.search(on), SIRA.search(ar), SIRA3.search(on) if re.search(r"\([gwdhyubex.]{3,6}\)", on) else None, SIRA3.search(ar) if re.match(r"\s*(?:cm|mm)?\s*\(?[gwdhyube][x.]?[gwdhyube]", ar) else None) if q), None)
        ek = [e for e in et if e]; k = et if len(ek) == len(n) and len(set(ek)) == len(n) else [_EK.get(i, "w") for i in s.groups() if i][:len(n)] if s and len([i for i in s.groups() if i]) >= len(n) else None; k = k if k and len(set(k)) == len(k) else None
        bag = k or ad or re.search("olcu|ebat|boyut|dimension|size", cev); A.append((puan + (2 if len(n) == 3 and bag else .4 if len(n) == 3 else 0 if bag else -2) + (1 if k else 0) + (.5 if bs else 0) + (1 if re.search("olcu|ebat|boyut|dimension|size", cev) else 0) + ceza(m.start(), m.end()), {"liste": v, "eksen": k, "bb": not bs and not birim}, metin[m.start():m.end()]))
    E = []   # etiketli tek olculer: (yer, bitis, eksen, deger, puan)
    for m in ETIKET.finditer(T):
        e, ara, ay, s, b = m.groups(); on = T[max(0, m.start() - 6):m.start()].strip()
        if not b and not ay and "cm" not in ara and "mm" not in ara or b == "m" and float(s.replace(",", ".")) > 9: continue
        if e in ("en", "eni", "boy", "boyu", "cap") and not ay and not b: continue
        x, q = cm(s, b, ara), puan + (1 if ay else 0) + (.5 if b or "cm" in ara else 0) + ceza(m.start(), m.end())
        if _EK[e] == "w" and re.search(r"\b(sol|sag)$", on): A.append((q, {"yan": x}, metin[m.start():m.end()])); continue
        E.append((m.start(), m.end(), _EK[e], x, q))
    for q in (HARF, HARF2):
        for m in q.finditer(T): E.append((m.start(), m.end(), _EK[m.group(1)], cm(m.group(2), m.group(3) if q is HARF else ""), puan + .3 + ceza(m.start(), m.end())))
    for m in TERS.finditer(T): A.append((puan + ceza(m.start(), m.end()), {_EK.get(m.group(3)) or _eks(m.group(3)): cm(m.group(1), m.group(2))}, metin[m.start():m.end()]))
    for m in OLCU1.finditer(T): A.append((puan + ceza(m.start(), m.end()), {"yalin": float(m.group(1))}, metin[m.start():m.end()]))
    for m in re.finditer(r"\bkapali(?:yken| iken| hal\w*| oldugunda| konum\w*)[^\d\n]{0,25}?" + SAYI + r"[ \t]*(cm|mm)\b(?!\s*x)(?![^\n.;,]{0,12}(?:yuksek|derin))", T): A.append((puan + 4.5, {"kapali": cm(m.group(1), m.group(2))}, metin[m.start():m.end()]))
    yer = 0
    for i, s in enumerate(satir):
        if i + 1 < len(satir) and len(s) < 48:   # etiket bir satirda, deger alttakinde
            m, n = TEKBAS.match(s), TEKDEG.match(satir[i + 1])
            if m and n and (n.group(2) or re.search(r"\b(cm|mm)\b", s)): j = m.start(1) if m.group(1) else 0; E.append((yer + j, yer + len(s) + 1 + len(satir[i + 1]), _EK[m.group(1) or m.group(2)], cm(n.group(1), n.group(2), s), puan + 1.5 + ceza(yer + j, yer + len(s))))
        # tablo: ust satir Genislik : Derinlik : Yukseklik, altinda sayilar
        h = re.split(r"\s*:\s*", s) if s.count(":") >= 2 else []; h = [re.sub(r"\s*\(?(cm|mm)\)?\s*$", "", x) for x in h]; he = [_EK.get(x) for x in h]
        if len([x for x in he if x]) >= 2 and not re.search(r"\d", s):
            for j in range(i + 1, min(i + 5, len(satir))):
                d = re.split(r"\s*:\s*", satir[j])
                if len(d) < 3 or not re.search(r"\d", satir[j]): break
                o = {}; fark = len(d) - len(h)
                for c, e in enumerate(he):
                    q = re.match(SAYI + r"[ \t]*" + BR + r"(?:[ \t]*[/(]?[ \t]*\d{1,3}(?:[.,]\d+)?[ \t]*(?:\"|in\b|inch\w*)?[ \t]*\)?)?\s*$", d[c + fark] if 0 <= c + fark < len(d) else "") if e else None
                    if q: o[e] = cm(q.group(1), q.group(2), s)
                if len(o) > 1: A.append((puan + 3 - (j - i) * .4 + (-6 if kotu(d[0]) or re.search(r"\bacik\b", d[0]) else 0), {"liste": list(o.values()), "eksen": list(o)}, asil[j].strip()))
        yer += len(s) + 1
    # yan yana yazilmis Genislik, Derinlik, Yukseklik: birlikte bir uclu
    son = []
    for a, b, e, x, q in sorted(E):
        A.append((q, {e: x}, metin[a:b].replace("\n", " ")))
        if q > 0 and e != "c" and not re.search(r"\barka\s*$", T[max(0, a - 8):a]):
            son = [y for y in son if a - y[0] < 130 and y[2] != e] + [(a, b, e, x, q)]
            if len(son) == 3 and "h" in [y[2] for y in son]: A.append((min(y[4] for y in son) + 2, {"liste": [y[3] for y in son], "eksen": [y[2] for y in son]}, metin[son[0][0]:b].replace("\n", " "))); son = []
    if ad and not UCLU.search(T):
        for m in YALIN.finditer(T):
            if not any(a <= m.start() < b for a, b, *_ in E): A.append((puan - 1.5 + ceza(m.start(), m.end()), {"yalin": float(m.group(1))}, metin[m.start():m.end()]))
    return A


def uy(v, d):
    """deger bu tur icin ne kadar olasi (0 = tam)"""
    return abs(math.log(max(v, .1) / d))


def olcu_sec(A, t):
    """adaylardan en, derinlik, yukseklik. t: tur"""
    D = dict(zip("wdh", t["olcu"])); duv = tuple(t.get("iki", "wd")); esnek = t.get("esnek", 1.0); ana = t.get("uzun", "w")[0]; C = {"w": [], "d": [], "h": []}; Y = {}; Z = []; BZ = set(); GN = set(); U = []; A = [a for a in A if a[0] > 0]; hali = t["id"] == "hali"
    sinir = lambda e: t.get("sinir", {}).get(e, esnek + (.6 if e == "h" and t.get("yatak") else 0))
    if hali and any("liste" in o and p > 3 for p, o, _ in A): A = [a for a in A if "liste" in a[1] or "h" in a[1]]   # '160x230' varken rulo boyu gibi tekli olculer karismasin
    has = lambda e: any(e in o for p, o, _ in A if "liste" not in o)
    # 'En 90, Boy 160' : boy bazen en, bazen derinlik, ayakta duran esyada yukseklik
    ds = lambda e: max(((p, o[e]) for p, o, _ in A if e in o), default=(0, 0))[1]; lh = has("l") and not (t.get("esit") and ana == "h") and not has("d") and (has("w") or ana == "d") and (has("h") or ana != "h" and "h" not in duv); buyuk = max(ds("l"), ds("w"))
    yan = sorted({round(o["yan"]) for p, o, _ in A if "yan" in o}, reverse=True)
    if len(yan) > 1 and t["id"] == "kose": A += [(9, {"w": yan[0]}, "sol/sağ genişlik"), (9, {"d": yan[1]}, "sol/sağ genişlik")]
    A = [(p, {"w": o["kapali"]} if "kapali" in o else o, x) for p, o, x in A if "kapali" not in o or t["id"] in ("masa", "mutfakmasa", "yuvarlakmasa", "calisma")]
    for p, o, parca in A:
        if "liste" in o:
            v, k = list(o["liste"]), o["eksen"]; tam = k and len(v) == 3
            if o.get("bb") and len(v) == 2 and min(v) >= 200:
                sap = lambda w: min(max(uy(a, D[x]) - sinir(x), uy(b, D[y]) - sinir(y)) for x, y in (duv, duv[::-1]) for a, b in (w,))
                if sap(v) > .35 and sap([x / 10 for x in v]) <= .35: v = [x / 10 for x in v]
            if len(v) == 3:
                if k and "l" in k: b = [e for e in "wdh" if e not in k]; k = [e if e != "l" else b[0] if len(b) == 1 else "w" for e in k]; k = k if len(set(k)) == 3 else None
                if k and "c" in k: k = None
                if k and o["eksen"].count("l") and not hali:   # En/Boy: buyuk olan esyanin uzun kenari
                    i, j = k.index("w"), k.index("d")
                    if ana != "h" and (v[i] < v[j]) == (ana != "d"): v[i], v[j] = v[j], v[i]
                aday = list(itertools.permutations("wdh")); hata = {q: sum(uy(x, D[e]) for x, e in zip(v, q)) for q in aday}; ilk = tuple(k) if k and sorted(k) == ["d", "h", "w"] else ("w", "d", "h"); iyi = min(aday, key=lambda q: hata[q]); q = ilk if hata[ilk] < hata[iyi] + (.95 if k else .5) else iyi
            else:
                if k and "c" in k: q = tuple("w" if e == "c" else e for e in k)
                elif k and "l" in k: q = tuple((ana if e == "l" else "d" if ana == "w" else e) for e in k)
                else: q = tuple(k) if k and set(k) <= set("wdh") else duv
                q = q if len(set(q)) == 2 and not hali else duv; ters = uy(v[0], D[q[0]]) + uy(v[1], D[q[1]]) - uy(v[1], D[q[0]]) - uy(v[0], D[q[1]])
                if ters > (.9 if k else .35): v = v[::-1]
            if hali: i, j = q.index("w"), q.index("d") if "d" in q else 0; v[i], v[j] = max(v[i], v[j]), min(v[i], v[j])
            for i, e in enumerate(q):
                if D[e] >= 30 and uy(v[i], D[e]) > 1.5 and uy(v[i] / 10, D[e]) < .7: v[i] /= 10; BZ.add((e, round(v[i]), parca))   # 580 cm derin koltuk: sayfada mm yerine cm yazilmis
            if max(uy(x, D[e]) - sinir(e) for x, e in zip(v, q)) > (1.6 if tam and p > 5 else .35):   # uc kenari da adiyla yazan sayfaya guven
                if p > 5 and len(v) == 3 and not o.get("bb") and max(uy(x, D[e]) - sinir(e) for x, e in zip(v, q)) < 1.6: Z.append((p, dict(zip(q, v)), parca, p))
                continue
            U.append((p - .3 * min(2, sum(uy(x, D[e]) for x, e in zip(v, q))), dict(zip(q, v)), parca, p))
        else:
            for e, x in o.items():
                if e == "yan": continue
                if e == "yalin": e = min(sorted(set(t.get("uzun", "w") + ("w" if t["id"] in ("camasir", "dusakabin", "buzdolabi", "gardiropbuz", "firin", "dolap") else ""))), key=lambda q: uy(x, D[q])) if t["id"] not in ("sarkit", "lambader") else "w"
                if e == "c":
                    if uy(x, D["w"]) < sinir("w"): C["w"].append((p, x, parca)); C["d"].append((p, x, parca))
                    continue
                if lh and e in "lw" and has("w"): e = (ana if ana != "h" else "w") if x == buyuk else "d" if ana != "d" else "w"
                elif e == "l": e = "h" if "h" in duv and not has("h") else min(t.get("uzun", "wh"), key=lambda q: uy(x, D[q])); p -= .3
                if uy(x, D[e]) < sinir(e): C[e].append((p, x, parca))
                elif (p > 3.3 or p > 2.9 and "yalin" in o) and uy(x, D[e]) < 2.6: Y.setdefault(e, []).append((p, x, parca))
    if not U and Z: U = Z[:]
    if not U:
        for e, l in Y.items():
            if not C[e]: C[e] = l; GN.add(e)
    # ayni kutudan cikan sayilar bir arada kalsin: en iyi uclu secilir, digerleri karismaz
    if U:
        U.sort(key=lambda q: -q[0]); en = max(U[:40], key=lambda q: q[0] + .25 * min(3, sum(r[1] == q[1] for r in U) - 1))
        for e, x in en[1].items(): C[e] = [q for q in C[e] if abs(q[1] - x) < .5 or q[2].replace("\n", " ") not in en[2]] + [(en[3], x, en[2])]   # ucluyu olusturan tekler baska kenara yazilmasin
    out = {}
    for e, l in C.items():
        if not l: continue
        say = {}
        for p, x, parca in l:
            q = say.setdefault(round(x), [p, 0, x, parca]); q[1] += 1; ks = (x != round(x)) - (q[2] != round(q[2]))   # kusuratli yazan daha kesindir; yazi hep gosterilen sayinin yazisi olsun
            if ks > 0 or ks == 0 and p > q[0]: q[2:] = [x, parca]
            q[0] = max(q[0], p)
        en = max(say.values(), key=lambda q: (q[0] + min(q[1] - 1, 3) * .25 - uy(q[2], D[e]) * .6)); out[e] = (round(en[2], 1), ("~" if (e, round(en[2]), en[3]) in BZ else "") + en[3].strip())
    return {**out, "genis": GN & set(out)}


# ------------------------------------------------------------------ tur
_SONEK = r"(?:(?:s|y|n)?[iu](?:n[iu]n)?|l[ae]r(?:[iu]n?)?|n[iu]n|e?s)?(?![a-z0-9])"   # aynasi, dolaplari olur; aynali, sehpali (sifat) olmaz
_COG = lambda k: next((k[:-n] + a + "l[ae]ri" for x, n, a in (("tugu", 2, "k"), ("ligi", 2, "k"), ("si", 2, ""), ("dabi", 2, "p"), ("labi", 2, "p"), ("agi", 2, "k"), ("imi", 1, "")) if k.endswith(x)), None) if " " in k else None
_ANAHTAR = [(t, re.compile(r"(?<![a-z0-9])(?:" + k + ("|" + _COG(k) if _COG(k) else "") + ")" + _SONEK), k in t.get("zayif", ())) for t in TURLER for k in t["ara"]]
_BOL = re.compile(r"\s+(?:with|for|ve|ile|icin|and|in)\s+|[,+&|(/;:]|\s-\s|\n"); _AKS = re.compile(r"\s*(?:ortu(?:su|leri)?|kilif(?:i|lari)?|minder(?:i|leri)|sirt(?:i|ligi)|kulp(?:u|lari)|ayagi|ayaklari|carsaf(?:i|lari)?|kumas(?:i|lari| degisim\w*)|yedek\w*|temizl\w*|yikama|bakim\w*|kornis\w*|rayi|askisi|duzenleyici\w*|covers?|slipcovers?|protectors?)\b")


def tur_bul(m, zayif=False):
    """Turkcede asil soz sonda durur: 'Koltuk Sehpasi' sehpadir, 'Makyaj Masasi Puf' puftur -> (tur, bulunan soz)"""
    for s in _BOL.split(duz(m)):
        s = " " + re.sub(r"[^a-z0-9'\"]+", " ", s) + " "; en = None
        for t, r, z in _ANAHTAR:
            if z and not zayif: continue
            for q in r.finditer(s):
                a = (not z, q.end(), q.end() - q.start())
                if en is None or a > en[0]: en = (a, t, q.group(0).strip(), s[q.end():])
        if en: return (TUR["kutu"], "") if _AKS.match(en[3]) else en[1:3]
    return None


def turu(ad, sl, h1, og, bas, kat, kir, acik, yedek=()):
    r = next((x for x in (tur_bul(ad), tur_bul(sl), tur_bul(h1), tur_bul(og), tur_bul(ad, True), tur_bul(sl, True), tur_bul(bas), tur_bul(kat), *(tur_bul(k) for k in kir[::-1]), tur_bul(bas, True), *yedek, tur_bul(re.split(r"!|\n|\.\s+(?=[A-ZÇĞİÖŞÜ])", acik)[0][:160])) if x), None)
    if not r: return None, "", False
    t, soz = r; T = " " + re.sub(r"[^a-z0-9']+", " ", duz(" ".join((ad, sl, h1)))) + " "; var = lambda k: re.search(r"(?<![a-z0-9])(?:%s)" % k, T); kesin = False; otur = t["id"] in ("koltuk3", "koltuk2", "berjer")
    if var(r"armut (?:koltu|puf|minder)|bean ?bag|playstation koltu|tembel koltu|sitzsack"): return TUR["armut"], soz, True   # 2'li armut koltuk ikili kanepe degildir
    if otur and t["id"] != "berjer":
        if var(r"kose|corner|sectional|l shaped|chaise longue"): t = TUR["kose"]
        elif var(r"tekli|tek kisilik|1 kisilik|1 seat"): t, kesin = TUR["berjer"], True
        elif var(r"ikili|iki kisilik|2 ?kisilik|2'? ?l[iu]\b|2 ?seat|two seat|loveseat"): t, kesin = TUR["koltuk2"], True
        elif var(r"uclu|dortlu|[345] ?kisilik|[345]'? ?l[iu]\b|[345] ?seat|(?:three|four) seat"): t, kesin = TUR["koltuk3"], True
    if t["id"] == "sandalye" and re.search(r"armchair|tub chair|accent chair|lounge chair|\bberjer", duz(" ".join([ad, bas, kat, *kir]))) and not re.search("dining", duz(ad)): t = TUR["berjer"]
    if var(r"yuvarlak|round"): t = TUR.get({"masa": "yuvarlakmasa", "mutfakmasa": "yuvarlakmasa", "sehpa": "yuvarlaksehpa", "yansehpa": "yuvarlaksehpa"}.get(t["id"]), t)
    if t["id"] == "yatak" and var(r"tek kisilik|single|genc|cocuk|bebek"): t = TUR["tekyatak"]
    if t["id"] == "dolap" and var(r"surgulu|surgu kap|sliding|raydolap"): t = TUR["surgulu"]
    if t["id"] in ("lavabo", "dolap") and var(r"aynali (?:\w+ )?(?:banyo|ust|dolap)") and not var(r"lavabolu|lavabo|takim|\bset|seti|alt dolap|gardirop|gardrop|kapi|surgu|giysi"): t = TUR["aynadolap"]
    if t["id"] == "buzdolabi" and var(r"gardirop tipi|side by side|french door|gardrop tipi"): t = TUR["gardiropbuz"]
    return t, soz, kesin


# ------------------------------------------------------------------ renk, ad, fiyat, fotograf
RENK = [("kirik beyaz|krem|ekru|cream|off white|off-white|fildisi|ivory", "#ece4d4", "Krem"), ("antrasit|anthracite|fume|koyu gri|dark grey|dark gray|grafit", "#4a4d51", "Antrasit"), ("acik gri|light grey|light gray", "#c3c4c4", "Açık gri"), ("inox|paslanmaz(?: celik)?|stainless(?: steel)?|celik|silver", "#b9bcbe", "Inox"), ("krom|chrome", "#c6c9cc", "Krom"), ("bej|beige|kum|tas rengi|sand", "#cdbba3", "Bej"), ("latte|sutlu kahve", "#b99f82", "Latte"), ("camel|deve tuyu|tarcin|caramel|karamel", "#b98a56", "Camel"), ("vizon|kasmir|cappuccino|kapucino|taupe|mink", "#b3a08d", "Vizon"), ("gri|grey|gray|grau|gumus", "#8f9294", "Gri"), ("siyah|black|schwarz", "#232323", "Siyah"), ("beyaz|white|weiss", "#f1f0ec", "Beyaz"), ("lacivert|navy|gece mavi", "#26324a", "Lacivert"), ("petrol", "#1f4f5b", "Petrol"), ("turkuaz|turquoise|teal", "#3aa6a6", "Turkuaz"), ("koyu mavi|dark blue", "#2c4468", "Koyu mavi"), ("mavi|blue|blau", "#4f7196", "Mavi"), ("haki|olive|zeytin", "#6b6a45", "Haki"), ("adacayi|sage|mint", "#9fae96", "Adaçayı"), ("yesil|green|grun|zumrut", "#2f5d49", "Yeşil"), ("hardal|mustard", "#c79a34", "Hardal"), ("sari|yellow", "#e2bb4a", "Sarı"), ("turuncu|orange", "#cf7034", "Turuncu"), ("kiremit|terracotta|terakota|terrakotta|bakir|copper", "#b2593f", "Kiremit"), ("bordo|burgundy|visne", "#6b2331", "Bordo"), ("kirmizi|red", "#a92f2f", "Kırmızı"), ("pudra|gul kurusu|dusty pink|somon", "#cfa49c", "Pudra"), ("pembe|pink", "#dd9fae", "Pembe"), ("mor|lila|purple|murdum", "#6e5480", "Mor"), ("altin|gold|pirinc|brass|eskitme", "#b8954f", "Altın"), ("bronz|bronze", "#7d5f41", "Bronz"),
        ("white (?:pigmented|stained) oak|agartilmis mese|beyaz mese kaplama", "#dcc7a5", "Açık meşe"), ("ceviz|walnut|nussbaum", "#6d4a33", "Ceviz"), ("sonoma|mese|oak|eiche|safir mese|atlantik|baroque|light oak", "#c3a27a", "Meşe"), ("kayin|beech", "#d0ac7e", "Kayın"), ("cam agaci|pine|dogal ahsap|natural|naturel|natur|bambu|bamboo|hus|birch|akasya|acacia|teak|tik", "#d3b487", "Doğal ahşap"), ("wenge|venge", "#3b2c25", "Wenge"), ("kahve|kahverengi|brown|taba|cognac|konyak|cikolata", "#7a5237", "Kahverengi")]
_RENK = [(re.compile(r"(?<![a-z])(?:%s)(?:s[iu]|[iu]|ms[iu])?(?![a-z])" % k), c, ad) for k, c, ad in RENK]


def renk_bul(*metin):
    for m in metin:
        T = re.sub(r"[^a-z\- ]+", " ", duz(m)); l = [(q.start(), q.start() - q.end(), c, ad) for r, c, ad in _RENK for q in [r.search(T)] if q]
        if l: *_, c, ad = min(l); return {"c": c, "ad": ad}
    return None


_RE = r"(?:(?:ana|kumaş|gövde|ürün|ön|dış|kapak|döşeme|gövde/kapak)\s+)?(?:renk|rengi|color|colour|farbe)(?:\s+(?:seçeneği|adı|bilgisi))?(?:\s*\([^)\n]{0,30}\))?"


def etiket_renk(T):
    """'Renk : Krem' satirlari; 'Ana renk' once. Alt alta dizili renk secenekleri (hangisi oldugu belli degil) sayilmaz"""
    s, out = T.split("\n"), []
    for i, x in enumerate(s):
        if len(x) > 90: continue
        m = re.match(r"(?i)^[\s*•·\-–]*(%s)\s*(?:[:|]\s*|$)(.{0,60})$" % _RE, x)
        if not m: continue
        v = m.group(2).strip(" :|"); on = 0 if "ana" in duz(m.group(1)) else 1
        if not v:
            v = s[i + 1].strip(" :|") if i + 1 < len(s) else ""
            if len(v) > 40 or i + 2 < len(s) and len(s[i + 2]) < 40 and renk_bul(s[i + 2]) and on: continue
        if renk_bul(v): out.append((on, len(out), v))
    return [v for *_, v in sorted(out)[:3]]


SOZ = {a: b for a, b in (x.split(":") for x in "uclu:üçlü ikili:ikili kose:köşe hali:halı halisi:halısı dolap:dolap dolabi:dolabı kitaplik:kitaplık masasi:masası calisma:çalışma sandalyesi:sandalyesi yesil:yeşil kirmizi:kırmızı acik:açık sari:sarı mese:meşe unitesi:ünitesi gardirop:gardırop surgulu:sürgülü ayakkabilik:ayakkabılık yatagi:yatağı kisilik:kişilik cift:çift buyuk:büyük kucuk:küçük aydinlatma:aydınlatma sarkit:sarkıt lambasi:lambası buzdolabi:buzdolabı camasir:çamaşır bulasik:bulaşık sifonyer:şifonyer aynasi:aynası kapakli:kapaklı cekmeceli:çekmeceli ahsap:ahşap yatakli:yataklı dusakabin:duşakabin kuvet:küvet dogal:doğal gumus:gümüş altin:altın adacayi:adaçayı kapili:kapılı askili:askılı takimi:takımı sehpasi:sehpası rafi:rafı bahce:bahçe ogrenci:öğrenci cocuk:çocuk firin:fırın kumas:kumaş".split())}


def slug_ad(url):
    u = urlsplit(url); l = [unquote(s) for s in u.path.split("/") if s]; l = [re.sub(r"(?i)\.(html?|aspx?|php)$", "", s) for s in l]
    l = [s for s in l if re.search(r"[^\W\d_]{3,}", re.sub(r"(?i)^(?:urun(?:ler)?|products?|item|detay|detail|collections?|shop|magaza|dp|gp|p|pd|pr|tr|en|x|index|default)$", "", s)) and not re.fullmatch(r"(?i)[a-z0-9]{0,14}\d[a-z0-9]*|p-?\d+", s)] if len(l) else l
    if not l or len(l) == 1 and len(l[0]) < 9 and re.search(r"^(?:\w+\.){1,2}(?:gl|eu|biz|ly|to|me|co)$", u.hostname or ""): return ""
    s = max(l, key=lambda s: (len(re.findall(r"[^\W\d_]{2,}", s)), len(s))); s = re.sub(r"(?i)[-_](?:p|pm|sku|urun|pr)[-_]?[a-z]{0,8}\d{4,}.*$|[-_]\d{5,}.*$|[-_]s?\d{8}$|[-_]modeli$", "", s)
    k = [SOZ.get(w.lower(), w) for w in re.split(r"[-_+\s]+", s) if w]; k = [re.sub(r"^(\d{2,3})x(\d{2,3})$", r"\1×\2", w) for w in k]; a = " ".join(k).strip(); return a[:1].upper() + a[1:120]


def yedek_tur(url, magaza):
    """ad bir sey soylemiyorsa: /refrigerators/bottom-mount-freezer/..., sarayhali.com.tr"""
    l = [x for x in unquote(urlsplit(url).path).split("/")[:-1] if len(x) > 3]; m = re.search(r"(hali|perde|avize|ayna|koltuk|yatak|sandalye|dusakabin|rugs)(?:usa|dunyasi|market|online|sepeti|cim|ci|lar)?$", duz(magaza)); return [tur_bul(x, z) for z in (False, True) for x in l[::-1]] + ([tur_bul(m.group(1).rstrip("s"))] if m else [])


def kisalt(a, n=100):
    return a if len(a) <= n else a[:n + 1].rsplit(" ", 1)[0].rstrip(" -|,–")


def temiz_ad(a, magaza=""):
    a = re.sub(r"\s+", " ", H.unescape(a or "")).strip()[:300]; p = re.split(r"\s+[|–—]\s+|\s+-\s+(?=[^-]*$)", a)
    if len(p) > 1 and (magaza and duz(magaza)[:5] in duz(p[-1]).replace(" ", "") or not re.search(r"\d", p[-1]) and re.search(r"fiyat|satin al|online|\.com|en uygun", duz(p[-1]))): a = " - ".join(p[:-1])
    a = re.sub(r"(?i)\s*(fiyatı|fiyatları|satın al|modelleri|yorumları)\b.*$", "", a); a = re.sub(r"\s*\((?=[^)]*\d)[A-Z0-9./\-]{4,}\)\s*$", "", a); a = re.sub(r"^((?:\S+ ){0,2}\S+) \1(?= )", r"\1", a); return a.strip(" -|,")


def yapisik_ad(metin, sl):
    """kopyalanan duz yazidan urun adi: linkteki sozlerle ortusen, birkac kez gecen, ardindan fiyati gelen satir; 'Kanepeler' gibi menu satiri degil"""
    l = [x.strip() for x in metin.split("\n")]; soz = set(re.findall(r"[a-z]{3,}", duz(sl))); say = {}; en = None
    for x in l: say[x] = say.get(x, 0) + 1
    for i, x in enumerate(l[:3000]):
        if not 8 < len(x) < 140 or re.search(r"\?$|[.!]$|sepet|kargo|taksit|indirim|https?:", duz(x)) or not tur_bul(x): continue
        w = duz(x); p = 3 * sum(k in w for k in soz) / max(1, len(soz)) + min(3, say[x]) * .3 + (.8 if any(re.search(r"\d\s*(?:tl|₺|€)|[₺€$]\s*\d", duz(y)) for y in l[i + 1:i + 8]) else 0) + (.4 if re.search(r"\d", x) else 0) + min(6, len(x.split())) * .12 - max(0, len(x.split()) - 12) * .2 - (1.2 if re.search(r"l[ae]r[iı]?$|\bodasi$|\bgrubu$", w) else 0) - i / len(l)
        if en is None or p > en[0]: en = (p, x)
    return en[1] if en else ""


def para(x):
    s = re.sub(r"[^\d.,]", "", str(x if x is not None else "")).strip(".,")
    if not s: return 0
    if "." in s and "," in s: s = s.replace("." if s.rfind(",") > s.rfind(".") else ",", "").replace(",", ".")
    elif re.search(r"[.,]\d{3}$", s): s = re.sub(r"[.,]", "", s)
    else: s = s.replace(",", ".")
    try: return float(s)
    except ValueError: return 0


def fiyati(P, M, betik, mikro=(), boy=""):
    al = []

    def gez(o, d=0):
        for x in (o if isinstance(o, list) else [o]):
            if not isinstance(x, dict) or d > 3: continue
            for k in ("price", "lowPrice"): al.append((x.get(k), x.get("priceCurrency")))
            for k in ("offers", "priceSpecification"): gez(x.get(k), d + 1)
    acl = lambda o: [z for x in (o if isinstance(o, list) else [o]) if isinstance(x, dict) for z in ((acl(x["offers"]) if isinstance(x.get("offers"), (list, dict)) else []) or [x])]; ad0 = set(re.findall(r"\w{3,}", duz(str(P[0].get("name"))))) if P else set(); cf = []
    for p in P[:40]:   # ayni urunun secenekleri: olcusu tutan, yoksa ilki
        if len(ad0 & set(re.findall(r"\w{3,}", duz(str(p.get("name")))))) < len(ad0) * .6: continue
        for x in acl(p.get("offers")): cf.append((-sum(bool(boy) and boy in re.sub(r"\s*[x×X*]\s*", "x", " ".join(str(q.get(k) or "") for k in ("sku", "size", "name"))) for q in (x, x, p)), len(cf), x))
    for *_, x in sorted(cf, key=lambda q: q[:2]): gez(x)
    al += [(x, (M.get("product:price:currency") or M.get("og:price:currency") or ["TRY"])[0]) for k in ("product:price:amount", "product:sale_price:amount", "og:price:amount", "price") for x in M.get(k, [])[:1]]
    al += [(m, "TRY") for k in ("indirimliFiyatiStr", "satisFiyatiStr") for m in re.findall(r'"%s"\s*:\s*"([^"]{2,20})"' % k, betik)[:1]]
    al += [(x, "TRY") for x in mikro[:1]]
    for x, pb in al:
        v = para(x)
        if v > 1: pb = str(pb or "TRY").upper()[:5]; return "%s %s" % ("{:,.0f}".format(v).replace(",", "."), {"TRY": "TL"}.get(pb, pb))
    return None


_ATLA = re.compile(r"(?i)\.(?:svg|gif)(?:$|\?)|\blogo|logo[-_./]|sprite|(?:^|[/_-])icons?[/_.-]|placeholder|/blank|loading[-_.]|badge|banner|[/_-]flags?[/_.-]|payment|app-?store|google-?play|qr[-_]?code|/detay-|hazirlaniyor|no[-_]?image|coming[-_]?soon|resim[-_]?yok"); _BOY = re.compile(r"(?i)[_\-/](?:w\d+(?:[_,-]?h\d+)?|h\d+|\d{2,4}x\d{2,4}|\d{2,4}[-_]\d{2,4}|min|max|small|large|medium|thumb|kucuk|buyuk|zoom|op|s|m|l|xl|\d{2,4}w?)(?=[_\-/.]|$)")


def resimler(P, M, h, url, ad=""):
    l = []

    def ek(x):
        if isinstance(x, list): [ek(i) for i in x[:20]]
        elif isinstance(x, dict): ek(x.get("contentUrl") or x.get("url") or x.get("image"))
        elif isinstance(x, str) and x.strip() and len(l) < 60: l.append(_bagla(url, x))
    for p in P: ek(p.get("image"))
    for k in ("og:image", "og:image:secure_url", "twitter:image", "image", "twitter:image:src"): [ek(x) for x in M.get(k, [])[:10]]
    l = [x for x in l if x.startswith("http") and not _ATLA.search(x)]; soz = [w for w in dict.fromkeys(re.findall(r"[a-z0-9]{3,}", duz(ad))) if w not in ("adet", "renk", "modern")][:8]; ana = [duz(re.sub(r"[?#].*$", "", x)).rsplit("/", 1) for x in l]
    koknum = {n for a in ana for n in re.findall(r"\d{5,}", "/".join(a))}; ek_ = []; yerler = []
    for n, m in enumerate(re.finditer(r"(?i)<img\b([^<>]{0,4000})>", h)):
        a = _oz(m.group(1)); x = next((a[k] for k in ("data-zoom-image", "data-large", "data-original", "data-src", "src") if a.get(k) and not a[k].startswith("data:")), "") or (a.get("srcset") or a.get("data-srcset") or "").split(" ")[0]; x = _bagla(url, x)
        if n > 400: break
        if not x.startswith("http") or _ATLA.search(x): continue
        d = duz(re.sub(r"[?#].*$", "", x)); alt = duz(a.get("alt") or a.get("title") or ""); s = sum(w in alt for w in soz) / max(1, len(soz)) + (1 if koknum & set(re.findall(r"\d{5,}", d)) else 0) + (.5 if any(len(b[1]) > 7 and os.path.commonprefix([b[1], d.rsplit("/", 1)[1]]).__len__() > 6 for b in ana) else 0)
        ek_.append((s, -n, x)); yerler.append((s, -n, x, m.start()))
    if not l and ek_: bh = h.find("</header>"); ust = {x for _, _, x, y in yerler if y < bh}; ek_ = [q for q in ek_ if q[2] not in ust] or ek_
    if l: l += [x for s, _, x in sorted(ek_, reverse=True) if s >= .75]
    elif ek_: iyi = max(ek_)[0]; l = [x for s, _, x in sorted(ek_, reverse=True) if s >= max(.2, iyi - .25)] or [x for _, _, x in sorted(ek_, key=lambda q: -q[1])[:12]]
    out, gor = [], set()
    for x in l:
        k = _BOY.sub("", re.sub(r"[?#].*$", "", x)); k = "/".join(k.rsplit("/", 2)[-2:]) if len(k.rsplit("/", 1)[1]) < 14 else k.rsplit("/", 1)[1]
        if k in gor: continue
        gor.add(k); out.append(x)
    return out[:10]


# ------------------------------------------------------------------ hepsi bir arada
def coz(url, sayfa=None, metin="", kaynak="sayfa"):
    """sayfa: html metni ya da None (yalniz linkten doldur). metin: kullanicinin kopyaladigi duz yazi"""
    h = (sayfa or "")[:6_000_000]; metin = re.sub(r"[ \t]{2,}", " ", (metin or "")[:400_000]); ho = urlsplit(url).hostname or ""; magaza = re.sub(r"^(www|m|shop|tr)\.", "", ho).split(".")[0]; h, bet = ayir(h) if h else ("", []); J = _json(bet); P = [x for x in J if _tip(x, "Product", "ProductGroup", "IndividualProduct", "ProductModel")]; M = _meta(h); c, betik = betik_ciftleri(bet)
    P.sort(key=lambda x: -(bool(x.get("offers")) + bool(x.get("image")) + bool(x.get("description")))); p = P[0] if P else {}; yazi = lambda x: x if isinstance(x, str) else ""
    h1 = next((x for x in (metne(x).replace("\n", " ") for x in re.findall(r"(?is)<h1\b[^<>]{0,800}>(.{0,3000}?)</h1>", h)) if x), ""); bas = metne(next(iter(re.findall(r"(?is)<title[^<>]{0,300}>(.{0,1000}?)</title>", h)), "")); og = (M.get("og:title") or [""])[0]; sn = (M.get("og:site_name") or [""])[0]; bos = og and duz(og).strip() == duz(sn).strip(); og = "" if bos else og; [M.pop(k, 0) for k in ("og:image", "og:image:secure_url", "twitter:image", "og:title") if bos]; sl = slug_ad(url); T = metne(h) if h else ""; T = (T + "\n" + metin).strip()
    ad = temiz_ad(yazi(p.get("name")), magaza) or temiz_ad(h1, magaza) or temiz_ad(og, magaza) or temiz_ad(bas, magaza)
    if not ad and metin: ad = temiz_ad(yapisik_ad(metin, sl))
    acik = metne(" \n".join(str(x) for x in [p.get("description"), *(M.get("og:description") or []), *(M.get("description") or [])] if x))
    kir = [str((i.get("item") or {}).get("name") if isinstance(i.get("item"), dict) and i["item"].get("name") else i.get("name") or "") for x in J if _tip(x, "BreadcrumbList") and isinstance(x.get("itemListElement"), list) for i in x["itemListElement"] if isinstance(i, dict)][-4:]
    t, soz, kesin = turu(ad, sl, h1, og, bas, yazi(p.get("category")), kir, acik, yedek_tur(url, magaza)); bilinmiyor = t is None; t = t or TUR["kutu"]; izin = t.get("izin")
    # olculer: urunun kendi bilgisi once, sayfanin geri kalani sonra (benzer urunler karistirmasin)
    A = []; ld = {}
    for k, e in (("width", "w"), ("depth", "d"), ("height", "h")):
        q = p.get(k); q = q[0] if isinstance(q, list) and q else q; s = "%s %s" % (q.get("value"), q.get("unitText") or {"CMT": "cm", "MMT": "mm", "MTR": "m", "INH": "inch"}.get(q.get("unitCode"), q.get("unitCode") or "")) if isinstance(q, dict) else str(q or ""); m = re.search(SAYI + r"\s*" + BR, duz(kesir(s)))
        if m and .2 < cm(m.group(1), m.group(2)) < 700: ld[e] = (cm(m.group(1), m.group(2)), "%s: %s" % (k, s.strip()))
    if "h" in ld and "d" not in ld and t["id"].startswith("lavabo") and uy(ld["h"][0], t["olcu"][1]) < uy(ld["h"][0], t["olcu"][2]): ld["d"] = ld.pop("h")   # 'En / Boy' iki sayi: ikincisi derinlik
    A += [(7, {e: v}, s) for e, (v, s) in ld.items()]; oz = "\n".join("%s : %s %s" % (q.get("name"), q.get("value"), {"CMT": "cm", "MMT": "mm"}.get(q.get("unitCode"), q.get("unitText") or "")) for x in P[:2] for q in (x.get("additionalProperty") if isinstance(x.get("additionalProperty"), list) else []) if isinstance(q, dict))
    ds = []
    for m in re.finditer(r'"(?:description|descriptionHtml|content|body|body_html|detail|longDescription)"\s*:\s*"((?:[^"\\]|\\.){120,40000})"', "\n".join(x for _, x in bet if len(x) < 6_000_000)):
        x = m.group(1)
        if not re.search(r"(?i)geni|y.{1,6}ks|y.ks|derin|width|depth|\d\s*(?:cm|mm)", x): continue
        try: x = json.loads('"' + x + '"')
        except ValueError: continue
        x = metne(H.unescape(x) if "&lt;" in x else x); k = duz(x); w = set(re.findall(r"[a-z]{4,}", duz(ad)))
        if len(re.findall(r"(?:genislik|genisligi|derinlik|derinligi|yukseklik|yuksekligi|uzunluk|width|depth|height|olcu\w*)\W{0,6}\d", k)) >= 2: ds.append((sum(i in k for i in w) / max(1, len(w)), x))
    ds = [max(ds, key=lambda q: q[0])[1]] if ds and max(ds, key=lambda q: q[0])[0] >= .8 else []
    A += [x for q in ds for x in olculer(q, 4, izin=izin)]
    tum = duz(T + "\n" + c); birim = "in" if not re.search(r"\d\s*(?:cm|mm)\b", tum) and len(re.findall(r"\d\s*(?:in|inch|inches|\")(?![a-z\d])", tum)) >= 2 else ""
    A += olculer(oz, 6, izin=izin) + [x for q in dict.fromkeys((ad, h1, og, bas)) if q for x in olculer(q, 5, True, izin)] + olculer(acik, 4.5, izin=izin, birim=birim) + olculer(c, 3, izin=izin, birim=birim) + olculer(T, 4, izin=izin, birim=birim) + [(q - 2, o, x) for q, o, x in olculer(sl, 5, True, izin)]
    o = olcu_sec(A, t); genis = o.pop("genis"); inc = (re.search(r"(?<!\d)(\d{2,3})\s*(?:inch|inc\b|\"|'')", duz(ad + " " + sl)) or re.search(r"(?<!\d)(\d{2,3})\s*ekran", duz(ad + " " + sl)) or re.search(r"(?<![\dx.,-])(32|4[0238]|5[058]|65|7[057]|8[356]|98|100)(?![\dx.,]|\s*(?:cm|mm|hz|w\b|watt|db))", duz(ad + " " + sl))) if t.get("ekran") else None
    if inc:
        n = int(inc.group(1)); n = n / 2.54 if inc.group(0).endswith("ekran") else n; g = {"w": n * 2.23, "h": n * 1.29}
        for e, v in g.items():   # sayfadaki olcu ekran boyuna uyuyorsa o, uymuyorsa ekran boyundan
            if e not in o or abs(o[e][0] / v - 1) > .1: o[e] = (round(v), inc.group(0) + ("" if "ekran" in inc.group(0) else " ekran"))
        if "d" in o and o["d"][0] > 14: del o["d"]   # ayakli derinlik: duvarda duran televizyon ince
    if t["id"] == "aynadolap" and "d" in o and o["d"][0] > 28: t = TUR["lavabo"]
    if t.get("yatak") and "w" in o:   # '160x200' yatagin kendisi: baslik ve kenarla dis olcu biraz buyur
        w, d = o["w"][0], o.get("d", (0,))[0]
        if d and w > d + 8 and 185 <= w <= 235 and d < 200: w, d = d, w; o["w"], o["d"] = o["d"], o["w"]
        if w in (80, 90, 100, 120, 140, 150, 160, 180, 200) and d in (0, 190, 200) and not re.search("genislik|genisligi|width", duz(o["w"][1])): o["w"] = (w + 12, "yatak ölçüsü %d" % w); o["d"] = ((d or 200) + 14, "yatak ölçüsü")
        if "h" in o and o["h"][0] < 65 and re.search(r"baslik(?!siz)|headboard", duz(ad + " " + sl)):
            q = [float(x.replace(",", ".")) for x in re.findall(r"(?:baslik|headboard)[^\d\n]{0,8}(?:yukseklig?\w*|height)[^\d\n]{0,12}\n?\s*(\d{2,3}(?:[.,]\d)?)(?!\d)", duz(T))]; q += [float(x) for x in re.findall(r"\b(?:basli(?:k|gi)|headboard)\b[^\n]{0,40}\n?[^\n]{0,30}?\b[yh]\s*[:=]?\s*(\d{2,3})(?!\d)", duz(T))]; q = [x for x in q if 65 <= x <= 180]
            if q: o["h"] = (q[0], "baslik yuksekligi %g" % q[0])
            else: del o["h"]
        t = TUR["tekyatak"] if o["w"][0] < 125 else TUR["yatak"]
    if t["id"] in ("koltuk3", "koltuk2") and "w" in o and not kesin: w = o["w"][0]; t = TUR["berjer" if w <= 125 else "koltuk2" if w <= 190 else "koltuk3"]   # sadece 'koltuk' yaziyorsa kac kisilik oldugunu genisligi soyler
    if t["id"] == "sandalye" and "w" in o and "d" in o and o["w"][0] >= 65 and o["d"][0] >= 65: t = TUR["berjer"]
    # tahmin: bilinen bir kenar varsa digerleri de orantili kaysin ama abartmasin
    D = dict(zip("wdh", t["olcu"])); oran = o["w"][0] / D["w"] if "w" in o else 1; son = {}
    if "w" not in o and "h" in o and t["id"] in ("bitki", "vazo", "masalamba"): kc = (o["h"][0] / D["h"]) ** .8; D = {"w": D["w"] * kc, "d": D["d"] * kc, "h": D["h"]}   # 25 cm'lik cicek 60 cm genis olmaz
    if t["id"] == "ayna" and ("w" in o) != ("h" in o):   # tek sayi yazan ayna yuvarlak ya da kare
        q = o.get("w") or o["h"]
        if not re.search("genis|yuksek|width|height|\\b(?:en|boy)\\b", duz(q[1])): o["w"] = o["h"] = q
    if t.get("esit") and ("w" in o) != ("d" in o) and not genis & {"w", "d"}: q = o.get("w") or o["d"]; q2 = q if re.search(r"yuvarlak|round|\bcap", duz(ad + " " + q[1])) else (q[0], "~" + q[1]); o.setdefault("w", q2); o.setdefault("d", q2)   # yuvarlak esya: eni neyse derinligi o
    for e, ek in zip("wdh", ("en", "der", "yuk")):
        if e in o: son[ek] = {"v": o[e][0], "k": "tahmin" if o[e][1][:1] == "~" else "link" if kaynak == "link" else "sayfa", "p": o[e][1][:80]}
        else: q = D[e] * (oran ** .35 if e != "w" else 1); son[ek] = {"v": round(q) if q > 8 else round(q, 1), "k": "tahmin"}
    secili = [y for m in itertools.islice(re.finditer(r"(?i)<(?:a|img|li|span|label|button|div)\b[^<>]{0,600}?class=[\"'][^\"'<>]{0,120}\b(?:active|selected|checked)\b[^<>]{0,600}>", h), 200) for y in re.findall(r"""(?:alt|title|data-color|aria-label)=["']([^"'<>]{3,24})["']""", h[m.start():m.end() + 260])[:1]]
    renk = renk_bul(yazi(p.get("color")), ad, sl, *etiket_renk(oz + "\n" + c), *etiket_renk(T), h1 + " " + og, *secili); glb = next((H.unescape(x) for x in re.findall(r"""https://[^"'\s<>\\]{4,400}?\.glb(?:\?[^"'\s<>\\]{0,300})?""", h + "\n" + betik)), None); dm = duz(ad + " " + sl + " " + acik[:600])
    return {"ok": 1, "url": url, "kaynak": kaynak, "magaza": ho.replace("www.", ""), "ad": kisalt(ad or sl or t["ad"]), "tur": t["id"], "turBelirsiz": bilinmiyor, "olcu": son, "renk": renk, "fiyat": fiyati(P, M, betik, re.findall(r'(?i)itemprop="price"[^<>]{0,80}?content="([\d.,]{2,15})"', h), "x".join("%g" % son[k]["v"] for k in ("en", "der", "yuk") if son[k]["k"] == "sayfa")), "resimler": resimler(P[:1], M, h, url, ad), "glb": glb, "yerden": t.get("yerden", 0),
            "yuvarlak": bool(re.search(r"\b(?:yuvarlak|round|daire)\b", duz(ad + " " + sl))), "yon": "sol" if re.search(r"\bsol (?:kose|kol|l )|\bleft\b", duz(ad + " " + sl)) else "sag", "doku": next((a for a, k in (("kadife", "kadife|velvet"), ("deri", r"\bderi\b|suni deri|leather"), ("bukle", "bukle|boucle|teddy|pelus"), ("fitilli", "fitilli|corduroy")) if re.search(k, dm)), "")}


def ayri(*a, sn=15):
    """coz'u ayri surecte, sureyle sinirli calistir: bozuk ya da kotu niyetli bir sayfa sunucuyu kilitlemesin"""
    try: r = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "--coz"], input=json.dumps(a), capture_output=True, text=True, timeout=sn)
    except subprocess.TimeoutExpired: raise Hata("Bu sayfa okunamayacak kadar karışık.")
    if r.returncode: print("link:", r.stderr.strip().split("\n")[-1][:300], file=sys.stderr); raise Hata("Bu sayfadan bilgi çıkaramadım.")
    return json.loads(r.stdout)


def linkten(url, sayfa=None, metin=""):
    url = (re.search(r"https?://[^\s<>\"]+", url or "") or [None])[0] or ("https://" + url.strip() if re.match(r"^[\w-]+(\.[\w-]+)+/\S+$", (url or "").strip()) else "")
    if not url and not (sayfa or metin): raise Hata("Bu bir link değil. Ürün sayfasının adresini yapıştır.")
    if sayfa or metin: return ayri(url or "https://yapistirilan/", sayfa, metin, "kopya")
    try: son, ct, b = indir(url)
    except Hata as e:
        u2 = e.url if e.url and len(slug_ad(e.url).split()) > len(slug_ad(url).split()) and tur_bul(slug_ad(e.url)) else url   # kisa link: sozler varilan adreste
        if str(e) in ("okutmuyor", "yogun", "Sayfa açılmadı.", "Sayfa çok yavaş, açılmadı."): return dict(ayri(u2, None, "", "link"), okutmuyor={"okutmuyor": 1, "yogun": 3}.get(str(e), 2))   # acilmayan sayfa da linkteki sozlerden doldurulur
        if str(e) == "Sayfa bulunamadı." and tur_bul(slug_ad(url)): return dict(ayri(url, None, "", "link"), okutmuyor=4)
        raise
    m = re.search(r"charset=[\"']?([\w-]+)", ct + " " + b[:3000].decode("latin1")); kod = (m.group(1) if m else "utf-8")
    try: s = b.decode(kod, "replace")
    except LookupError: s = b.decode("utf-8", "replace")
    if "html" not in ct and "<html" not in s[:2000].lower(): raise Hata("Bu link bir ürün sayfası değil.")
    # urun kalkmis, magaza baska sayfaya yollamis: o sayfanin adi, resmi, olcusu bu urunun degildir
    kk = set(re.findall(r"[a-z]{4,}", duz(slug_ad(url)))); bs = duz(unquote(urlsplit(son).path) + " " + " ".join(re.findall(r"(?is)<(?:title|h1)\b[^<>]*>(.{0,400}?)</", s))); fark = urlsplit(son).path.rstrip("/") != urlsplit(url).path.rstrip("/")
    if fark and len(kk) > 1 and sum(w in bs for w in kk) < len(kk) * .5 or re.search(r"\b404\b[^\n]{0,30}(?:bulunamadi|not found|aradiginiz)", duz(metne(s[:400_000]))): return dict(ayri(url, None, "", "link"), okutmuyor=4)
    try: r = ayri(son if len(urlsplit(son).path) > 3 else url, s, "", "sayfa")
    except Hata: r = ayri(url, None, "", "link"); r["okutmuyor"] = 1; return r
    if not r["resimler"] and all(x["k"] == "tahmin" for x in r["olcu"].values()) and len(s) < 60_000 and len(metne(s)) < 1500: return dict(ayri(url, None, "", "link"), okutmuyor=1)   # robot denetimi ya da bos sayfa
    return r


if __name__ == "__main__":
    if sys.argv[1] == "--coz": print(json.dumps(coz(*json.load(sys.stdin))))
    else: r = coz(sys.argv[1], open(sys.argv[2], encoding="utf-8", errors="replace").read()) if len(sys.argv) > 2 else linkten(sys.argv[1]); print(json.dumps(r, ensure_ascii=False, indent=1))
