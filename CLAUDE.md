# Evimiz 3D: buradan başla

Yeni alınmış gerçek bir evin içinde gezilen, gerçekçi 3D modeli. Ev komple tadilat görecek. Bu simülasyonda fayans, parke, duvar rengi, mutfak ve banyo dolabı, mobilya denenip karar verilecek. Tarayıcıda çalışır.

Projeyi ev sahibi kendi Claude'uyla başlattı (26-27 Aralık 2026). **Sana yazan kişi büyük ihtimalle nişanlısı** ve işi buradan devam ettirecek. Yazılımcı olduğunu varsayma.

## Önce oku
| Dosya | Ne zaman |
|---|---|
| [docs/DURUM.md](docs/DURUM.md) | Her zaman ilk bu: ne bitti, ne açık, repoda ne yok |
| [docs/KONUSMALAR.md](docs/KONUSMALAR.md) | İstekler, kararlar ve nedenleri, denenip bırakılanlar, evin ölçüleri ve malzemeleri |
| [docs/SAYFA.md](docs/SAYFA.md) | `gezinti/` içinde bir şey değiştirmeden önce (kod haritası, düğme/şekil/malzeme ekleme) |
| [docs/INTERNET.md](docs/INTERNET.md) | Linkten eşya, sunucu, internetteki sürüm |
| [OKU.md](OKU.md) | Kullanım kılavuzu ve model/ışık komutları |

## Nasıl konuşulur
- Kısa, sade, gündelik Türkçe. Teknik terim yerine ne göreceğini söyle.
- Kendin karar ver ve ilerle; yalnız gerçekten onun kararı olanı sor (renk, model, neyin kalacağı).
- Denemediğin şeye "çalışıyor" deme. Tahmini tahmin diye söyle.

## Çalıştırmak
```
python3 scripts/sunucu.py gezinti 8130     # sonra tarayıcıda http://localhost:8130
```
Mac'te `Evi Gez.command` dosyasına çift tıklamak da olur. Windows'ta önce `CURLSUZ=1` ortam değişkenini ver (Windows hiç denenmedi).
Sayfanın derleme adımı yok: dosyayı kaydet, sayfayı yenile. Python araçları için: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`.

## Kurallar
1. **Repo herkese açık.** Ev fotoğrafı, açık adres, isim, telefon, e-posta, fatura, sözleşme ve evin canlı sitesinin adresi hiçbir dosyaya, commit'e ya da PR'a yazılmaz. Canlı sitenin şifresi yok: adresi bilen herkes kayıtları silebilir.
2. **Ölçüler fotoğraftan hesaplandı**, 10-12 cm şaşabilir. Sipariş öncesi "metreyle ölç", mutfak ve banyo dolabında "ustası ölçsün" de.
3. Linkten gelen eşyada sayfada yazmayan bilgi tahminle doldurulur ama tahmin olduğu görünür (turuncu). Bunu bozma.
4. Okutmayan mağazanın (Trendyol, Amazon) engeli aşılmaz. Tahmin ve sayfayı yapıştırma yolu var.
5. Değişikliği ayrı dalda yap, PR aç. Canlı siteye yüklemeyi ev sahibi yapar; site onun hesabında.
6. Genel kod ile evin verisi ayrı kalsın (ev: `data/house.json`, `gezinti/data/ev.json`). İleride başka evlere de uyabilir.
7. Kapsam: istenmeyeni ekleme. "İstek yaz" kutusu önerildi, onaylanmadı.

## Tuzaklar
- `scripts/web_isik.py` ışığı `data/isik_ham/` klasöründen kurar, o klasör repoda yok. Işığı pişirmeden çalıştırma; küçük değişiklikte `gezinti/data/ev.json` dosyasını ve kaynağını (`data/magnet.json`, `data/muzik.json`, `data/bakis.json`, `data/esya_isigi.json`) elle düzenle.
- Işığı yeniden pişirmek Blender 5.3 ister; komutlar Mac yollarıyla yazılı. 16 GB bellekte aynı anda iki Blender açma.
- `uygulama.js` satırları çok uzun: araya `//` koyma, satırın kalanını yutar. Değişiklikten sonra `node --check gezinti/uygulama.js`.
- Değişiklikten ÖNCE `gecmisEkle()`, SONRA `kaydet()`; yoksa "Geri al" bozulur.
- Blender'dan gelen parça adları kayıtlı düzenlerin anahtarıdır, değiştirme.
- Türkçe metinde `.lower()` kullanma ("İ" iki karakter olur); `link.py` içindeki `duz` ve `_KUC` var.
- `yayin/public`, `yayin/py/scripts/link.py` ve `gezinti/data/turler.json` üretilir, elle değiştirme. `yayin/py/scripts/uc.py` elle yazılmıştır.
- `gezinti/yerel.js` varsa 8130'daki sayfa canlı ortak listeye yazar ve oradan siler. Denemeyi 8123 portunda yap.
- Ev açılışta yenilenmiş haliyle gelir (`data/yenileme.json`, `scripts/yenileme.py`). Eski parçalar silinmez, "Tadilatsız hali" onları gösterir. Yeni Blender parçasının adı `_Yeni` ile biter; yerine geçtiği eski birim `yenileme.json` `eski` listesine yazılır.
- "Gerçek 3D (Tripo)" her denemede fal.ai'den para harcar (~0,30 $). Testlerde POST'u sahte yanıtla (`page.route`), gerçek üretimi yalnız istendiğinde yap. Anahtar `~/.fal_key` / Vercel `FAL_KEY`: hiçbir dosyaya, loga, commit'e yazma.
- Işık yalnız gündüz pişirilir (`--modlar gunduz`). Pişirmeyi `caffeinate -i` ile çalıştır, yoksa Mac uyuyunca saatler sürer.

## Denemek
`cd test && npm install`, başka pencerede `python3 scripts/sunucu.py gezinti 8123`, sonra `node ui.mjs` (ayrıca `y1 z1 z2 tel dok`). Chrome yolu Mac'e göre yazılı. Resimler `test/cikti/` içine düşer.
