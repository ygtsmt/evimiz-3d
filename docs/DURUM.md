# Son durum (27 Aralık 2026)

## Biten ve çalışan
- **Ev modeli:** giriş, koridor, tuvalet, banyo, mutfak, salon, üç oda. Bugünkü haliyle, gündüz ve gece ışığıyla. 111 telefon fotoğrafından çıkarıldı.
- **Gezinti:** yürüme, odaya atlama, üstten bakış, fotoğraf indirme, telefonda dokunarak gezme.
- **Deneme:** 74 malzeme (fayans, parke, boya, dolap, tezgah, kumaş), 63 hazır eşya, 3 hazır mutfak, 1 hazır banyo. Eski dolaplar kaldırılabiliyor.
- **Linkten eşya:** mağaza linki yapıştırılıyor; ad, fotoğraf, ölçü, renk doluyor, eksikler tahminle (turuncu) tamamlanıyor.
- **İç kapılar:** 7 iç kapının modeli (20 CNC desen), rengi, kasası, kolu seçiliyor; açılıp kapanıyor. Fotoğraftan kapı: Claude deseni okuyup çiziyor (canlı sitede açık, anahtar Vercel'de); anahtar yoksa köşeler elle gösterilip fotoğraf kaplanıyor.
- **Fotoğraftan döşeme:** bir oda resminden zemin ve duvar kaplaması alınıp gerçek ölçüsünde eve döşeniyor (fayans, parke, düz doku). Claude yerini, boyunu, derzini, rengini okuyor; sayfa düzleştirip yeniden diziyor. Ölçü tahmindir, ekrandan değişir. Okuma olmazsa dört nokta elle konur. 11 resimle denendi (8 gerçek fotoğraf, 3 kendi evimizden görüntü).
- **Kombide logolu magnet, arka plan müziği** (TikTok'un resmi oynatıcısı, "Sesi kapat" düğmesiyle).
- **İnternetteki sürüm:** Vercel'de, şifresiz, arama motorlarına kapalı. Kaydedilen "Seçenekler" siteyi açan herkeste ortak.

Ev sahibi modeli gördü: "inanılmaz iyi olmuş".

## Bekleyenler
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
