# Son durum (27 Aralık 2026)

## Biten ve çalışan
- **Ev modeli:** giriş, koridor, tuvalet, banyo, mutfak, salon, üç oda. 111 telefon fotoğrafından çıkarıldı. Işık yalnız gündüz (27 Aralık gecesi gece ışığı kaldırıldı, Gündüz/Gece düğmesi gizli).
- **Yenileme (açılışta görünen hal):** salon, üç oda, giriş ve koridorda vizon meşe laminat (tahta 19 × 129 cm, giriş kapısından banyoya doğru, kapılardan kesintisiz); parke olan her yerde 10 cm beyaz düz süpürgelik; salon, odalar, giriş, koridor ve mutfakta 12 × 12 cm sade kartonpiyer; eski kartonpiyer ve perdelik alçılar ile oda eşiklerindeki metal çıtalar yok; mutfak, banyo, tuvalet kapısında 1 cm gümüş parke-fayans çıtası; yedi iç kapı beyaz tek panel, mat krom kol, 5,5 cm kasa; pencereler antrasit, salon ve üç odada üç eşit dikey parça (sol ve sağ sabit, orta kanat açılır, kolu kanadın kenarında), üstteki vasistaslar yok, banyo ve tuvaletin küçük pencereleri tek açılır kanat. Denizlik ve söveler eskisi gibi. Balkon kapıları (balkonlu oda, mutfak) boydan cam, antrasit; mutfaktaki pencere kolsuz sabit cam, camında doğalgaz menfezi; altındaki petek balkon kapısına yaklaştı (boşluk 17,3 → 4,3 cm). Pencere ve balkon kapısı profilleri ev sahibinin referans görseline göre: kasa ve kayıt ~%4 kalın, gönyeli, kademeli; üç bölme dıştan dışa eşit; orta kanat kasanın önünde, kol solda açık gri, menteşe sağda. Salon balkon kapısı ve banyonun kuzey penceresi duvarla kapandı (salonda süpürgelik kesintisiz, banyoda fayans derzi hizalı); banyonun aydınlığa bakan penceresi ve tuvalet penceresi kapandı, yerlerinde 20×20 cm beyaz menfez. (29 Aralık) Işık bu hale göre pişti. "Tadilatsız hali" eski evi gösterir, "Yenilenmiş hali" geri getirir. Ürün markası ve kodu yok, sipariş verilmedi.
- **Gezinti:** yürüme, odaya atlama, üstten bakış, fotoğraf indirme, telefonda dokunarak gezme.
- **Deneme:** 74 malzeme (fayans, parke, boya, dolap, tezgah, kumaş), 63 hazır eşya, 3 hazır mutfak, 1 hazır banyo. Eski dolaplar kaldırılabiliyor.
- **Linkten eşya:** mağaza linki yapıştırılıyor; ad, fotoğraf, ölçü, renk doluyor, eksikler tahminle (turuncu) tamamlanıyor.
- **İç kapılar:** 7 iç kapının modeli (20 CNC desen), rengi, kasası, kolu seçiliyor; açılıp kapanıyor. Fotoğraftan kapı: Claude deseni okuyup çiziyor (canlı sitede açık, anahtar Vercel'de); anahtar yoksa köşeler elle gösterilip fotoğraf kaplanıyor.
- **Fotoğraftan döşeme:** bir oda resminden zemin ve duvar kaplaması alınıp gerçek ölçüsünde eve döşeniyor (fayans, parke, düz doku). Claude yerini, boyunu, derzini, rengini okuyor; sayfa düzleştirip yeniden diziyor. Ölçü tahmindir, ekrandan değişir. Okuma olmazsa dört nokta elle konur. 11 resimle denendi (8 gerçek fotoğraf, 3 kendi evimizden görüntü).
- **Lambalar ve prizler (29 Aralık akşamı):** avizeler kalktı, her odada sade plafonyer; lambaya tıklayınca o oda aydınlanır (ayrı pişirilmiş lamba ışığı); açılışta yalnız penceresiz yerlerin lambası yanık, giriş ile koridor birlikte yanar (aradaki zeminde ışık dikişi olmasın). Gündüz ışığı lambalar sönükken pişti, beyaz ayarı tek: koridordaki lamba lekesi ve oda oda parke ton farkı gitti. Priz ve anahtarlar kodla çiziliyor; 14 gerçek seri (Viko 4, Schneider Electric 3, Legrand 1, Makel 3, Günsan 3), 114 renk, çerçeve biçimi seriye göre.
- **Işık hataları ve kablolar (29 Aralık akşamı, `isik-hata` dalı):** eski dolap kaldırılınca duvarda kalan kara leke gitti (lamba ışığının da eşyasız hali pişirildi; giriş, mutfak, banyo, tuvalet). Lamba kapalıyken penceresiz yerlerdeki kumlu karanlık gitti: `web_isik.py` ışık düşmemiş noktaları boş yer sanıp üstüne kum serpiyordu; artık yüzeyin gerçek alanı biliniyor, hafif ortam ışığı (`DOLGU`) ekleniyor. Bu yerler `data/yenileme.json` `los` listesinde. Salondaki yerde duran kablolar ile açık buat ve balkonlu odadaki kablo ucu yeni halde yok, "Tadilatsız hali"nde duruyor.
- **Gerçek marka katalogları (29 Aralık):** 157 seçenek, marka marka gruplu, ad + kod + ebat görünüyor: AGT 13, Çamsan 14 parke; VitrA 19, Kalebodur 13, Çanakkale Seramik 12 karo; Filli Boya 20, Marshall 20 boya; Fıratpen 14 PVC rengi; Winhouse 3 (ustanın getirdiği numuneler, adlar Winhouse'un lamine tablosundan, ton numune fotoğrafından); RAL 16 ve Tosya Ahşap 16 kapı rengi. Kaynaklar `data/katalog_kaynak.json`. Renkler yaklaşık (çoğu addan tahmin; boyalarda markanın ekran rengi).
- **Gerçek 3D (29 Aralık, `tripo-3d` dalı):** linkten eklerken "Gerçek 3D (Tripo)" seçilirse ürün fotoğrafından fal.ai Tripo ile gerçek model yapılıyor (~0,30 $, ~1,5 dk, günde en çok 20). Armut koltuk / puf / bean bag artık "Armut koltuk" türü (eskiden İkili koltuk sanılıyordu). Giriş-koridor zeminindeki ton çizgisi (iki ayrı yansıma küpü) giderildi.
- **Kombide logolu magnet, arka plan müziği** (TikTok'un resmi oynatıcısı, "Sesi kapat" düğmesiyle).
- **İnternetteki sürüm:** Vercel'de, şifresiz, arama motorlarına kapalı. Kaydedilen "Seçenekler" siteyi açan herkeste ortak.

Ev sahibi modeli gördü: "inanılmaz iyi olmuş".

## Bekleyenler
0. **Yenilemede sorulmadan seçilenler:** parkenin yönü (girişten banyoya), mutfağa da kartonpiyer, kasa eni 5,5 cm (mutfakta raf kapıya 5,6 cm; 7 cm'lik pervaz rafa giriyordu), mutfak/banyo/tuvalet kapısının da beyaz olması, kol tipi (yuvarlak rozetli). Beğenilmezse değişir. Karar bekleyen: pencere ve balkon kapıları beyaz mı olsun, perde için tavana gizli ray mı korniş mi.
1. **Gerçek ölçüler:** salonun ve mutfağın eni boyu, balkonlu odanın boyu, tavan yüksekliği. En yararlı ilk ölçü giriş holünün eni (modelde 1,93 m). Gelince `data/olculer.json` ya da `data/plan_duzeltme.json` içine yazılır, ev yeniden kurulur (OKU.md, "Geliştirici notu").
2. **Balkon fotoğrafları:** üç balkon kapısı var, balkonlar modelde yok.
3. **Neler kalacak:** petek, kombi, kapı, pencere, elektrik tadilatta kalacak mı, konuşulmadı. Simülasyondaki "kaldırılabilir" listesi yalnız bir varsayım.
4. **Stil, bütçe, tarih:** hiç konuşulmadı.
5. **Site şifresi:** ev sahibi "şifre koyma" dedi diye anlaşıldı, şifre yok.

## Hiç denenmeyenler
- Gerçek telefon ve gerçek Safari (yalnız bilgisayarda telefon boyutu, Chrome).
- Windows ve Linux.
- claude.ai/code bulut makinesinde sayfayı açıp ekran görüntüsü almak.

## Bilinen eksikler
- Lamba ışığı yalnız kendi odasının yüzeylerine eklenir; komşu odaya sızan ışık yok. Penceresiz yerler lamba kapalıyken loş; oradaki hafif ortam ışığı gerçek değil, görünsün diye eklendi.
- "Tadilatsız hali"nde eski kartonpiyerde gri lekeler var, mutfağın eski kapı kasası girişten bakınca siyah görünüyor (eski parçaların lamba ışığı pişirilmedi, odanın ortalaması veriliyor; mutfağın lambası sönükken kasa ışık almıyor).
- Priz serilerinin çerçeve biçimi çoğunda resmi sayfada yazmıyor, tahmin (panelde "biçim tahmini").
- Marka katalogu: Fıratpen, Filli Boya ve Marshall sitelerinde renk kodu yok ("kod belirtilmemiş"). RAL adları İngilizce (resmi Türkçe ad bulunamadı). Doku markanın gerçek deseni değil: aynı serbest lisanslı meşe/damar dokusu o tona boyanır. Balıksırtı parkede tahta ölçüsü dokuya göre yaklaşık. Marka ürünlerinin fiyatı ve stokta olup olmadığı bilinmiyor.
- "Tadilatsız hali"nde duvar ve zeminin ışığı yeni hale göre pişti; eski kartonpiyer ve perdeliğin tavana düşen gölgesi yok (fark küçük). Eski kayıtlı seçenekler eski evle açılır.
- Balkon kapılarının altındaki dar parke şeridi aynı parkeyle kaplandı ama tahtaların yönü odayla aynı olmayabilir.
- Kapalı kapıda, eski açık kapının yere ve yan duvara düşen gölgesi duruyor (ışık önceden hesaplanmış). Kapalı kapının içinden yürünüyor.
- Fotoğraftan döşemede tek karodan çoğaltılan desen kendini tekrar eder; resimdeki parlama ya da leke de karoyla birlikte gelir. Pinterest linki açılmaz, resim gerekir.
- Fotoğraf kaplanan kapıda kabartma düzdür, kol da resimdedir.
- Çelik giriş kapısının ve balkon kapılarının modeli değişmiyor.
- Eklenen eşyanın içinden yürünüyor, eşyalar üst üste sürüklenebiliyor.
- Tek duvarı ayrı renge boyamak yok: salon ve odalarda bütün duvarlar tek parça.
- Koyu duvar rengi odanın ışığını gerçekteki gibi karartmıyor (ışık önceden hesaplanmış).
- Linkten gelen eşyanın şekli çoğunlukla benzer modeldir, birebir aynısı değil.

## Repoda olmayanlar
| Ne | Yokken ne olur |
|---|---|
| Evin 111 fotoğrafı ve fotoğraf analizleri (`data/analiz/`) | `karsilastir.py` çalışmaz. Fotoğraflar gerekirse ev sahibinden istenir, repoya konmaz |
| `data/isik_ham/` (879 MB) | Işık değişikliği için yeniden pişirmek gerekir |
| `data/urun_ham/` | Serbest lisanslı (CC0) Poly Haven modelleri, `scripts/urun_indir.py` indirir |
| `data/urun_kayit/*.npy` | Gölge ara dosyaları, `scripts/urun_ekle.py` yeniden üretir. Bunlarsız `urun_katalog.py` çalıştırma |
| `renders/` | `scripts/resim.py` üretir (Blender) |
| `gezinti/yerel.js` | Ortak listenin adresi. Yoksa seçenekler yalnız o tarayıcıda durur, başka her şey çalışır |
| Canlı sitenin adresi ve Vercel yetkisi | Ev sahibinde |

`gezinti/yerel.js` şöyle yazılır (adres ev sahibinden): `document.documentElement.dataset.ortak = 'https://ADRES/';`

## Değişiklik canlı siteye nasıl gider
Dalda değiştir, PR aç. Ev sahibi birleştirip kendi Claude'una "siteye de at" der; o da `scripts/yayinla.py` ve yayın komutunu çalıştırır.
