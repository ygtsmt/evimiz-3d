# Konuşulanlar, kararlar ve dersler

Projenin tek uzun Claude konuşmasından çıkarıldı. Güncel durum için [DURUM.md](DURUM.md). Saatler yaklaşıktır. `yedek/`, `data/analiz/` ve geçici test dosyaları repoda yoktur.

# Bölüm 1: evin modeli

---

## 1. ev sahibinin butun istekleri ve duzeltmeleri, sirayla

| # | Yerel saat | Ne dedi (oz) | Sonuc |
|---|---|---|---|
| 1 | 26 Ara 18:37 | Ev alindi, "icini komple degistirecegiz". Su anki halin **gercekci** 3D modeli isteniyor; "oyuncak gibi degil, profesyonel, gercekci". Ileride alinacak mobilyayi atip evin icinde gorecekler, mutfak dolaplari denenecek. | Projenin ana amaci. |
| 2 | 20:01 | Fotograflar klasorde. "3 oda 1 salon 1 tuvalet 1 banyo, tuvalet koridorda". "Detayli analiz et, nasil daha iyi olacaksa oyle yap", "alelade bir is degil". Kroki/plan ne gerekiyorsa cikar. "Tum evi bu simulasyon uzerinden yapacagiz." | Yontem secimi tamamen Claude'a birakildi; kalite hizin onunde. |
| 3 | 20:31 | "Ne zaman biter" | Saat tahmini verildi (bkz. 6. bolum: tahminler hep asildi). |
| 4 | 20:36 | Bitince evin icinde gezebilecek mi; IKEA'dan begendigini salonda istedigi noktada gorebilecek mi. | Tarayicida yuruyus + esya surukleme hedefi netlesti. |
| 5 | 20:39 | Ev su an kotu durumda, tadilat olacak, esya alinacak. "Istedigim seyi istedigim yere koyabilecegim", farkli renkleri; fayans modelleri, parke, mutfak/banyo dolabi denenecek. "Belki bu urune de donusebilir, sadece bana ozel de olmaz." | Karar: motor (uygulama) ev verisinden ayri tutulacak. |
| 6 | 20:39 | "Sen devam et, bitince haber ver. Totalde ne kadar surer" | Kendi basina calisma izni + bitince haber beklentisi. |
| 8 | 22:16 | "devam et bitir" | |
| 9 | 22:24 | "bitince haber ver" | |
| 10 | 27 Ara 01:54 | "devam" (internet kesintisi/API hatasindan sonra) | |
| 11 | ~01:57 | "durma bitene kadar, iyi geceler" (yalniz ozetlerde geciyor: K:884, K:1105; dosyada ayri mesaj olarak gorunmuyor) | Gece boyunca kesintisiz calisildi. |
| 12 | 08:25 | "ac bakayim" | Yerel sunucu + tarayici acildi. |
| 13 | 08:29 | Ekran goruntusu: sayfa "Ev yukleniyor..." cubugunda kaldi | Bkz. 5. bolum, Chrome GPU olayi. |
| 14 | 08:35 | **"Kanka inanilmaz iyi olmus. Eline saglik."** Eksik: URL'den esya ekleme yok. "Gerekli bilgi butun URL'de yoksa bile doldursun." | Kalite ONAYLANDI. Link ozelligi baslatildi (bolum 2). |

Cikarim (ev sahibinin soyledigi degil, davranisindan): kisa, gundelik Turkce yaziyor, teknik ayrinti istemiyor; "ne zaman biter" diye soruyor; Claude'un karar verip ilerlemesini istiyor; sonucu kendi gozuyle goruyor.
Bu bolumde gorsel/oda duzeyinde tek bir duzeltme istegi YOK: butun oda duzeltmelerini fotograf karsilastirmasi yapan ajanlar buldu.

### ev sahibinden istenip bu bolumun sonunda hala gelmeyenler
Metre olculeri: salonun eni-boyu, mutfagin eni-boyu, balkonlu odanin boyu, tavan yuksekligi. Bir de balkon fotograflari. (Uygulanmasi: `data/plan_duzeltme.json`, bkz. 3.)

---

## 2. Kararlar ve nedenleri

**Genel yaklasim**
- Blender (Cycles) ile parametrik model + tarayicida three.js gezinti. Neden: "gercekcilik" sabit goruntulerde Cycles'tan, "icinde gezme/deneme" tarayicidan gelsin. ev sahibine bastan soylendi: gezinti fotograf kadar gercekci olmaz, asil gercekcilik secilen acidan render'da.
- Isik haritasi (lightmap) Cycles'ta pisirilip tarayicida kullaniliyor. Neden: gercek zamanli isikla bu gercekcilige ulasilmaz. (Gerekce konusmada acikca tartisilmiyor; sonuc boyle.)
- Her dolap/parca ayri adli birim. Neden: tek tek kaldirilip degistirilebilsin.
- Motor ev verisinden ayri. Neden: urune donusme ihtimali. Claude'un urun gorusu: buyuk rakipler var (Planner 5D, Homestyler); fark, Turkiye'de satilan gercek urunler + evi telefon fotografindan cikarma olabilir; once bu evde calissin.
- Kat planini 3 bagimsiz ajan cizdi, 4. (hakem) karsilastirdi. Neden: elde plan/olcu yok, tek cozum hatasi yakalanamaz. Ise yaradi: balkonlu oda 3,77 m cikan plan digerlerinde 4,30/4,31'di.
- Ana plan olarak `plan_walk` secildi, digerleri degil: fotograf kameralari (poz) ona gore cozulmustu. Farklar `data/plan_duzeltme.json` ile ustune yaziliyor, plan dosyasi elle degistirilmiyor. **Oda kimlikleri (oda1/2/3) walk plandaki gibi kalacak**; planlardan biri oda1/oda3'u ters adlandirmisti.
- Oda modulleri `house.json`'dan konum okur (`build(h)`), sabit koordinat yazmaz; plan degisince oda yeniden oturur. Ajanlar bunu plani esneterek denedi.

**Isik ve goruntu**
- Penceresiz hol, koridor, tuvalet, banyoda gunduz de lamba acik.
- Gunduz gokyuzu gucu 3.0'a cikarildi: avize sonunce icerisi karanlik kaldi.
- Oda basina otomatik pozlama (goz alismasi) + oda basina beyaz ayari. Neden: gunduz isigi renkleri kahverengiye cekiyordu, gri koltuk kahverengi gorunuyordu.
- Isik resimleri kayipsiz webp. Neden: kayipli hali dar yuzeylerde renk lekesi birakiyordu.
- "Eskiler sokulmus" hali icin ayri isik haritasi (`_y_b` duvarlar, `_e_b` kalan sabitler) mutfak, banyo, wc, hol icin. Neden: eski dolap kalkinca golgesi duvarda/korniste kaliyordu.
- Lambalar (`Isik_*`) isik haritasina girmiyor ve isik kesmiyor: banyo lambasinin cami kendi isigini kesip odayi karartmisti.
- Fotograf karsilastirmasinda yatak odasi lambalari kapali (fotograflarda sonuk), son kurulumda acik: `ODA_ISIK=1`.

**Uygulama davranisi**
- Adres/port sabit 8130: kayitli duzen tarayicida bu adrese bagli.
- Hazir mutfak/banyo takimi konunca eskiler kendiliginden kalkar, kaldirinca geri gelir.
- "Kendi esyan": olcu + fotograf -> kutu; .glb varsa gercek model. ev sahibinin "IKEA'dan begendigimi goreyim" istegine ilk cozumdu; link okuma sonra eklendi.
- Bir dolabin "kaldirilabilir" mi "kalir" mi oldugu ad listesiyle belirleniyor: `KALIR` ve `SOKULUR`. Simulasyonda KALAN: pencere/dograma, petekler, supurgelik, kartonpiyer, kirisler, elektrik/priz/anahtar/sigorta, kombi, esik, kapi+kasa, boru, denizlik, avize/sarkit, kablo. SOKULEN: butun mutfak dolaplari, tezgah, evye, davlumbaz, dogalgaz hatti; banyoda klozet, lavabo, ayna, dus teknesi, batarya, yuksek petek; WC'de her sey; holde vestiyer; perdelikler. **DIKKAT: bu yalniz simulasyonun listesi; gercek tadilatta neyin kalacagina dair ev sahibinin bir karari bu bolumde YOK** (yalniz "icini komple degistirecegiz").

---

## 3. Gercek ev hakkinda bilinenler

### Olcu nereden geldi
- 111 telefon fotografi, WhatsApp'tan gectigi icin toplam ~6 MB, cok sikismis; geceleyin/yalniz lamba isiginda cekilmis. 104,105,107,108,109 = 99,100,98,97,95'in kopyasi; 97/98 neredeyse siyah; 8,33,37,48,52,57 bulanik.
- Olcek dayanagi: yer karosu 33x33 + derz = 0,335 m, duvar fayansi 20x25 cm. Bagimsiz kontrol: petekler her odada 0,59-0,62 m yuksek cikiyor (standart 0,60).
- Yaklasik 85 fotograf elle isaretlenip tek demet cozumunde birlikte cozuldu; tel kafes 27 (hakem: 39) fotografin ustune bindirilip kontrol edildi.
- Genel hata payi: olcek +-%2-3; odalarin eni/boyu +-10-12 cm. ev sahibine soylenen de bu.
- **Tek bir metre olcusu butun olcegi kilitler:** hol eni (tahmin: hakem 1,91 / model 1,93 m), giris duvarindan karsi duvara 3,80-3,82 m.

### Modeldeki odalar (bugun `data/house.json`; en x boy = dis dikdortgen, girinti-cikinti var)
| Kimlik | ev sahibinin/arayuzun dili | m | m2 | tavan |
|---|---|---|---|---|
| hol | giris holu | 1,93 x 3,82 | 7,4 | 2,64 |
| koridor | hol ile tek mekan | 1,21 x 3,25 | 3,8 | 2,43 |
| wc | tuvalet, ALATURKA, koridordan girilir | 1,05 x 2,36 | 2,5 | 2,45 |
| banyo | klozetli, koridorun sonunda | 2,42 x 2,01 | 4,8 | 2,43 |
| mutfak | | 4,14 x 2,60 | 10,5 | 2,66 |
| salon | | 4,14 x 6,03 (kapi nisi disinda en 3,78) | 23,2 | 2,66 |
| oda1 | Balkonlu oda | 3,19 x 4,22 | 13,3 | 2,67 |
| oda2 | Orta oda (WC karsisi) | 3,75 x 3,26 | 12,0 | 2,68 |
| oda3 | Giris odasi | 3,76 x 3,31 | 12,2 | 2,68 |
Toplam ic alan 89,5 m2 (ilk kurulumda 88,6; duvarlarla brut 104,1). Ayrica WC ile banyo arasinda 1,05 x 0,68 m aydinlik (isik bacasi) CIKARIM: iki kucuk pencere karsilikli, icini gosteren fotograf yok.
Koordinat: metre; orijin giris kapisinin ic yuzunun ortasi, +Y iceri dogru, +X sag, Z yukari. three.js = (x, z, -y).
Yerlesim: girince solda oda3 kapisi, petek, oda2, oda1; sagda vestiyer, mutfak, salon, WC; koridorun ucunda banyo. WC kapisi oda2'nin tam karsisinda. Hol-koridor arasinda kapi yok.
Dis cephe: +X (salon, mutfak; ikisinde balkon kapisi), +Y (salon, banyo, oda1), -X (uc oda; oda1'de balkon kapisi).

### Plan duzeltmeleri (hepsi `data/plan_duzeltme.json`)
- oda1 boyu 3,77 -> 4,22 m. Kanit: 7 ve 32 numarali fotograflarda kamera duvara 3 cm kaliyordu; duzeltince 11, 38, 32 tam oturdu. (ev sahibine bir ara "yaklasik 4,15" dendi; modeldeki deger 4,22.)
- Mutfak: guney duvari -0,20 -> -0,12 m; bordur 0,88-0,95 -> 1,00-1,07 m; GB kolon 50x40 cm; KB kolon eklendi. Once "12 cm alcakta, 8 cm kaymis, kolon eksik" bulgusu.
- Banyo: KB kolon/kiris x -0,48 (4 cm eksikti), kiris alti 2,14, guney pencere 1,10-1,53, kuzey denizlik 1,60; duvar basina derz kaymasi (`tile_off`), yer karosu fazi (`floor_off`), alaturka tas icin yer deligi (`floor_holes`).
- Yeni olcu gelince: ayni dosyada `set` yoluna yaz, `make_house.py` calistir, tekrar kur (OKU.md'de komut var).

### Malzeme ve durum (mevcut hal)
- **Yerler:** hol, koridor, mutfakta kesintisiz bej-gri 33x33 seramik; derzler giriste koyu/kirli. Salon ve uc odada ayni acik kayin/mese laminat, salon ve odalarda tahtalar X yonunde (oda2'de yon cikarim). Banyo/WC'de mavi 33x33.
- **Banyo + WC duvar:** 1,008'e kadar mavi 20x25, 7,7 cm susleme bordur, ustu tavana kadar beyaz. Tavan elle sivali, puturlu, yer yer boyasi kalkmis.
- **Mutfak duvar:** 1,00'a kadar bej mermer desenli 20x25, 7 cm bordur, ustu beyaz. Kiraz folyolu cerceve + beyaz kapak dolaplar (2 kapak buzlu cam), beyaz Marmara mermeri tezgah (lekeli, kenari catlak), ankastre evye, dar davlumbaz, kombi balkon tarafinda, siyah dogalgaz borusu ustten dolasiyor. Bulasik/camasir makinesi, firin/ocak, buzdolabi yerleri BOS. Genel hal: "1990 sonu-2000'ler, temiz ama yipranmis".
- **Duvarlar:** mat beyaz boya. Kapi kasalari elle boyanmis, dalgali kenarli kizil kahve; kanatlar mese kaplama (oda3'unki cok yipranmis, WC'ninki bordo boyali). Giris kapisi celik, koyu ahsap gorunumlu. Pencereler kahverengi dograma (ahsap mi PVC mi belli degil).
- **Hasar:** banyo kuzey penceresi kotu (curuk alt kenar, dokulen dolgu, bant); banyo kapi kasasinin dibi curuk; dus teknesinde ciplak pasli delik ve kirik karo; iki yerde delinmis fayans, bordur ustunde kilcal catlaklar; WC bati duvar dibinin derzleri ve tas cevresi sararmis; mutfakta bazalar eksik/gevsek; WC blogu kosesinde boya kalkmis + ince catlak; salonda bati duvarinda kapaksiz priz ve sarkan kablolar; giriste ucu acik galvaniz boru.
- Banyonun bati duvarinda yuksekteki "beyaz kutu" bir petek.
- Gevsek esyalar (canta, sise, terlik, kova, katlanir sandalye) bilerek modellenmedi.
- Hatali sanilan ama DOGRU olanlar: mutfak peteginin duz gorunmesi fotografta da oyle; mutfak camindaki tirtik eski silikon; mutfak kapisi arkasindaki beyaz leke gercek gunes. Bunlari "duzeltme".

### Bilinmeyenler / tahmin edilenler
- **Balkonlar:** uc balkon kapisi var (salon, mutfak, oda1), hic fotograf yok; olcu, sekil, salon-mutfak ortak mi belli degil. Modelde yok.
- En zayif olculer: salon boyu (6,03; hakem 6,00; +-12-20 cm), oda1 boyu (+-14), oda2/oda3 derinligi (+-12).
- Duvar kalinliklari dogrudan olculmedi. Hol-mutfak/salon duvari modelde 0,18,'ye gore 0,13-0,15 olabilir; vestiyer girisinde dogu duvari x 1,31 olabilir (model 1,38) -> gercek vestiyer 40-43 cm derin, modelde 52.
- Tavan: salon icin bir katalog 2,78 dedi, plan/hakem 2,66 +-0,06. Metreyle bakilmali.
- WC'nin guney (kapi) duvari hic gorunmuyor; boyu 2,33-2,36 +-0,07.
- Avize govdesi, banyo/WC lambalari, oda3 lambasi, sigorta kutusu genisligi, kombi eni tahmin.
- Modele evden ayri, `odalar.py` icinde eklenmis yapi: salon kapi nisi lentosu, oda2/oda3 kapi ustu kirisleri ve kapi arkasi ince kolonlar, oda1 kosesindeki 7x8 cm kutulu boru. `house.json`'da ARAMA, orada yok.

---

## 4. Kalite nasil olculdu

1. **Fotografla yan yana:** cozulmus kamerayla ayni acidan render -> `scripts/karsilastir.py --photos ... --out ...` (kameralar `data/pozlar.json`, 94 fotograf; bugun 62'si "iyi", 20 "tahmini", 9 mutfak, 3 banyo etiketli). Her oda ajani 8-14 tur yapti, sonra ikinci, sifirdan bakan denetci ajan (banyo ve odalar tamam; mutfak ve hol denetcileri milimetre-alti cilaya girince durduruldu, dosya degisiklikleri korundu).
2. **Sayisal kontroller:** duvar hacmi elle hesapla ayni (11,8888 / 11,8889); yurunebilir alan tek parca; kopya yuzey yok.
3. **Tarayici betikleri (headless Chrome):** `ui.mjs` (yurume, duvardan gecmeme, malzeme, geri al, surukleme, kayit), `kendi.mjs`, `y1.mjs` (9 odaya ulasma, evden cikamama), `z1`, `z2`, `tel.mjs` (telefon boyu, kalicilik, akicilik), `sonra.mjs` (tadilat sonrasi ornek), `oda.sh` (butun odalar tek tablo).
4. **Dusmanca test ekibi:** 3 test acisi + her aciya dogrulayici. Tur 1 (wf_1d16432e): kod/kullanim/veri acilarindan 54 bulgu basligi (tekrarlarla; ozette "~45"), hepsi dogrulandi ve uygulandi. Tur 2 (wf_a95e36b0): 16 bulgu, hepsi dogrulandi ve uygulandi. En degerlileri: takim koyunca eski golgenin geri gelmesi, ilk acilista kromun simsiyah olmasi, isik degistikce ~57 MB sizinti, kosedeki dolabin her yenilemede 90 derece donmesi, lambanin isiginin duvardan komsu odaya gecmesi, ayna yerine buzlu cam gorunmesi.
5. **Son soz ev sahibinin gozu:** 27 Ara 08:35 "inanilmaz iyi olmus".
- TEST EDILMEDI (bu bolum sonunda): gercek telefon, Safari.

Bitis durumu (27 Ara ~04:40): 52 isik haritasi (9 oda x yapi `_y` / esya `_e`, 4 odada bos-oda `_b` cesitleri, hepsi gunduz+gece), 2048 cozunurluk; `renders/simdi` 24 kare (12 aci x gunduz/gece), `renders/sonra` 10 ornek; katalog 74 malzeme, 63 urun (4'u hazir takim: 3 mutfak, 1 banyo).

---

## 5. Denenip birakilanlar / hatalar ve dersler

**Teknik**
| Olay | Ders |
|---|---|
| Uc plandan biri oda1'i 45 cm kisa verdi | Tek cozume guvenme; kamerasi duvara yapisan fotograf ipucudur |
| Bordur 12 cm alcak, derzler kaymis: fayans sirasi bandin basindan degil z=0'dan basliyordu | `walls.py` artik bant basindan sayiyor; yeni bant eklerken bunu koru |
| Dokular gorunmuyordu (UV katman adi) | `lib.py` acik "UVMap" katmani kullaniyor |
| Isik haritasinda kum gibi benek | Gurultu giderici (OIDN) dar yuzeydeki gurultuyu doku sanip birakiyordu; cozum: bos piksellere ayni gurultuyu serpip sonra temizlemek (`web_isik.py`, `tek()`) |
| Parcalar birlestirilince lamba cami kendi isigini kesti, banyo karardi | Lambalari (`Isik_*`) ayri birim tut, isik haritasina katma |
| "Duvara yapisma" ayari `koy()`'da tanimsiz degisken (`yap`) birakti, butun esya koymayi bozdu | Her uygulama degisikliginden sonra `ui.mjs` benzeri uctan uca test |
| Perde (0,0,0)'a gidiyordu | Pencere merkezi duvar cizgisinin ustunde; iceri kaydirmak gerek |
| **Kismi pisirme banyonun UV'sini kaydirdi** | `data/lm_uv.json` denetimi: kayan oda otomatik yeniden pisiyor. Bu dosyayi silme (yoksa her sey "degismis" sayilir) |
| `eski_vernik` malzemesi tarayicida beyaz (#e7e7e7) | Yeni malzeme `lib` disinda olusturulursa `m["tanim"]` yazilmali |
| Headless Chrome betikleri `b.close()`'ta asili kaldi | Betik sonunda `process.exit()`; sahipsiz headless Chrome'lari temizle |
| Mermer damari kivrikti, mese karo damari yanlis yondeydi, terrazo kahverengiydi | `katalog.py`'de duzeltildi |
| Panel basligi tekrari, TRK harfleri, vb. ~65 kucuk arayuz duzeltmesi | Yedekler `yedek/uygulama_*.js` |

**Bellek/makine**
- **16 GB'ta iki Blender (ya da Blender + birkac test tarayicisi) ACMA.** 27 Ara 03:23-03:31'de ikisi de takildi; ustelik ev sahibinin kendi Chrome'unun ekran karti sureci 3 kez coktu, bu yuzden sabah sayfa "yukleniyor"da kaldi. Cozum: `chrome://restart`. Uygulama artik WebGL yoksa anlasilir ileti veriyor.
- Ekran karti isleri `scripts/kilit.py` (dosya kilidi `/tmp/ev3d_render.lock`) ile siraya girer.
- Mac uyuyunca ~25 dk'lik pisirme ~3 saat surdu; sonra `caffeinate` ile cozuldu. Pil iki kez %13 ve alti; gecici klasor yeniden baslatmada silinir -> onemlileri projeye yedekle.
- Tahminler tutmadi: ilk "22:30-23:00", sonra "01:00-02:00", "23:45"; gercek teslim 27 Ara ~04:42. Sebep: uyku, internet kesintisi, bellek, test turlari. Yeni tahmin verirken pay birak.

**Surec**
- ev sahibine saat verildi ama ajan sonucu gelmeden once "bitti" denmedi; 21:58'de acikca "daha bitti demiyorum" yazildi. Iyi isledi.
- Denetci iddialari da yanlis cikabiliyor: "cift yuzey" ve "uc odanin ampulu holde" iddialari kontrol edildi, ikisi de yanlisti. Bulguyu uygulamadan once kanitla.

---

## 8. Celiskiler

1. Oda1 boyu: konusmada "~4,15", dosyada 4,22. Dogrusu dosya.
2. Mutfak eni: `plan_walk` 2,68 (guney duvari -0,20), hakem 2,58, model 2,60. Dogrusu model.
3. `data/house.json` icinde `D_giris.p0-p1` metinde "dis kenar, ~1,05 m" yaziyor ama deger 0,95: `make_house.py:25` (FRAME_LIP) her yandan 5,5 cm dusuyor. Metin guncellenmemis.
4. Laminat rengi: ajanlar #c69d77 onerdi, palette bugun #c1955f (fotografa gore %10 aciklik duzeltmesi sonra).
5. Gezinti pozlamasi: ozetlerden birinde hedef .48/.54 ve ust sinir 8, simdiki kod tek hedef .54, ust sinir 12.
6. "Hol_Vestiyer" modelde 52 cm derin, gercek 40-43 cm olabilir.
8. Hakem: salon tavan 2,66; katalog 2,78. Cozulmedi.

# Bölüm 2: linkten eşya, müzik, internet sürümü
 = koddan çıkarım, denenmedi. [DOĞRULANMADI] = teyit edilemedi.

## 0. Bu bölümün tek cümlelik özeti
Ev modeli ve gezinti bitmiş haldeyken sırasıyla: linkten eşya ekleme (iki denetim turuyla), kombiye magnet, TikTok'tan arka plan müziği,
Vercel'de internet sürümü + ortak "Seçenekler" eklendi. Son istek: nişanlısı kendi Claude'uyla devam etsin diye her şeyi repodaki MD'lere yazmak.

## 1. ev sahibinin istekleri ve düzeltmeleri, sırayla
| UTC | İstek (yazımı düzeltilmiş) | Sonuç |
|---|---|---|
| 05:25 | "aç bakayım" | Uygulama açıldı (bölüm 1'in sonu) |
| 05:29 | Ekran görüntüsü: "Ev yükleniyor…"da takılı | Sebep bizdik: bellek dolmuş, Chrome 3D'yi kapatmış. `chrome://restart` + yenile. Uygulamaya WebGL yok mesajı kondu |
| 05:35 | "İnanılmaz iyi olmuş. Sadece URL'den eşya eklemeyi göremedim. Gerekli bilgi URL'de yoksa bile doldursun." | Linkten ekleme; eksik alan tahminle dolar, turuncu yazar. 07:49'da teslim |
| 09:16 | Kombinin üstüne ufak, [ev sahibinin verdiği logo]lu magnet | 09:21'de teslim |
| 09:22 | Arkada sürekli şu TikTok videosunun müziği çalsın; sesi kapatma da alttaki düğmeler gibi görünsün (Eşya ekle, Seçenekler, Geri al, Sesi kapat) | 09:35'te teslim |
| 09:45 | "Bunu nişanlım kullanabilir mi, Vercel ile falan deploy alsak" | Plan ve soru (şifre + ortak kayıt) sunuldu |
| 09:52 | "şiffre koym yayınla ver" | "Şifre KOYMA" diye anlaşıldı; şifresiz yayınlandı. ev sahibi sonradan ne onayladı ne itiraz etti |
| 10:09 | "devam et" (araç bağlantı hatası verdikten sonra) | Sürdürüldü |
| 10:37 | "bitti mi" | Yükleme zayıf internetten yarım kalmıştı; 11:01'de teslim |
| 11:27 | "Bu agent'a kız arkadaşımla yazışarak devam etmeni istiyorum, nasıl yapabiliriz?" | Yollar araştırıldı, sitede "İstek yaz" kutusu önerildi, onay soruldu |
| 11:29 | "Bu projenin reposuna konuştuğumuz her şeyi, bütün yaptıklarımızı, projenin son durumunu yaz. Onun kendi Claude'u o MD'leri okuyarak anlasın, kendisi devam ettirsin." | Şu anki iş. "İstek yaz" önerisinin yerine geçti; kutu YAPILMADI, onaylanmadı |

Önceki bölümden taşınan, hâlâ geçerli temel istekler: oyuncak değil gerçekçi model; istediğini istediği yere koyma; farklı renk, fayans, parke,
mutfak/banyo dolabı deneme; "belki ürüne de dönüşebilir, sadece bana özel olmaz". Bu yüzden motor (genel kod) ev verisinden ayrı tutulur.

## 2. Kararlar ve nedenleri

### Linkten eşya
- **Eksik bilgi tahminle dolar, tahmin olduğu görünür** (turuncu, "tahmin" etiketi, düğmenin üstünde "Tahmin: …"). Neden: ev sahibi açıkça istedi; ama yanlış ölçüyle alışveriş yapılmasın.
- **Mağaza engeli aşılmaz.** Trendyol (403) ve Amazon (202) programa sayfa vermiyor. Yol: addan/linkten tahmin + kullanıcı sayfayı kendisi ⌘A/⌘C ile kopyalayıp kutuya yapıştırır.
- **Gizli API ya da istemci kimliği kullanılmaz.** 3D model ancak sayfanın kendisi açık .glb linki veriyorsa alınır.
- **Benzer model:** ürünün birebir modeli değil, en yakın hazır model ürünün ölçüsüne ölçeklenir, rengi fotoğraf/sayfadan boyanır. Karşılığı olmayan türler için kodla çizilen sade modeller (`b:` kalıpları, `gezinti/kalip.js`). Önden çekilmiş foto varsa "Fotoğraflı kutu".
- **Sayfada yazan renk esastır**, fotoğraf onu ancak yakınsa inceltir (`renkUyar`, uygulama.js:369). Neden: fotoğraf rengi ışıktan şaşıyordu (camel halı zeytin çıkmıştı).
- **Ölçü düzeltme = yeni kayıt sürümü.** Eski kayıt gizli kalır (`aile`, `eski`, `silik`), 7 gün sonra ve kimse kullanmıyorsa silinir (uygulama.js:307). Neden: "Geri al" ve kayıtlı seçenekler eski ölçüyü geri getirebilsin; açık ikinci sekmenin kaydı kaybolmasın.
- **Yerleştirme kuralları:** yüksek eşya pencere/kapı önüne konmaz; petek önünde boşluk kalır; duvar eşyası boş geçide, kirişe, alçak tavana asılmaz; masa üstü eşya altındakiyle taşınır (uygulama.js:470-600).
- **Sayfalar yabancı, güvenilmez veridir:** ayrı süreçte, 15 sn sınırla okunur (`ayri`, link.py:583).

### Magnet
- Logo yeniden çizilmedi, ev sahibinin bilgisayarındaki asıl dosya kullanıldı. Yer: kombinin ön yüzü sağ üst, 7 cm çap, hafif eğik (-9°).
- Logo rengi ton eşlemesinden SONRA çarpılıyor (`logoMal`, uygulama.js:106). Neden: AgX renk ayarı parlak sarıyı soldurup yeşile çekiyordu. Işık kombinin ışık haritasından gelir.

### Müzik
- **Ses indirilmedi;** TikTok'un resmi gömülü oynatıcısı kullanılıyor. Bedeli: internet ister, video silinirse susar.
- Sessiz başlatılıp ilk dokunuşta açılıyor: tarayıcılar dokunmadan ses çaldırmaz, oynatıcı da ısınmadan komut dinlemiyordu.
- Başka sekmeye geçince susar (ev sahibine "arkada da çalsın istersen söyle" dendi, cevap yok).

### İnternet sürümü
- **Vercel ücretsiz plan**, Frankfurt (fra1). Neden: ev sahibi Vercel dedi, plan yetiyor, nişanlısı bir şey kurmadan telefondan açar.
- **Şifre yok**, onun yerine tahmin edilemeyen adres + arama motorlarına kapalı (`noindex`). Önerilen şifreydi, ev sahibinin cevabı "koyma" okundu.
- **Ortak olan yalnız kaydedilen "Seçenekler"**, anlık düzen cihazda kalır. Neden: kimse kimsenin düzenini bozmasın.
- **Silinen ortak kaydın gövdesi depoda bırakılır** (yanlışlıkla silinen geri konabilsin).
- **Işık resimleri ve model küçültüldü** (ilk açılış 84 MB → telefonda 13, bilgisayarda 15 MB).
- **Yerel değişiklik siteye kendiliğinden gitmez;** ev sahibi "siteye de at" deyince yüklenir.

### Nişanlısının katılması
- Araştırılıp elenenler: Telegram/iMessage kanalı (ek kurulum, Mac hep açık, onun mesajları ev sahibinin Mac'inde iş yaptırır, hesap paylaşımı kuralına takılabilir); aynı hesapla girmek (kural yasaklıyor); Slack (şirket paketi ister, yerel projeye ulaşmaz).
- Öneri "İstek yaz" kutusuydu. ev sahibi bunun yerine MD ile devri seçti: kendi hesabı, kendi Claude'u. İstenmeden "İstek yaz" yapılmamalı.

## 3. Denenip bırakılanlar / geri dönülenler
- İlk ayrıştırıcı kuralları 63 örnek sayfaya bakarak yazıldı (150/153) ama hiç görülmemiş sayfada mobilya 32/49, diğer 22/33 tam doğru çıktı → `link.py` baştan yazıldı.
- 3/4 açılı ürün fotoğrafını kutunun önüne germek → "önden mi" denetimi (düz kenar testi) geldi.
- Kelime uzunluğuna göre tür seçmek ("Koltuk Sehpası" → koltuk) → son isim kazanır + ek kuralları.
- Aksesuar kelimelerini kökten yakalamak ("minderli" → Diğer) → yalnız iyelik ekli biçimler (`_AKS`, link.py:354).
- Magnet rengini gerçek ışıkla, sonra ayarları yan yana deneyerek tutturmak → olmadı, çözüm ton eşleme sonrası çarpım.
- Paylaşılan listeyi `get` etiketiyle yazmak → canlıda "ETag mismatch", `head()` etiketi kullanılıyor (yayin/api/ortak.js:15).
- 50 paralel dosyayla Vercel yüklemesi → zayıf hattı boğdu (paket kaybı ~%75); eşzamanlılığı 3'e indiren yerel vekil ile geçti. Vekil betiği yalnız geçici klasörde (`vt/vekil.mjs`), projede yok.
- Adres paylaşımı için ortak "canlı düzen" (herkes aynı anda aynı odayı düzenlesin) yapılmadı, bilinçli.

## 4. Linkten eşya nasıl çalışıyor
Akış: link kutusu ("Eşya ekle"nin en üstü ya da sayfanın herhangi bir yerine yapıştırma, uygulama.js:344-345) → `POST /api/link` → `scripts/link.py linkten()` → JSON → fotoğraflar `GET /api/al?u=` ile → `gezinti/urunfoto.js incele()` → `linkForm` (uygulama.js:383) → "Odaya koy" → `linkKaydet` (:417), kayıt IndexedDB `ev3d-esya`.

- **Okunan yerler:** JSON-LD, og: etiketleri, tablo/etiket satırları, betik içindeki veri, başlık, linkteki sözler; TR + EN + biraz DE.
- **Kaynak etiketi** her ölçüde: `sayfa`, `link`, `foto` (tam önden fotonun oranından), `model` (.glb'den), `tahmin`, `sen`.
- **58 ürün türü**, tipik ölçü ve hangi modele benzediği: `scripts/turler.py` → `gezinti/data/turler.json`. json elle değiştirilmez.
- **Sayfa açılmazsa** (`okutmuyor`): 1 = mağaza okutmuyor (202/401/403/405/503 ya da boş/robot sayfası), 2 = açılmadı/yavaş, 3 = yoğun (429), 4 = ürün kaldırılmış (404 ya da başka sayfaya yönlenmiş). Hepsinde ad ve varsa ölçü linkten alınır, gerisi tahmin.
- **Tür bilinmiyorsa** ve adı da yoksa form "Ne olduğunu yaz ya da seç" der.
- **Sığma uyarısı:** `sigarMi` (uygulama.js:378) tavanı, oda enini boyunu, en uzun boş duvarı söyler. Evin ölçüleri tahmin olduğu için bu uyarı da tahmindir.

**Sınırlar**
- İndirme: sayfa toplam 20 sn / 12 MB, bağlantı 8 sn, en çok 8 yönlendirme; ayrıştırma 15 sn. Yapıştırılan sayfa yerelde 25 MB, Vercel'de 4,3 MB; fotoğraf Vercel'de 4,3 MB.
- Aynı anda yerelde 3 sayfa + 5 foto; sıra 30 sn'de gelmezse "Şu an çok iş var".
- En çok 7 fotoğraf; form ilk ~4 sn'de gelenlerle açılır, geç gelen sonra eklenir (biri yazarken bekler).
- Ölçü en fazla 600 cm.
- Şekil birebir değil. Ayna: köşeli/yuvarlak/oval/kemerli; halı: köşeli/yuvarlak elle seçilebilir.
- Halının uzun kenarı bilerek "en" yazılır.
- Yanlış ölçü "sayfada yazıyor" diye gelebilir (bkz. testler). Almadan önce ürün sayfası ve metre.
- Vercel'den istek yurt dışı sunucudan gider; bazı mağazalar orada geri çevirebilir. IKEA çalıştı, Trendyol tahmine düşüyor.

**Mağazalar (denenen)**: çalışan IKEA, Vivense, İstikbal, Bosch, JYSK, Doğtaş, Hepsiburada (1-5 sn). Hepsiburada ikinci turda bir denemede 403 verdi (denet2 raporu), yani dönem dönem değişiyor. Okutmayan: Trendyol, Amazon.com.tr. İkinci turda 429/403 veren başka siteler de oldu.

**Güvenlik kuralları (bozulmamalı)**: yalnız http/https, port 80/443, IP denetlenip o IP'ye bağlanılır (ev ağı kapalı), her yönlendirme yeniden denetlenir; `/api` yalnız kendi sayfasından (Host/Origin/Sec-Fetch-Site); curl `-g -q --proto`, `ulimit -f`; mağaza .glb'si dış adres çağıramaz, içindeki ışık/kamera atılır (`glbAc`, uygulama.js:310).

**Taşınabilirlik**: `link.py` curl varsa `/bin/sh` + `ulimit` kullanır, yani macOS/Linux. Windows'ta curl.exe bulunur ama `/bin/sh` olmaz → muhtemelen hata; `CURLSUZ=1` ortam değişkeni saf Python yolunu (`_cek`, link.py:32) zorlar. `Evi Gez.command` yalnız macOS.

## 5. Magnet, müzik
- Magnet verisi `data/magnet.json` → `scripts/web_isik.py:94` ile `gezinti/data/ev.json` içine. Kombi kaldırılırsa magnet de gider. Logo dosyası `gezinti/data/sus/`.
- ev sahibine sorulup cevapsız kalan: büyütme/yer değiştirme/yazılı sürüm, buzdolabına ikinci magnet.
- Müzik `data/muzik.json` (`tiktok` video numarası) → web_isik.py:95 → ev.json; kod `gezinti/muzik.js`. Tercih localStorage `ev3d-ses`. Başka video için iki json'da numarayı değiştir.
- Video 15 sn, döngüde. Yavaş hatta ses 20 sn'yi bulabilir; 40 sn'de hiç açılmazsa bırakır, düğmeye basınca yeniden dener. Kendi başlayamazsa köşede küçük oynatıcı çıkar.
- TikTok ilk açılışta çerez sorusu sorabiliyor (testte görüldü).

## 6. İnternet sürümü ve ortak seçenekler
- Adres OKU.md'de. **Şifresiz: linki bilen herkes evi görür, kayıtları siler.** Repo herkese açık olursa adres de sızar.
- `scripts/yayinla.py` : `gezinti/` → `yayin/public` (ışık webp q95, telefon için yarım boy `isik_k`, model → `ev.bin`), `link.py` + `turler.json` → `yayin/py`. `yayin/public` ve `yayin/py` elle değiştirilmez.
- Yayın: `cd yayin && vercel deploy --prod`. İnceleme anında `gezinti/` ile `yayin/public` ve `link.py` kopyası birebir aynıydı.
- Uçlar: `yayin/api/link.py`, `al.py` (Python 3.13), `ortak.js` (Node 24, @vercel/blob 3.0.1, özel depo).
- Kayıt biçimi: `ortak/liste.json` [{id, ad, r(küçük resim), t}], her seçeneğin gövdesi `ortak/<uuid>.gz` = {d: düzen, urunler: kendi eşya kayıtları}. En çok 300 kayıt, istek 4,4 MB; istemci 4,1 MB'a sığdırmak için önce büyük fotoğrafı, sonra mağaza 3D modelini bırakır (gezinti/ortak.js:9).
- Yerel sürüm de aynı ortak listeyi kullanır: `gezinti/index.html` `data-ortak` canlı adresi gösterir; sunucu yalnız `http://localhost:8130` kaynağına izin verir (ortak.js YEREL). 8130 doluysa `Evi Gez.command` 8131'e geçer → ortak liste çalışmaz ve tarayıcıdaki kayıtlar da görünmez (adrese bağlı).
- "Ortak yap: …" eskiden yalnız cihazda duran kaydı siteye taşır. İnternet yoksa kayıt cihaza düşer.
- Ücretsiz plan sınırları (konuşmada yazan, [DOĞRULANMADI]): 100 MB yükleme, 4,5 MB istek/yanıt, Blob 1 GB, ayda 10 bin basit / 2 bin gelişmiş işlem.
- **Yayın yetkisi ev sahibinin Vercel hesabında.** `yayin/.vercel` ve `.env*` gitignore'da; başka makinede klon canlı siteyi güncelleyemez. Konuşulmadı.

## 7. Testler ve sonuçları
| Ne | Sonuç |
|---|---|
| Kayıtlı 63 sayfa (`dene.py`) | 153/153 ölçü |
| Kayıtlı 81 sayfa (`dene2.py`) | 73/81 sayfa, 214/219 ölçü |
| 2. tur yeni mobilya | hiç görülmemişken 12/22 sayfa, 52/66 ölçü (7 yanlış "sayfada yazıyor" etiketli); düzeltme sonrası 18/22, 64/66 |
| 2. tur diğer ürünler | 28/31 sayfa, 73/78 ölçü |
| 1. tur, görülmemiş | mobilya 32/49, diğer 22/33 |
| Uygulama `link3` / `link4` | 43/43; `link4` hepsi geçer, `a` grubunda bilinen 2 yanlış alarm (Giriş peteği yüzünden 15 cm açık durma) |
| Gerileme (`ui tel y1 z1 z2 dok link2 kalip`) | sorunsuz, 60 fps |
| Saldırı sayfaları, ev ağı adresleri | son `link.py` ile geçti |
| Müzik | çalma, 15 sn döngü, sus/duraklat/devam, yenilemede hatırlama, internetsiz deneme |
| İnternet sürümü, iki kişi | yerelde 9/9, canlıda 9/9; 5 eşzamanlı kaydın 5'i durdu |

Dikkat: düzeltme sonrası sayılar, düzeltilen sayfaların kendisinde ölçüldü. **Son düzeltmelerden sonra yepyeni sayfayla bağımsız üçüncü tur yapılmadı** (isteğe bağlı görev olarak kaldı; yalnız birkaç gerçek linkle deneme oldu).

### Hiç denenmeyenler
- Gerçek telefon (hep masaüstünde telefon boyutu).
- Gerçek Safari. Bir denetçi yalnız kısa bir WebKit 26 geçişi yaptı: açılış, fotoğraflı ekleme, .glb ekleme, yenileme (denet2.json). Müzik ve ortak kayıt yalnız Chrome'da.
- (Denendi, bir kez) Kendi .glb'si olan gerçek mağaza sayfası: bir Samsung TV linki 3D modeliyle geldi, 24,4 sn sürdü (denet2.json).
- Müziğin kulakla duyulması; testler sessizdi.
- Windows/Linux'ta yerel kurulum; projenin başka makinede klonlanıp çalıştırılması.
- `kendi.mjs` ve `kapali.mjs`'in link yenilemesinden sonra yeniden koşulduğuna dair kayıt yok.

## 8. Hatalar ve dersler
Teknik
- `"İ".lower()` iki karakter olur, konumlar kayar, ölçüler kaybolur → uzunluk koruyan `_KUC`/`duz` (link.py). Türkçe metinde `.lower()` kullanma.
- Kısa kök regex'leri kelime içine girer ("nis" ⊂ "genişlik") → kelime sınırı.
- Kod satırları çok uzun ve yoğun: araya konan `//` satırın kalanını yutar. İki kez oldu (`yuvarlak` ataması, `esyaKoy`). Satır içinde `/* */` kullan, sonra `node --check`.
- Yerel sahte depo ETag hatasını göstermedi, canlı gösterdi → yayından sonra canlı adreste iki kişilik deneme şart.
- IndexedDB `put` "oldu" der, işlem sonunda geri alınabilir → işlem bitişini bekle (`vtIs`).
- Playwright `fill` panel yeniden çizilirken yazıyı kaybeder (yalnız test); tıkla + yaz.
- Test betiğinde göreli yol boş link gönderdi → mutlak yol.
- `yayinla.py` değişikliği dosya tarihinden anlar (`yeni`). Git klonunda tarihler karışır; ilk yayından önce `yayin/public`'i silip baştan üretmek güvenli olur.

Süreç
- 16 GB bellekte aynı anda iki Blender ya da Blender + birkaç tarayıcı açma: ev sahibinin Chrome'unu çökertti.
- Açık yerel sunucu düzenlenen `gezinti/` klasörünü sunar: yarım değişiklik kullanıcıya görünür. Ya işi bitir ya "yenileme" de. `sunucu.py`/`link.py` değişince sunucuyu yeniden başlat.
- Mağazalara istek: sırayla, ≥4 sn arayla, reddedilince tekrar yok, mümkünse kayıtlı sayfayla. Bir denetçinin kabuk hatası 2 dakikada 12 mağazaya 401 istek attı; bir başka test ev ağındaki iki adrese birer bağlantı denedi. İkisi de ev sahibine söylendi.
- Kendi yazdığın örneklerdeki başarı gerçek başarı değildir; görülmemiş sayfayla ölç.

# Bölüm 3: kapılar ve fotoğraftan döşeme (27 Aralık akşamı)

- İstek: "kapılarda bu tarz CNC desenler ve farklı renkler var, panelden seçebilmek istiyorum"; resimden kapı eklenebilsin, canlıda da çalışsın. Yapıldı.
- İstek: "Pinterest'ten bir fotoğraf atayım, yerler, fayanslar bu olsun demek istiyorum". Yapıldı ("Fotoğraftan döşe").
- Claude anahtarını ev sahibi verdi; yalnız Vercel ortam değişkeninde durur, hiçbir dosyada yok.
- Karar: Pinterest linki okunmaz. robots.txt sıradan okuyuculara kapalı ("Disallow: /"), engel aşılmaz; resim kaydedilip atılır.
- Karar: sitede şifre olmadığı için kapı ve döşeme okuması birlikte günde 40 ile sınırlı.
- Ders: parkede tahtayı aynalayarak uzatmak kaleydoskop gibi durdu → parçalar birbirine eritilir. Büyük mermer plakayı dikişsiz doku yapmak ek yerlerini bulandırdı → tek büyük karo sayılır.

# Bölüm 9: linkten gerçek 3D model, Tripo (29 Aralık akşamı)

- İstek: armut koltuk linki (2'li velvet puf koltuk + ayak pufu) yapıştırıldı, sistem "İkili koltuk" çıkardı: "çıkardığı model birebir modellemeli". Sonra: "tripo ekle, fal key'i vereceğim, gerekli yerlerde kullan".
- Yapıldı: "Görünümü" altında "Gerçek 3D (Tripo)". Seçili fotoğraf fal.ai Tripo h3.1'e gider (40 bin yüz, 2048 doku, PBR), model ~1,5 dk'da gelir, odaya o konur. Yeni tür "Armut koltuk" (armut, bean bag, playstation koltuğu, tembel koltuk); "2'li" yazsa da ikili kanepe sayılmaz.
- Karar: anahtar yalnız sunucuda (canlıda Vercel `FAL_KEY`, burada `~/.fal_key`), istek yalnız aynı siteden, günde en çok 20 model. Fotoğraf sayfadan JPEG olarak gider: mağazanın sunucusundan çekmeyi denediğimizde Tripo "downstream error" verdi.
- Karar: model eşit büyütülür (biçimi bozulmasın); ölçek sayfada yazan ölçülerden. Biri elle değiştirilince ötekiler oranla değişir, model yeniden yapılmaz.
- Giriş-koridor zeminindeki yatay ton çizgisi: ışık haritaları sınırda aynıydı; çizgi iki odanın ayrı yansıma küpünden geliyordu. Giriş ile koridor artık tek küp paylaşıyor, pişirme gerekmedi.

# Bölüm 8: ışık, lamba, priz (29 Aralık akşamı)

- İstekler: "ışıklardan dolayı parkeler farklı gözüküyor"; "ışık açma kapatma olsun, prizde değil direkt lambaya tıklayınca"; "evdeki avizeleri kaldır, sadece lambalar kalsın"; "prizleri düzelt, daha detaylı ve iyi gözüksün, piyasada bilinen modelleri, renkleri ekle"; "ahşaplar yatay çizgisel, boylamasına olmalı"; "pimapen tek parça gibi değil, kasa ve kanat ayrı, pervazlı"; "koridordaki parkeler tek olsun, 2 parça değil".
- Sebep (parke): gündüz pişirmesinde penceresiz giriş, koridor, banyo, tuvalette lambalar yanıktı (lamba lekesi) ve her odanın ışığına ayrı beyaz ayarı yapılıyordu (kapı geçişinde ton farkı). Çözüm: gündüz lambalar sönük, tek beyaz ayarı, yumuşak göz alışması; lamba ışığı ayrı pişip tıklayınca ekleniyor.
- Priz serileri resmi sitelerden (Makel ve Günsan'ın bazı sayfaları bot engelli; Makel PDF fiyat listesi, Günsan e-katalog kullanıldı).

# Bölüm 7: mutfak peteği, sabit cam, gerçekçi pencere profili (29 Aralık)

- İstek: "peteği sola doğru hizala, tam sıfıra sıfır yapma ama balkon kapısına yaklaştır; arasındaki boşluk %75 azalsın." Yapıldı: 17,3 cm → 4,3 cm, vanalar ve borular birlikte kaydı.
- İstek: "balkon kapısının yanındaki pencerede kulp olmayacak." Mutfak penceresi sabit cam, menfez camda.
- İstek: referans pencere görseliyle "pencereler de böyle olacak, şu anki kötü gözüküyor". Kalın gönyeli kademeli profil, üç bölme dıştan dışa eşit, orta kanat önde, kol solda açık gri, menteşe sağda. Balkon kapıları ve mutfak penceresi de aynı profil diliyle.

- İstek: PVC ustasının getirdiği 3 Winhouse numunesi ayrı başlıkta. Eklendi: "Winhouse · ustanın numuneleri": Ceviz, Altın Meşe, Antrasit ahşap dokulu (adlar winhouse.com.tr lamine tablosundan, kod yok, numuneyle eşleştirme tondan tahmin). Numune fotoğrafları repoya konmadı.

# Bölüm 6: balkon kapıları ve kapanan açıklıklar (29 Aralık)

- İstek: "balkon kapısını yarım cam değil de tam cam yap". Sonra canlı sitede ekran görüntüsüyle: "salondaki balkon kapısı ve banyodaki direkt karşıdaki pencere duvar örülecek, onları kaldır, kapat. Banyoda kalan diğer pencere ve tuvaletteki pencerede menfez olacak."
- Yapıldı: balkonlu oda ve mutfak balkon kapısı boydan cam antrasit; mutfaktaki aynı kasalı pencere 0,82 m olduğu için üçe bölünmedi, tek açılır kanat, doğalgaz menfezi camında. Salon balkon kapısı ve banyo kuzey penceresi kapandı; banyo aydınlık penceresi ve tuvalet penceresi kapandı, yerine menfez. Tadilatsız hali eski açıklıkları gösterir.
- Not: yerleştirme kuralları (`ev.json kapi/pencere`) kapanan açıklıkları hâlâ boşluk sayıyor; eşya o duvara konurken çekinebilir.

# Bölüm 5: gerçek marka katalogları (29 Aralık)

- İstek: "kapı renklerini güzel bir katalogdan seçtirmeni istiyorum, gerçek kataloglardaki renk kodları gibi; pencereler için Fıratpen'in katalog renklerinden; aynı şekilde parkeler, fayanslar her şey için gerçekte kullanılan renkler, şekiller, türler."
- Yapıldı: AGT, Çamsan, VitrA, Kalebodur, Çanakkale Seramik, Filli Boya, Marshall, Fıratpen, RAL, Tosya Ahşap. Her seçenek resmi siteden okundu, kaynak `data/katalog_kaynak.json`.
- Karar: repo herkese açık, markaların fotoğrafı/dokusu konmadı. Görünüm serbest lisanslı dokunun o tona ve gerçek ebada getirilmesi. Renk yaklaşık; panelde "gerçek numuneye bakın" yazıyor.
- Bulunamayan: Fıratpen, Filli Boya, Marshall renk kodu (sitelerde yok); RAL'in resmi Türkçe adı; Fıratpen'in sitesinde "22 renk" yazıp 13'ünü göstermesi (görünen 13 + beyaz alındı).

# Bölüm 4: yenileme (27 Aralık gecesi)

- Nişanlısı kendi bilgisayarında bir yenileme yaptırmış ama GitHub'a gönderememiş; elimizde yalnız o işin özeti (MD) vardı. Ev sahibi "kız arkadaşımın dedikleri yapılsın" dedi; bu repoda özetteki gibi yeniden yapıldı.
- İstenenler: vizon meşe laminat (19 × 129 cm, odadan odaya kesintisiz; salon, üç oda, giriş, koridor), 10 × 1,6 cm beyaz düz süpürgelik (üstü hafif eğimli), 12 × 12 cm sade iç bükey kartonpiyer (mutfak dahil), eski kartonpiyer ve perdelik alçıların kalkması, oda eşiklerinde metal çıtanın kalkması, mutfak/banyo/tuvalet kapısında 1 cm açık gümüş çıta, yedi iç kapı beyaz tek panel + mat metal kol, kapı 4 cm.
- Değişmeyenler: banyo/tuvalet/mutfak fayansları, mutfak dolabı ve tezgah, banyo/tuvalet takımları, pencereler ve balkon kapıları, çelik kapı, duvar boyası, petek, kombi, lambalar.
- Ev sahibi: "Gece ışığına gerek yok." Işık yalnız gündüz pişirildi, gece düğmesi gizlendi.
- Karar: eski parçalar silinmedi, "Tadilatsız hali" eski evi göstermeye devam etsin diye. Eski evin duvar ışığı yeni hale göre (fark küçük).
- Karar: kasa eni 5,5 cm. Mutfakta raf ve tezgah kapı açıklığına 5,6 cm; 7 cm'lik pervaz rafa 1,4 cm giriyordu.
- 28 Aralık: birlikte gezdikten sonra örnek fotoğrafla: "pencereleri 3 parça yap, örnek attığım görselin 3'lüsü, ortası açılan". Antrasit, ince köşeli profil, üstte bölme yok, kol kanadın kenarında dikey. Yapıldı (salon iki pencere, üç oda). Banyo ve tuvaletin 43-46 cm'lik pencereleri üçe bölünmedi, tek kanat oldu. Mutfak penceresi balkon kapısıyla tek kasa (balkon kapısına dokunulmayacaktı) ve doğalgaz menfezini taşıyor: değişmedi.
- Parke dokusu katalogda yoktu: Poly Haven'ın serbest lisanslı (CC0) meşe kaplamasından vizon tonda, 19 × 129 cm tahtalarla üretildi ("Vizon meşe 19×129").
