# Linkten eşya, sunucu uçları, internetteki sürüm

Ortak listenin adresi artık `index.html` içinde değil, repoda olmayan `gezinti/yerel.js` dosyasındadır. Aşağıda `gezinti/index.html` içindeki `data-ortak` diye anlatılan ayar oraya yazılır.


Kaynak: `scripts/link.py`, `turler.py`, `sunucu.py`, `yayinla.py`, `yayin/` (`.vercel` içi okunmadı), `Evi Gez.command`, `gezinti/ortak.js`, `gezinti/uygulama.js` ilgili satırlar, `OKU.md`. Canlı siteye bağlanılmadı.
İşaretler: **** denedim (çevrimdışı, uydurma sayfayla). **[?]** okuduğumdan doğrulanamadı. İşaretsiz = kodda okudum.
Kısaltma: `uyg` = `gezinti/uygulama.js`.

## 0. Önce bilinmesi gerekenler
1. `gezinti/index.html:2` içindeki `data-ortak="<canlı adres>/"` yüzünden yerel kopya "Seçenekler"i CANLI sitenin ortak listesine yazar, oradan okur, oradan siler. Silmek herkesten siler. Kopyayı başkası kendi bilgisayarında açsa da aynı.
2. `yayin/py/scripts/uc.py` elle yazılmış kaynak dosyadır; `yayinla.py` onu ÜRETMEZ (yalnız `link.py` ve `turler.json` kopyalar, yayinla.py:51). OKU.md "yayin/py elle değiştirilmez" diyor: `uc.py` bunun istisnası. `yayin/py` "üretiliyor" diye git dışı bırakılır ya da silinirse `/api/link` ve `/api/al` çalışmaz.
3. Yerelde ortak liste yalnız sayfa tam `http://localhost:8130` adresindeyse çalışır (`ortak.js:3` YEREL sabiti). `127.0.0.1:8130` ya da 8131 olursa 403.
4. Sitede şifre yok. Adresi bilen herkes ortak listeyi okur, ekler, siler. Repo herkese açıksa adres `OKU.md`, `gezinti/index.html`, `yayin/ad.txt` içinde görünür.

## 1. Link nasıl eşya olur
Akış:
1. Link kutuya ya da sayfanın herhangi bir yerine yapıştırılır (uyg:344-345) -> `linkGetir` (uyg:349).
2. `POST api/link {url}`; tarayıcı 90 sn bekler (uyg:352).
3. `link.linkten` (link.py:591): metinden URL'yi ayıklar; `indir` (:61) sayfayı alır (toplam 20 sn, 12 MB, en çok 8 durak); karakter kümesini çözer; `ayri` (:583) ayrı süreçte `coz`u (:520) çalıştırır (15 sn).
4. Sayfa dönen fotoğrafların ilk 7'sini `GET api/al?u=` ile çeker, `urunfoto.js incele()` TARAYICIDA inceler (düz zemin mi, tam önden mi, oran, renk, şekil). İlk 4 sn'den sonra gelmeyen fotoğraf beklenmez, form açılır, geç gelen eklenir (uyg:355).
5. Sayfada açık `.glb` varsa `/api/al` ile indirilir; bir kenarı 7 m'den büyükse atılır (uyg:356).
5b. "Gerçek 3D (Tripo)" görünümü: seçili fotoğraf 1536 px JPEG olarak `POST api/model3d {resim}` -> `{id}`; sayfa 4 sn'de bir `GET api/model3d?id=` sorar -> `{durum}` | `{glb}` | `{hata}`. GLB önce doğrudan fal.media'dan (CORS açık), olmazsa `/api/al` ile iner (canlıda 4,3 MB sınırı var, model ~5 MB). Sunucu: fal kuyruğu `tripo3d/h3.1/image-to-3d`, `face_limit` 40000, doku standart (2048), PBR. Anahtar yalnız sunucuda (`FAL_KEY` / `~/.fal_key`), istek yalnız aynı siteden (canlıda localhost:8130/8123 de), günde 20 model.
6. `secimYap` görünümü seçer: `glb` (mağazanın modeli) > `foto` (önden fotoğraf varsa kutuya kaplanır; tabloda da) > `sablon` (benzer hazır model) > `foto` (düz kutu) (uyg:363-367).
7. Form (`linkForm`, uyg:383) düzeltilir, "Odaya koy" -> `linkKaydet` (uyg:417): kayıt IndexedDB `ev3d-esya` / `e`, id `ben_<zaman>`. Yani kendi eşyalar repoda ya da sunucuda DEĞİL, o tarayıcının o adresinde durur; yalnız ortak seçeneğe girince yayılır.
8. Oda uygunluğu uyarısı: `sigarMi` (uyg:378) tavan, oda eni/boyu, en uzun boş duvar.

### Bilgi nereden gelir (`coz`)
| Bilgi | Sıra |
|---|---|
| Ad (:525) | ld+json Product `name` > `<h1>` > `og:title` > `<title>`; yapıştırılan düz yazıda `yapisik_ad` (:445). Hiçbiri yoksa linkteki sözler (`slug_ad` :422), o da yoksa tür adı |
| Tür (:370) | ad > link sözleri > h1 > og > title > kategori > kırıntı yolu > açıklamanın ilk cümlesi. Türkçede asıl söz SONDA: "Koltuk Sehpası" sehpadır (`tur_bul` :357). Kılıf, örtü, kulp gibi aksesuar ise `kutu` (`_AKS` :354). Bulunamazsa `kutu` + `turBelirsiz:true` |
| Ölçü | puanlı adaylar: ld+json width/depth/height 7; additionalProperty 6; ad/h1/og/title 5; açıklama 4,5; gömülü uzun açıklama 4; sayfa yazısı 4; script içi ad-değer çiftleri 3; linkteki sözler 5-2=3 (:536-548). `olculer` (:190) aday çıkarır, `olcu_sec` (:282) seçer |
| Renk (:578) | ld+json `color` > ad > link > "Renk:" satırları > h1/og > seçili renk düğmesi. Alt alta dizili renk seçenekleri sayılmaz (:404). Sayfada fotoğraftaki renk yalnız YAKINSA sayfadakini inceltir (`renkUyar` uyg:369) |
| Fotoğraf (:491) | ld+json `image` > og/twitter > `<img>` (alt yazısı ve dosya adı benzeyenler). Logo, ikon, rozet, svg, gif atılır. En çok 10 döner |
| Fiyat (:466) | ld+json offers (ölçüsü tutan seçenek önce) > meta > script > microdata. Yoksa `null` |

Yanlış ölçüden korunma: `KOTU` (:160) paket, oturma, kol, sırt, ayak, iç hacim, çekmece, açık hali gibi satırları eler; türdeki `izin` istisna açar. Türün tipik ölçüsünden çok uzak sayı (log ölçeğinde `esnek`/`sinir`) elenir. mm, inch, metre çevrilir (`cm` :165).

### Tahmin (link.py:567-576)
- Eksik kenar = tipik ölçü × (bilinen en / tipik en)^0,35. `esit` türde derinlik = en.
- TV: ekran boyundan (en = inç×2,23, yükseklik = inç×1,29). Yatak: 160x200 yatağın kendisi, dış ölçü +12 / +14 cm.
- Tarayıcı: tam önden fotoğraf varsa bilinmeyen kenar orandan (`fotodanOlcu` uyg:340).
- Her ölçü `{v: cm, k: nereden, p: kaynak yazı}`. `k`: `sayfa`, `link`, `tahmin` (sunucu); `foto`, `model`, `sen` (tarayıcı). Tahminler turuncu; "almadan önce gerçeğine bak". Bu dürüstlük korunmalı: tahmini `sayfa` diye işaretleme.

### Türler (`scripts/turler.py`)
58 tür. `python3 scripts/turler.py` -> `gezinti/data/turler.json` (elle değiştirme). Şu an ikisi aynı ****. Alanlar: `olcu` [en, der, yük] cm; `ara` sözler (düz harf); `zayif` yalnız başka söz yoksa; `kalip` hazır model ya da `b:` = `gezinti/kalip.js`de kodla çizilen; `flat` duvara dayanır; `iki` iki sayı yazınca hangi kenarlar; `uzun`; `esnek`/`sinir` izin verilen sapma; `yerden` cm; `ustune` masaya/tezgaha oturur; `gomme`; `tavan`; `esit`; `renksiz`; `ekran`; `yatak`; `izin`. Sonra `yayinla.py` çalışmazsa internetteki kopya eski kalır.

### Okutmayan siteler
OKU.md: Trendyol ve Amazon gibi siteler sayfayı programlara okutmuyor. `okutmuyor` alanı:
| Değer | Ne oldu | Kod |
|---|---|---|
| 1 | 202/401/403/405/503 ya da boş/robot denetimi sayfası | :80, :609-610 |
| 2 | açılmadı ya da çok yavaş | :598 |
| 3 | 429, çok yoğun | :80 |
| 4 | ürün kaldırılmış (404/410 ya da başka sayfaya yönlenmiş) | :599, :607 |

O zaman ad, tür, varsa ölçü LİNKTEKİ sözlerden, gerisi tahmin; fotoğraf yok. **** `.../krem-uclu-koltuk-220x90-p-123456` -> "Krem üçlü koltuk 220×90", 220 ve 90 `link`, yükseklik 85 `tahmin`.
Tam bilgi yolu: kullanıcı sayfayı kendi tarayıcısında açar, tümünü seç + kopyala, çıkan kutuya yapıştırır (uyg:372). `metin` (en çok 400 bin harf) ve `html` (en çok 12 milyon) gider, `kaynak:"kopya"`. **** çalışıyor.
Engel aşılmaz: kodda vekil sunucu, sahte oturum, robot testi çözme, gizli tarayıcı YOK ve eklenmemeli. Mağaza programa kapatmışsa karar onundur; kullanıcının kendi gördüğü sayfayı yapıştırması yeterli yol. (Bu gerekçe görev tanımından; kod yorumlarında yazmıyor, kodda yalnız davranış görülüyor.) Dürüst not: istekler sıradan masaüstü Chrome kimliğiyle gider (`UA` link.py:8), kendini program diye tanıtmaz.

## 2. Güvenlik kuralları ve neden kalmalılar
| Kural | Yer | Kalkarsa |
|---|---|---|
| Yalnız http(s), alan adı olan, kullanıcı:parola içermeyen, 80/443 adresleri | link.py:19-29 | yerel dosya, başka hizmet |
| Adın çözüldüğü TÜM IP'ler genel internet olmalı | :25-26 | yapıştırılan link evdeki modeme, kameraya ya da barındırıcının iç adresine istek attırır |
| Denetlenen IP'ye bağlanılır (`--connect-to`, `_cek`te doğrudan ip) | :74, :36 | ad, denetimle bağlantı arasında başka yere çevrilebilir |
| Yönlendirme elle izlenir, her durak yeniden denetlenir, en çok 8 | :66-78 | genel adres içeri yönlendirebilir |
| Boyut: curl `--max-filesize` + `ulimit -f`; Python yolunda açılırken sınır | :72-74, :49-56 | küçük sıkıştırılmış dosya açılınca belleği doldurur |
| Sayfa ayrı süreçte, 15 sn, `python -I` | :583-588 | karmaşık sayfa düzenli ifadeleri kilitler, sunucu donar |
| Çerez yalnız o isteğin geçici klasöründe | :64-65 | oturum sızar |
| Yalnız bu sayfadan çağrı (`bizden`) | sunucu.py:44-46, uc.py:26-28 | açık başka bir site bu uçları kullanır |
| Yerelde dosya da yalnız Host localhost/127.0.0.1:port ise | sunucu.py:48-50 | başka ad buraya çevrilip dosyalar okunur |
| Yalnız 127.0.0.1 dinlenir | sunucu.py:76 | ağdaki herkes erişir. Sonuç: telefondan yerel sürüm açılmaz, canlı site kullanılır |
| `/api/al` yalnız jpeg, png, gif, webp, avif, glb imzasını geçirir (svg ve html YOK) + nosniff | sunucu.py:15-21, uc.py:10-16 | yabancı sayfa bizim adresimizden çalışır |
| Aynı anda 5 fotoğraf, 3 sayfa; sıra 30 sn (yalnız yerel) | sunucu.py:14, 24-29 | bilgisayar tıkanır |
| Ortak kayıtta id ve küçük resim biçimi iki tarafta denetlenir | ortak.js(api):3,27; gezinti/ortak.js:7 | başkasının kaydı sayfaya kod/adres sokar |

**** `_adres` reddetti: localhost:8130, 127.0.0.1, 192.168.1.1, ftp, kullanıcı:parola, 8443; 10.x, 169.254.x, ::1 ve genel+özel karışık çözülen adlar.
Sınırı: `bizden` tarayıcı başlıklarına bakar, kimlik doğrulama değildir; tarayıcı olmayan bir program başlığı taklit edebilir. Canlıda hız sınırı kodu yok.
Fark: yerelde `Sec-Fetch-Site` yoksa kabul edilir, canlıda şarttır. Canlıya düz `curl` atınca 403 normaldir, arıza değildir.

## 3. Uçlar
### POST /api/link
İstek: `Content-Type: application/json`, `{"url": "...", "html": "...", "metin": "..."}` (son ikisi isteğe bağlı).
Sınır: yerel 25 MB, canlı 4,3 MB (`SINIR` uc.py:9; Vercel sınırı 4,5 MB). Canlıda işlev en çok 60 sn (vercel.json).
Başarı 200:
```
{"ok":1,"url","kaynak":"sayfa|link|kopya","magaza","ad","tur","turBelirsiz":bool,
 "olcu":{"en":{"v":228.0,"k":"sayfa","p":"Genişlik : 228 cm"},"der":{...},"yuk":{"v":86,"k":"tahmin"}},
 "renk":{"c":"#ece4d4","ad":"Krem"}|null,"fiyat":"24.999 TL"|null,"resimler":[...],"glb":null|"https://...",
 "yerden":cm,"yuvarlak":bool,"yon":"sol|sag","doku":"kadife|deri|bukle|fitilli|","okutmuyor":1-4 (yalnız gerekirse)}
```
Okunamadı da 200: `{"ok":0,"hata":"..."}`. 403 `{"hata":"olmaz"}` (yanlış köken/tür), 413 çok büyük.

### GET /api/al?u=<adres>
200 ham bayt + imzadan bulunan tür. 415 fotoğraf değil, 502 `{"hata"}`, 403. Yerel: 60 MB, 25 sn. Canlı: indirme 12 MB, yanıt 4,3 MB'ı geçerse 413. Yani büyük bir .glb yerelde gelir, canlıda gelmeyebilir (o zaman benzer model kullanılır). Sayfa 502'de bir kez daha dener (uyg:346).

### /api/ortak (yalnız canlıda; `yayin/api/ortak.js`)
| İstek | Yanıt |
|---|---|
| `GET` | `[{id, ad, r, t}]`, eklenme sırasıyla; sayfa ters çevirir |
| `GET ?id=<uuid>` | gzip gövde, `application/octet-stream`, 1 yıl önbellek (gövde hiç değişmez); 404 |
| `POST` | gövde = `{"ad","r"}` JSON + `\n` + gzip(`{"d": düzen, "urunler": [kendi eşyalar]}`) -> yeni liste |
| `DELETE ?id=` | listeden düşer -> yeni liste |
| `OPTIONS` | 204 (yerel sayfanın ön isteği) |

Sınırlar: toplam 4.400.000 bayt, 300 kayıt (409), ad 60 harf, `r` = `data:image/jpeg;base64,` ve 120.000 harften kısa, gövde gzip imzalı. Hata 400/403/413/502, hep `{"hata"}`.
Sayfa 4.100.000'i geçince sırayla bırakır: düzenleme fotoğrafı (`tam`), sonra mağaza modeli (`glb`); yine sığmazsa söyler (gezinti/ortak.js:9). Kaydedilemezse seçenek o cihazda kalır (uyg:626).
`d` = `{yuzey, gizli, esya:[{id,x,y,a,pm,z,el,rk,t}]}` (uyg:603). Eşya `id`leri ve yüzey anahtarları kataloğa bağlı: adları değiştirilirse eski ortak kayıtlar eksik açılır.
Depo (özel Blob): `ortak/liste.json` + her kayıt için `ortak/<uuid>.gz`.
Çakışma (`degis` :15): önce etiket (`head`), sonra liste okunur, `put ... ifMatch` ile yazılır; arada biri yazdıysa reddedilir, rastgele beklemeyle baştan, toplam en çok 7 deneme. İlk kayıtta `allowOverwrite:false`. Etiket mutlaka OKUMADAN ÖNCE ve `head`den alınmalı: `get`in etiketi yazmada kabul edilmiyor (:13 yorumu).
Silme: gövde depoda kalır. AMA ad ve küçük resim yalnız `liste.json`daydı; geri koyarken yeniden yazılır. Geri koyan bir düğme/betik yok, elle yapılır. Eski gövdeleri temizleyen kod da yok.
Olası sınır **[?]**: küçük resimler listenin içinde; 300 kayda varmadan liste Vercel'in 4,5 MB yanıt sınırına yaklaşabilir.

## 4. Yerelde çalıştırma
- Mac: `Evi Gez.command`e çift tık. `python3`, `curl`, `lsof`, `open` kullanır. Port 8130; doluysa 8131, 8132... Zaten açıksa yalnız tarayıcıyı açar. Pencere açık kalmalı.
- Elle: `cd gezinti && python3 ../scripts/sunucu.py . 8130`, sonra `http://localhost:8130`. İki argüman da zorunlu. Ek paket gerekmez; `link.py` ve `sunucu.py` Python 3.8 sözdizimiyle ayrıştırılıyor ****, canlı 3.13. `python -m http.server` YETMEZ: linkten ekleme çalışmaz.
- Portu değiştirme: kayıtlar (localStorage `ev3d`, `ev3d-secenek`; IndexedDB `ev3d-esya`) adrese bağlı; başka portta boş görünür, ortak liste de açılmaz.
- Windows **[?]**: `.command` çalışmaz. `link.py` curl bulursa `/bin/sh` çağırır; Windows'ta `CURLSUZ=1` ortam değişkeni Python yolunu seçtirir (:63). Denenmedi.
- Git'ten gelen `.command` için gerekirse `chmod +x`.

`link.py`yi denemek:
```
python3 scripts/link.py "https://magaza/urun"                 # internetten
python3 scripts/link.py "https://magaza/urun" kayitli.html    # kayıtlı sayfa, internete çıkmaz
```
İkinci adres yine gerekli: link sözleri, mağaza adı, göreli fotoğraf adresleri ondan. Kayıtlı sayfa doğrudan `coz`a gider (süre sınırı ve `okutmuyor` mantığı devreye girmez). Yeni bir site yanlış okunuyorsa: sayfayı kaydet, bununla dene, düzelt, daha önce doğru okunan sayfaları da yeniden dene. Repoda hazır link test takımı bulamadım.

## 5. İnternetteki sürüm nasıl oluşur
`.venv/bin/python scripts/yayinla.py` (numpy + Pillow ister; `requirements.txt` yok), sonra `cd yayin && vercel deploy --prod`. `vercel` bu makinede PATH'te yok, npx önbelleğinde var: `npx vercel deploy --prod`.
yayinla.py:
1. `gezinti/` -> `yayin/public/` (değişenler).
2. Işık resimleri yeniden sıkıştırılır: `data/isik` (bilgisayar), `data/isik_k` (telefon, 1024 px).
3. `data/ev.glb` (35,7 MB) -> `data/ev.bin` (6,6 MB): yuvarlama + fark + gzip. Çözücüsü `uyg modelCoz` (:73). İkisi birlikte değişmeli.
4. `index.html`: `data-ortak` boşaltılır (= aynı site), `data-web` ve arama motoru engeli eklenir.
5. `yayin/public`te kaynağı olmayan HER dosya silinir.
6. `link.py` + `turler.json` -> `yayin/py/` (klasör düzeni aynı, çünkü link.py `../gezinti/data/turler.json` okur).
7. Kişisel bilgi taraması (ev klasörü yolu, e-posta, ad, Exif); bulursa hata verip çıkar. Başkası kendi adını/e-postasını :53'e eklemeli.

Elle değiştirilmez: `yayin/public/**`, `yayin/py/scripts/link.py`, `yayin/py/gezinti/data/turler.json`.
Elle yazılan kaynak: `yayin/api/*`, `yayin/py/scripts/uc.py`, `vercel.json`, `package.json`, `.python-version`, `.vercelignore`, `ad.txt`. İmza listesi ve `tur()` hem `sunucu.py` hem `uc.py`de: ikisini birlikte değiştir.
vercel.json: çerçeve yok, çıktı `public`, bölge fra1, link/al 60 sn, ortak 30 sn, noindex + DENY çerçeve başlıkları. package.json: `@vercel/blob` 3.0.1, Node 24.x.
Durum: `yayin/public` şu an `gezinti` ile aynı (yalnız index.html ve model beklendiği gibi farklı; ışık kaynakları kopyalardan yeni değil) ****. Bu derlemenin canlıya yüklenip yüklenmediğine bakmadım **[?]**.

## 6. Başka biri kendi kopyasını yayınlarsa
Aynı siteyi birlikte kullanacaklarsa buna gerek yok: yerelde değiştirir, yayını ev sahibi yapar. Ayrı site için:
1. `yayin/.vercel`i ALMA (hesaba bağlı; `yayin/.gitignore` zaten dışlıyor). Kendi hesabıyla `npx vercel login`, `cd yayin && npx vercel link` ile YENİ proje.
2. Proje adı: `yayin/ad.txt`e yaz. Yalnız hatırlatma: hiçbir betik okumuyor, `.vercelignore` yüklemiyor. Ad adres olur; şifre olmadığından tahmin edilemez bir ek kullan.
3. Blob deposu aç, erişimi **private** (kod hep `access:'private'` kullanıyor), projeye bağla. Depo adı kodda geçmiyor, serbest.
4. Ortam değişkeni adları (@vercel/blob 3.0.1 paketinden): `BLOB_READ_WRITE_TOKEN`; ya da `BLOB_STORE_ID` + Vercel'in çalışırken verdiği `VERCEL_OIDC_TOKEN` (ikisi varsa bu kullanılır). Depo bağlanınca kendiliğinden gelmesi beklenir **[?]**; canlı projede hangisi var bakmadım. Kodda başka gizli bilgi yok. Değerler repoya yazılmaz.
5. `gezinti/index.html:2` `data-ortak`: kendi adresi, SONUNDA `/` ile (kod `taban + 'api/ortak'` diye birleştirir).
6. `yayinla.py`, `npx vercel deploy --prod`. Liste boş başlar; dosya yokken boş dizi döner.
7. Kontrol tarayıcıda: Seçenekler -> kaydet, başka cihazda gör. Düz `curl` 403 alır.

`data-ortak` seçenekleri (yerel):
| Değer | Sonuç |
|---|---|
| canlı adres (şimdiki) | canlı sitenin listesine yazar/siler |
| kendi adresi + `/` | kendi listesi |
| nitelik TAMAMEN silinmiş | seçenekler yalnız bu tarayıcıda (uyg:621); deneme için en güvenlisi |
| boş `""` | yerelde bozuk: yerel sunucuda `/api/ortak` yok, 403 |

Yayın her durumda `data-ortak`ı boşaltır: canlı site hep kendi deposunu kullanır.

