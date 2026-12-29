# Sayfa kod haritası (`gezinti/`)

Kısa notlar İngilizce ve Türkçe karışıktır. Satır numaraları 27 Aralık 2026 içindir, ada göre ara. Ortak listenin adresi artık `index.html` içinde değil, repoda olmayan `gezinti/yerel.js` dosyasındadır; aşağıda "data-ortak" geçen yerleri buna göre oku.


Source: read in full on 2026-12-27: `gezinti/index.html, uygulama.js (634 lines, 121 KB), kalip.js (118), urunfoto.js (46), muzik.js (26), ortak.js (16), stil.css (39)`, all `gezinti/data/*.json`, the glb JSON header, `yayin/api/*`, `scripts/sunucu.py, yayinla.py, web_isik.py, turler.py, urun_katalog.py`, parts of `web_aktar.py`, `yedek/test/*`.
Line numbers = `gezinti/uygulama.js` as of 27 Dec 13:56 unless another file is named. They shift with every edit: search by name.

Marks: **** seen in code/data (default). **** computed by me from files. **** only from the earlier conversation's notes, not re-run. **[untested]** my suggestion, never run in a browser.

All five js files pass `node --check`. The published copy `yayin/public/*.js, stil.css, ev/katalog/malzeme/turler.json` is byte-identical to `gezinti/`; only index.html differs (see flags). I did not look at the live site.

---
## 0. One-paragraph picture

Plain ES modules, no framework, no bundler, no build. One HTML page, one canvas, one side panel (`#panel`) whose content is rebuilt from scratch on each click by `panel(title, [nodes])`. three.js r180 is vendored in `gezinti/lib/`. The house itself is ONE baked GLB (222 units / 637 meshes / ~749k triangles) lit only by baked lightmaps. Added furniture is separate GLBs or code-drawn shapes lit by a per-room reflection probe. Everything a person changes is a small JSON ("durum") kept in localStorage, and can be pushed to a shared list on the server.

Units: metres. Plan/Blender coords `(x, y, z up)`; three = `(x, z, -y)`; helper `B(x,y,z)` (L21). **All saved data and ev.json use plan coords; `-position.z` is plan y.** +x is called Dogu (E), +y Kuzey (N) in unit names (real compass not confirmed). Angles `a` in saved items = three `rotation.y` in radians. `olcu` = `[en w, derinlik d, yukseklik h]`; `userData.b` is a Vector3 `(w, h, d)` - different order, easy to trip on.


### Fotoğraftan döşeme (27 Aralık akşamı eklendi, aşağıdaki haritada yok)
- `doseme.js`: `duzlestir` (işaretli dörtgen -> düz resim), `isikDuzle` (fotoğrafın kendi ışığını alır), `olcek` + `dizle` (karoları yeniden dizer, derz ve normal resmi çizer), `dosemeKur()` -> `DOS` (kayıtlar ve ekran dokuları).
- Kayıt (resim + `tip karo|parke|doku`, `nx, ny`, ayar `a`) IndexedDB `ev3d-doku` içindedir. Yüzey kaydı yalnız kimlik ve ayarı taşır: `S.durum.yuzey[...] = {id:'k:<id>', d:'k:<id>|en|boy|derz|derz rengi|dizilis|desenli|acik|sicak', w, h, ...}`. `yol()` ve `doku()` `k:` ile başlayanı `DOS`a sorar. Ortak kayıtta resimler `d.dokuDes` ile gider.
- `dosemepanel.js`: `foto` -> `oku` (`api/doseme`) -> `bulunan` -> `bitir` -> `ayar`; elle yol `isaret`. Zemin ve duvar paneline `parca()` ekler. `uygulama.js` içinde `DOS`, `dosP()`.
- `dikKay(o)`: banyo ve mutfakta alt duvar, bordür, üst duvar ayrı parçadır; yeni kaplama yerden tavana tek sıra gitsin diye kaydırılır (katalogdaki fayanslar için de).

### Lambalar ve prizler (29 Aralık akşamı)
- Lamba: `S.lamba[oda]` (oturumluk). `yama()` iki uniform ekler: `lmL` (oda lamba haritası, `ev.json isik.lamba[oda_y|oda_e]`) ve `lmLk`; `lambaUygula(o)` yalnız o yüzeyin odasının lambası açıksa doldurur. Lambaya (tur `isik`) tıklama `lambaDegis(oda)`. Pozlama `pz.lamba` (lamba açıkken). Lamba camı `isima` ile parlar.
- Priz: `priz.js` `prizKur()` -> `PRIZ`; yer `ev.json prizler`, seri `katalog.json priz`. Parçalar `S.yuzey` içinde (tur `priz`, ışık haritası arkasındaki duvarınki). Kayıt `durum.priz {s, r}`, `durum.prizTek {ad: {s, r}}`. Panel `prizPanel(ad)`.
- Yeni doğrama birimlerinde (`..._Yeni`) dokulu renk `rot: 0` ile uygulanır: profiller boyuna sürülü, damar profil boyunca.

### Marka katalogları (29 Aralık)
- `katalog.json` `malzeme` içinde `marka` alanlı girdiler: `{id, ad, grup, sinif, marka, kod, alt (panelde adın altındaki satır), yaklasik, c, r, d?, n?, w?, h?, rot?}`. Kaynak `data/katalog_kaynak.json`, üreten `scripts/katalog_marka.py`; `scripts/katalog.py` bunları silmez.
- Yeni sınıflar: `dograma` (pencere ve balkon kapısı çerçevesine tıklayınca, `yuzeyPanel` `ek`), `kapi` (kapı paneli "Katalog renkleri" ve eski kapıyı boyarken).
- `yuzeyPanel`: önce marka grupları, sonra eski seçenekler "Genel · ..."; son marka grubunun altında yaklaşık renk uyarısı (`KATNOT`). Kart `title` ve `small` ile kod/ebat gösterir.

### Yenileme (27 Aralık gecesi eklendi, aşağıdaki haritada yok)
- Veri: `ev.json` `yenileme = {yeni: [birim], eski: [birim], yuzey: {anahtar: tarif}, kapi: {Oda1: {...}}}` (`scripts/web_isik.py`, kaynak `data/yenileme.json` + `data/yenileme_birim.json`). Geometri `scripts/yenileme.py`; yeni birimlerin adı `_Yeni` ile biter.
- Durum: `S.durum.yeni = 1` yenilenmiş hal. `topla()` bunu `yeni: 1` diye yazar; işaretsiz eski kayıtlar ve "Tadilatsız hali" (`{}`) eski evi gösterir. Açılışta kayıt yoksa `yeniHal()` kurulur (parke tabanı + yedi kapı).
- `tadGor(b)`: yeni birim yalnız yenide, eski birim yalnız eskide görünür (`gizle` ve `tadilatKur` buna bakar; kullanıcının kaldırdıkları `gizli`de ayrıca durur).
- `taban(o)`: yenide parke kullanıcı seçimi değil tabandır: `uygula(o, null)` ("İlk haline döndür") parkeye döner, `S.durum.yuzey` yalnız kullanıcının seçimlerini tutar.
- Zemin "Bu oda": odanın bütün zemin parçaları (kapı altındaki `Zemin_<oda>_Esik_..._Yeni` parke parçaları dahil).
- Işık: eski birimler `<oda>_t` haritasında, yeni hal ışığında pişer (pişerken yeniler saklanır). Gece ışığı yok: `ev.json isik.gece` yoksa `#gun` gizlenir, `isikDegis('gece')` bir şey yapmaz.
- Kapı kasası/pervaz eni: `ev.json kapilar[id].p` (m, `scripts/kapilar.py`, `data/yenileme.json kapi_pervaz`); yoksa 7 cm.

### Kapılar (27 Aralık akşamı eklendi, aşağıdaki haritada yok)
- `kapi.js`: `MODEL` hazır desenler (mm, x menteseden kilide, y yukarıdan aşağı), `kapiKur()` -> `KAPI`. Eski `Kapi_X_Kanat` ve `Kapi_X_Kasa` gizlenir, yerine kod kapı çizer. Desen bir yükseklik resmine, oradan normal ve gölge resmine çevrilir. Işık eski kapının ışık resminden okunup küçük bir ışık resmine yazılır (`isikYaz`).
- `kapipanel.js`: panel ve "Fotoğraftan kapı". `kapifoto.js`: fotoğrafı küçültür, `api/kapi` sonucunu düzleştirip desene çevirir (`desenYap`), elle yolda fotoğrafı düzleştirir (`duzlestir`).
- Kayıt: `S.durum.kapi = {Oda1: {m: model, r: renk, kr: kasa rengi, kt: kol tipi, kc: kol rengi, a: 1 kapalı}}`; fotoğraftan gelen desenler kayıtta `kapiDes`, cihazda `localStorage['ev3d-kapilar']`.
- `uygulama.js` içinde: `KAPI`, `kapiP()`, `kapiBak(id)` (kapının önüne geçer). Yeni kapının parçaları `S.yuzey` içindedir, `asil` adları `kapi_yeni`.

---
## 1. Files

| file | job |
|---|---|
| `index.html` | shell: `#c` canvas, `#yukle` loading screen, `#ust` header (`#odalar` room buttons filled by JS; `#gun` day/night, `#ustten` top view, `#foto`), `#panel` side panel, `#alt` bottom row (`#esya`, `#secenek`, `#geri`, `#ses`), `#ipucu` hint, `#olcu` (unused leftover), `#joy` joystick. importmap for `three` and `three/addons/` |
| `uygulama.js` | everything: loading, light, walking, picking, panels, furniture, saving |
| `kalip.js` | 19 code-drawn furniture shapes (`CIZ`), their changeable parts (`PARCA`), `kalipKur()`, soft floor shadow `golgeDoku()` |
| `urunfoto.js` | product-photo analysis in the browser: plain background? where is the product? front-on? round/oval/arched? colour? line drawing? `incele, kirp, ortRenk, hexLab, fark, hex, carpan` |
| `muzik.js` | background music through TikTok's official embedded player; `muzikKur(m, button)` |
| `ortak.js` | client for the shared saved options; `ortakKur(base)` -> `{liste, kaydet, sil, ac}` |
| `stil.css` | all styles; colour tokens in `:root` (`--bg --cz --yz --so --vr` = background, line, text, soft text, accent #e3a45b) |
| `lib/` | three r180 core+module, `addons/`. Only `GLTFLoader` (+ `BufferGeometryUtils`) and, for thumbnails, `RoomEnvironment` are used. OrbitControls, postprocessing, shaders, KTX2, DRACO, meshopt, SimplexNoise are present but NOT imported |

Data (`gezinti/data/`, 157 MB for whole `gezinti/`):
- `ev.glb` 35.7 MB: house. Node `extras` = `{birim, oda, tur, lm}`. No images inside.
- `ev.json` (one line): see section 2.
- `malzeme.json`: 216 recipes for the EXISTING house materials (name -> recipe).
- `katalog.json`: `malzeme` 74 choices to try, `urun` 63 ready items (4 of them sets), `sabit` 16 fixed part materials.
- `turler.json`: 58 product types for link adding (generated by `scripts/turler.py`).
- `isik/` 52 lightmaps (79 MB): 26 per mode; per mode 16 at 2048, 9 at 1024, 1 at 512 px.
- `kat/` catalogue textures, `tex/` house textures, `urun/` item glb + `<id>.webp` thumbnail + `<id>_ao.webp` + `<id>_g.webp` (floor shadow), `sus/` one magnet picture, `gok.jpg` day sky.

Recipe fields (malzeme.json / katalog malzeme / saved choices): `c` colour, `r` roughness, `m` metalness, `cc` clearcoat, `d` colour texture, `n` normal, `rm` roughness texture, `w,h` real size of one texture repeat in metres, `rot` degrees, `off`, `ns` normal strength, `sh` sheen (velvet), `e` glows, `glass`, `tul` (sheer curtain), `ayna` (here: mirrored repeat, not mirror). Catalogue adds `id, ad, grup, sinif[]`. Path rule `yol()` L68: with `/` -> `data/...`, without -> `data/tex/...`.
Classes (`sinif`) and counts: duvar 21, kumas 19, dolap 18, zemin 14, boya 9, tezgah 7, hali 6, ayak 4.

---
## 2. ev.json keys (house description the page depends on)

- `odalar{id: {ad, p, h, m, g, pz, ek}}` ids: hol, koridor, wc, banyo, mutfak, salon, oda1 (Balkonlu oda), oda2 (Orta oda), oda3 (Giris odasi). `p` polygon, `h` ceiling, `m` middle (probe position), `g` = arrival view `[x, y, yawDeg clockwise from +y, pitchRad (default -.08)]`, `pz` exposure per mode, `ek` brightness factor for added items per mode.
- `yuru` walkable polygons `[outer, ...holes]` (1 polygon, 1 ring); `engel` 30 rectangles `{b: unit, k:[x0,y0,x1,y1]}`.
- `pencere` 9 `{o room, c centre, w, s sill}`; `kapi` 11 `{c, w}`.
- `sokul{room: {unit: area}}` old fixtures that renovation will remove (24 in kitchen, 15 bath, 7 wc, 3 hall, few elsewhere).
- `isik{mode: {key: {f file, k scale}}}`; `poz{mode}` (both 1.0); `merkez` top-view centre; `baslangic` "hol"; `magnet[]`; `muzik{tiktok, ad}`.

It is written by `scripts/web_isik.py`, which rebuilds it from `data/isik_ham/*.npy` (879 MB). **If that folder is missing (likely on the partner's machine), running web_isik.py writes `isik: {}` and the house loses its light** [read: `fs = glob(isik_ham)`, `isik = {}`]. For small changes edit `gezinti/data/ev.json` by hand AND the source (`data/bakis.json` for `g`/`poz`, `data/esya_isigi.json` for `ek`, `data/magnet.json`, `data/muzik.json`).

---
## 3. Code map of uygulama.js

### 3a. Head: renderer, state, materials (1-68)
| lines | names | meaning |
|---|---|---|
| 8 | `$`, `D`, `V3` | querySelector, `'data/'`, Vector3 |
| 10 | `AYAR WEB ORT ISIK` | flags, section 5 |
| 11 | `json(u)` | fetch without cache |
| 12-17 | `cv`, `R` | canvas, WebGLRenderer; friendly message if WebGL is off. pixelRatio max 2, AgX tone mapping, soft shadows, `preserveDrawingBuffer` |
| 18-21 | `sahne kam maxA TL B` | scene, camera (near .03, far 80, YXZ), anisotropy, texture loader, coord helper |
| 23 | `S` | THE state object (below) |
| 24-29 | `dok doku dokuM` | texture cache; texture with real-size repeat matrix |
| 31-39 | `yama(m)` | shader patch for house surfaces: probe gives reflections only (its diffuse is removed), reflections dimmed where the lightmap is dark (`kis`) |
| 41-47 | `pullu()` | hammered-glass normal map made in code |
| 49-52 | `yamaE(m,k)` | shader patch for added items: probe diffuse x `k` |
| 53-67 | `malzeme(ad, tanim, esya)` | recipe -> three material. `esya` true = item (no `yama`) |
| 68 | `yol` | path rule |

`S` fields: `mal` malzeme.json, `ev`, `kat` catalogue (own items get pushed into `S.kat.urun` at runtime), `birim{name:{oda,tur,ag:[meshes],ad}}` units, `yuzey[]` all house meshes, `isik` 'gunduz'|'gece', `lm{mode:{key:{t,k}}}` lightmaps, `prob{room: envMap}`, `probH` targets to dispose, `secili` selected item, `yz` last touched surface point (phone camera shift), `gecmis[]` undo, `durum{yuzey:{anahtar:recipe}, gizli:[unit]}` (`durum.esya` is declared but never used: items live in `esyaG.children`), `eksik[]` items that could not load (kept so they are not lost), `vtHata` own-item store failed, `pozOda` room used for exposure, `yuru`, `kok` house root, `gok` sky, `magnet`.

House mesh `userData`: `b` (unit extras), `asil` original material name, **`anahtar` = `birim|material`** (the saved key).
Item group `userData`: `id, u` catalogue entry, `b` size, `pm{part: recipe}`, `z` height set by hand, `zs` current height, `el` turned by hand, `oda`, `g` shadow plane, `lamba` point light, `ip`/`t0` temporary. Item mesh: `par` part name.
`rk`/`boya()` (tint a whole ready-textured item) still loads/saves but no button sets it any more.

### 3b. Loading, light, mirror (70-168)
| lines | names | meaning |
|---|---|---|
| 71 | `yuz(p)` | loading bar percent |
| 73-78 | `modelCoz` | decodes compact `ev.bin` (web) back to glb. Pair of `model()` in `scripts/yayinla.py`: change both together |
| 80 | `inatla(f,n)` | retry with growing wait |
| 81-84 | `glbGz` | fetch + progress + gunzip + parse |
| 85-103 | `basla()` | start-up, section 4 |
| 106-120 | `logoMal magnetKur` | the decorative magnet on the boiler |
| 121 | `bul(o)` | climbs to the parent that has `birim` |
| 123-126 | `isikYukle(mode)` | loads that mode's 26 lightmaps once |
| 128 | `bosMu(oda)` | more than half (by area) of the old fixtures removed? |
| 129 | `isikSec(L,b)` | normal or `_b` (emptied room) lightmap |
| 132 | `bosDenetle` | re-checks after hide/show (60 ms delay) |
| 133-137 | `isikUygula` | puts lightmaps, glow, sky, exposure |
| 138 | `isikDegis(m)` | switch day/night, frees the other mode's GPU textures |
| 142-149 | `probKur` | renders a 256 px cube per room (added items hidden), sets envMaps |
| 152-168 | `aynaYap` | real mirrors (second camera; 1024 px, 512 on touch) |

### 3c. Walking (170-211)
`hedefPoz` target exposure; `yaw pit goz(1.62 m) tus hiz joy ustten` state; `icinde` point in polygon; `yurunur(x,y)`; `odaBul` room at point; `odaYakin`; `enYakin` nearest walkable; `git(id)` go to room; `odaMenusu` room buttons; `odaIs` highlight; `dongu` frame loop; `ciz` render (top-view brightness balancing); `boyut` resize + fov + phone shift; `usttenAc` top view.

### 3d. Picking and dragging (213-255)
`ray fare bas tasi`; `isin(e)` aims the ray; L217-218 WebGL context lost/restored; `vur()` nearest hit; `evde`; `asiliMi` hangs on wall?; `duvarVur`/`zeminVur` ray against room outline / floor without passing walls; `tasiBasla`/`tasiYap` drag start / move; `esyaKok` mesh -> item group; pointer listeners 239-251; keys 252-253; wheel 254; joystick 255.

### 3e. Panel, surfaces (257-293)
`panel(title, nodes)`, `kapat()`, `el(tag, props, ...children)` (used everywhere), `TUR`/`TRK`/`guzel()` turn unit names into readable Turkish, `yuzeyPanel(o)` surface panel, `soy` material family (each door's wood counts as one), `hedef(o, kapsam)` which meshes a choice applies to, `uygula(o, recipe|null)`, `gizle(unit, bool)`.

### 3f. Furniture (295-600)
| lines | names | meaning |
|---|---|---|
| 296-298 | `esyaG halka YUMUSAK malBul gl mod` | item group, selection box, groups that do not auto-turn, catalogue lookup, loader, model cache |
| 300-301 | `vt vtIs` | IndexedDB open / one operation |
| 302-308 | `KENDI kok grp aile sablonBul sade kendiUrun kendiYukle kendiListe` | own items: stored record -> catalogue-like entry; load at start; list for panel |
| 310-318 | `glY glbAc yerelModel` | store glb without outside requests, lights stripped; box with photo / rug |
| 319-335 | `kilit resimKucult kendiForm` | block double taps; shrink photo; "Linksiz ekle" form |
| 337-403 | `turBul tahminEt fotodanOlcu linkKutu fotoAl fotolar linkGetir yuvarlakMi secimYap renkUyar renkSec yapistirKutu formTaze sigarMi linkForm` | add from link: call `api/link`, photos via `api/al`, guess missing sizes, form |
| 404-435 | `turAd RENKLI pmBul sekilBul linkKaydet` | type from typed name; product colour -> which parts; save and place / replace copies after a correction |
| 436-441 | `esyaDuzelt kendiSil` | correct / delete own item |
| 442-447 | `modelAl(u)` | code shape, own model or catalogue glb |
| 448 | `dokuBekle` | wait for textures |
| 449-452 | `esyaMal(k,o)` | material of a part: chosen `pm` > entry `pm` > `parca.mal` > `sabit` |
| 453-463 | `esyaKoy(id,x,y,a,s,sessiz)` | THE function that puts an item in the scene. `s` = saved fields, `sessiz` = restore exactly, no select/save |
| 464-469 | `sapka boya esyaIsik` | lamp shade glow; tint; room probe + `ek` for an item |
| 471-483 | `kenarAcik kutuAl petekler demirbas alcak bosluk duvarBos uzunDuvar yari golgeler` | wall helpers: edge without wall, unit box, radiators, fixtures, beams/low ceilings, windows+doors, free wall, half-size when turned, shadows over rugs |
| 485-505 | `ustMu YUMUSAKUST ustOlmaz ustHedef ustBul tezgahYeri duvarYonu ustundeki ustler ustKoy` | standing on tables/counters |
| 506-525 | `koy(k,x,y)` | snapping and height |
| 526-531 | `sec dondur sil kopyala kopyaDurum cm` | select, rotate, remove, copy |
| 532-543 | `kartMal esyaPanel` | item panel |
| 545-548 | `goster` | turn the view to a new item |
| 549-583 | `ekle ekleYer doluMu duvarYeri yerBul` | choose a free place, then `esyaKoy` |
| 584-592 | `esyaGrup`, `#esya.onclick` | "Esya ekle" panel |
| 594-600 | `kucukResim(id)` | thumbnail maker for tools (stops the frame loop: reload after use) |

### 3g. Saving, undo, options (602-634)
`topla()` scene -> JSON; `kaydet()` -> localStorage; `gecmisEkle()` push undo (max 60, memory only); `durumKur(d)` JSON -> scene (undo, open, load all use it); `depo/depoY` local options; `kucuk()` 320x200 jpeg; `urunAl` own items that came with a shared option; `secKart secIzg secEsya secenekler()`; 631-633 bottom/top buttons; 634 starts `basla()`.

---
## 4. Start-up order (`basla`, L85-103)

1. `malzeme.json, ev.json, katalog.json` together (12 %).
2. House: web `ev.bin`, local `ev.glb` (to 62 %).
3. DAY lightmaps, then `gok.jpg` (86 %). Night maps load on the first press of the button.
4. Walk every mesh: find unit, flip V of `uv` and `uv1` (glTF vs three), make material from `malzeme.json`, fill `S.birim`/`S.yuzey`, set `anahtar`, mirrors.
5. `magnetKur` -> `yururKur` -> `odaMenusu` -> `isikUygula` -> `git(baslangic)` -> wait for textures (max 15 s) -> `probKur` (97 %).
6. `kendiYukle` (own items from IndexedDB) MUST come before `durumKur(localStorage.ev3d)`, otherwise saved own items are unknown.
7. Loop starts, loading screen fades, `window.EV` is set, `document.body.dataset.hazir = 1`, then music.
Failure -> "Yuklenemedi: ..." text on the loading screen.

---
## 5. Flags

| name | where from | effect |
|---|---|---|
| `AYAR` | `<html data-...>` | dataset |
| `WEB` | `data-web` attribute, added only by `scripts/yayinla.py` | use `ev.bin` instead of `ev.glb`; different error text |
| `ORT` | `data-ortak="<base url>"` | shared options client. Local index.html points to the LIVE address, published one is `""` (same origin). No attribute -> only local options panel |
| `ISIK` | `WEB` and `(pointer: coarse)` | phones read `data/isik_k/` (max 1024 px) instead of `data/isik/` |

Touch also gives: joystick, smaller mirrors, bigger delete buttons. `innerWidth <= 760` = panel covers the lower half and the view is shifted (`boyut`).
`data/isik_k` and `ev.bin` exist only in `yayin/public` (made by yayinla.py), never in `gezinti/`.

---
## 6. Light

House: `MeshPhysicalMaterial`, `lightMap` on uv1, `lightMapIntensity = k * PI`; no lights in the scene. Lightmap keys `<oda>_y` (yapi: floor, wall, ceiling, beam), `<oda>_e` (esya+kapi), `+_b` (bos: baked again with old fixtures removed). `_b` exists only for hol, banyo, mutfak, wc. When more than half of the old fixtures there are hidden, walls/floors and what remains (radiator, window) switch to `_b`, so no cabinet shadow stays on the wall. Rooms without `_b` keep the old light.
Exposure: AgX x `poz[mode] * odalar[room].pz[mode]`, follows the room you are in with a soft lag (L195), like eyes adapting. Day values differ a lot: hol 1.2, salon 4.66, mutfak 4.99, oda2 11.47. **So the same surface colour can look different room to room, and numbers must be re-made if light is re-baked.** Top view uses one exposure (day 2.2, night 1.6) and `ciz()` temporarily scales dim rooms.
Night: `GECE` dark sky, glass_clear turned black, lamp parts glow (emissive 6), added lamps get a PointLight of intensity 7 (0 by day); at most 6 cast shadows, shadow redrawn only when the item moves.
Added items: no lightmap. Light = room probe (`envMap`) with diffuse x `ek` (1.01-1.43, measured by `scripts/esya_isigi_olc.mjs`) + painted AO (`<id>_ao.webp`) + a flat soft shadow plane (`<id>_g.webp` or `golgeDoku`). They do not cast real shadows and do not show in floor reflections (probes are rendered with items hidden); mirrors do show them.
Changing a wall colour re-renders the probes after 300 ms but NOT the baked bounce light: a dark wall will not darken the room as in reality.
Not saved: day/night mode and camera position. The page always opens in day, in the hall.
The `#gun` button label shows the CURRENT mode, not what a press will do.

GPU memory [calc, RGBA8 + mipmaps]: about 390 MiB per mode at full size if all are used, about 135 MiB with `isik_k`. That is why phones get half size and the other mode is disposed on switching.

---
## 7. Walking and collision

`dongu()` runs every frame, always draws (no draw-on-demand). Speed 1.55 m/s, Shift 3; eye 1.62 m; fov 62 landscape, 78 portrait; wheel zoom 28-85.
Allowed = inside `S.ev.yuru` (rooms shrunk 24 cm + door passages, made with shapely in web_isik.py) and not inside an `engel` rectangle grown by 14 cm. An `engel` stops counting when its unit is removed. If the step is blocked it tries x only, then y only (sliding). If you are standing in a blocked place it moves you to `enYakin`.
**Added furniture does not block walking**: you can walk through a new sofa. No stairs, no crouch, flat floor. Balconies are not in the walkable area: no photos, doors whose `between` contains "balkon"/"disari" are skipped in web_isik.py.

---
## 8. Surfaces: pick, recolour, remove

Tap (<5 px, <500 ms) -> `vur()` raycasts all visible house meshes + items (no BVH, brute force). Item -> select. Outside wall -> close. Otherwise `yuzeyPanel(mesh)`. Tapping window/door glass jumps to its frame.
Choice list by unit type: zemin -> class `zemin`; duvar/kiris -> `duvar`; tavan -> `boya`; everything else -> `dolap`. Plus free colour input.
Scope (`kapsam`, remembered per type in `kapsamSon` until reload), default `oda` for walls, `bu` for the rest:
- `bu`: wall -> only that mesh ("Bu bolum"); floor/ceiling -> that room (labelled "Bu oda"); other -> same material family inside that unit.
- `oda` (walls and fixtures only): all walls+beams of the room (not window reveals), or same family + type in the room.
- `ev`: walls: all rooms of the same kind, wet (mutfak, banyo, wc) or dry; floors: banyo+wc separate from the rest; ceilings: all; others: same family and type everywhere.

**"Bu bolum" is a material zone, not one wall.** In the GLB a dry room has ONE `wall_paint` mesh for all walls; only bath/wc/kitchen are split (upper tile, lower tile, border) [calc from GLB]. So an accent wall (one wall another colour) is NOT possible today. It would need splitting walls in the Blender export, or cutting the mesh by normal/position in the browser (lightmap uv1 is per vertex, so splitting triangles into groups is feasible [untested]).

`uygula(o,t)` stores the whole recipe object, not the id: `S.durum.yuzey["Duvar_salon|wall_paint"] = {...}`. So later catalogue edits do not change old saves, but deleting a texture file breaks them.
`gizle(unit,true)` = "Bunu kaldir": offered for esya/isik units, not for walls, floors, ceilings, beams, doors. Walls cannot be moved or removed anywhere in the app. "eskileri topluca kaldir" (L587) hides all `sokul` units of the room.

---
## 9. Furniture

Catalogue entry (`katalog.json` urun): `id, ad, grup, f` glb path, `olcu`, `parca{part:{ad, sinif, mal}}` changeable parts, `ao` has AO map, `g` shadow plane size, `yuk` hangs at this height, `tavan` hangs from ceiling, `ham` keep the glb's own materials, `not`, `resim`, `takim`. Own items also have `yerel` (stored record), `kalip`, `kgrup`, `bic` code shape, `ustune` stands on a surface, `gomme` sunk into the counter, `ters` mirrored, `golge`, `pm`, `silik` deleted, `eskiS` replaced.
`esyaKoy` scales the model to `olcu`, centres it, front = +z, base y=0.

Saved item: `{id, x, y, a, pm, z, el, rk, t}`; `t` = height of an item that stood on something.

`koy(k,x,y)` in order: set -> fixed place, no more; find room; hanging items and curtains go to the nearest wall; for each wall edge: keep inside, snap if closer than 7 cm, stay in front of radiators, turn the back to the wall (not for groups Masa ve sehpa / Sus / Hali ve perde / Aydinlatma, not if turned by hand `el`); then snap to a neighbour item within 7 cm; then height: `z` by hand, else ceiling, else surface below (`ustBul`), else `yuk`; never above the ceiling. Items may overlap each other when dragged; only the first automatic placement avoids overlaps (`yerBul`, `duvarYeri` score windows, doors, passages, fixtures, radiators, beams).
Stacking: `ustune` types (masalamba, ocak, mikro, lavabocanak, vazo) search the top surface under them (up to 1.35 m, or what the finger points at up to 2.2 m), refuse soft tops (`YUMUSAKUST`), and travel with the table (`ustundeki` during drag, `ustler/ustKoy` for rotate, resize, remove).
Drag: pointerdown on an item selects it at once and starts a drag; moves after 4 px. Keys: Q/E turn 15 deg, Delete/Backspace remove, Esc close (not in OKU.md). Ctrl/Cmd+V of a link anywhere starts link adding.

Ready-made sets ("Hazir takim"): `takim_mutfak1..3`, `takim_banyo1`. `takim = {gizle:[regex of unit names], yer:[x,y,z]}`. Adding one hides matching units, removes another set with the same `gizle[0]`, puts the model at the fixed place. Cannot be dragged, turned or raised; parts can be recoloured. "Kaldir" brings the old units back (`sil`, L528).

Own-item record in IndexedDB: `id 'ben_'+time, ad, tur, kalip, gor ('sablon' similar shape | 'foto' box with photo | 'glb' | 'tripo' real 3D made from the photo; then also `tripoVeri` glb, `tripoU` photo URL, `tripoM` model size), olcu, yuk, renk, renkK (where the colour came from), nere{en,der,yuk: sayfa|link|foto|model|tahmin|sen}, resim, tam, foto (data urls), glb/glbVeri, url, magaza, fiyat, resimler, sekil, yuvarlak, ters, ustune, gomme, pm, aile (first version's id), eski, silik, eskiT`. Correcting an item makes a NEW record and hides the old one so undo and saved options still work; hidden records are erased after 7 days if no local layout or local option mentions them (L307).

---
## 10. Saving

| where | key | content |
|---|---|---|
| localStorage | `ev3d` | current layout `topla()` = `{yuzey, gizli, esya}`; written on every change |
| localStorage | `ev3d-secenek` | local options `[{ad, d, r}]` |
| localStorage | `ev3d-ses` | '1'/'0' music |
| sessionStorage | `ev3d-yenile` | time of last automatic reload after a lost GPU context |
| IndexedDB | db `ev3d-esya` v1, store `e`, key `id` | own items |

All of it is per browser AND per address: `localhost:8130`, `localhost:8123` and the live site each have their own. The partner starts with an empty layout; only options in the shared list travel. **The owner's unsaved current layout exists only in his browser: save it under Secenekler before hand-over if it matters.**

Shared store (`gezinti/ortak.js` <-> `yayin/api/ortak.js`, private Vercel Blob):
- `GET api/ortak` -> `[{id, ad, r, t}]` (client reverses, newest first)
- `GET api/ortak?id=` -> gzip JSON `{d, urunler}`; own items travel inside, glb as base64
- `POST api/ortak` body = `{"ad","r"}` JSON + newline + gzip; returns new list
- `DELETE api/ortak?id=` -> removes from the list, body stays in storage
- Limits: client packs under 4.1 MB (drops edit photo, then glb, if too big), server 4.4 MB, 300 options, name 60 chars, thumbnail under 120k chars.
- Access: no login. Only same-origin browser calls or Origin exactly `http://localhost:8130` (`YEREL`, api/ortak.js L3). **Any other local port or 127.0.0.1 gets refused**; the app then keeps the option locally and says so.
- **Local app on 8130 writes to the LIVE shared list.** Do trials/tests on another port (8123 is the habit), where the shared store is refused by design.
`api/model3d` (POST start, GET ?id= poll; Tripo via fal.ai, key server-side only, 20/day), `api/link` (POST) and `api/al` (GET photo/glb) are relative, served by `scripts/sunucu.py` locally and `yayin/api/*.py` online.

---
## 11. window.EV and test hooks (L102)

`EV = { S, bosMu, yurunur, enYakin, odaBul, git, kam, R, sahne, dongu, isikDegis, durumKur, esyaKoy, uygula, gizle, kucukResim, ekle, sec, topla, yuzeyPanel, koy, esyaG }` + `EV.muzik.durum()`. Ready signal: `document.body.dataset.hazir`.
Useful in the browser console:
- `EV.git('salon')`, `await EV.isikDegis('gece')`
- `await EV.ekle(EV.S.kat.urun.find(u => u.id === 'koltuk3'))`
- `await EV.esyaKoy('masa160', 3.8, 5.6, 0)` (plan x, y, radians)
- `EV.topla()` / `await EV.durumKur(json)`: `durumKur({})` = untouched flat (also overwrites the current layout in localStorage)
- set a material by hand: `EV.uygula(EV.S.yuzey.find(o => o.userData.anahtar === 'Zemin_salon|laminate'), EV.S.kat.malzeme.find(m => m.id === 'm16'))`
Automated tests used `playwright-core` + installed Chrome, flags `--use-angle=metal --enable-gpu --ignore-gpu-blocklist` (Mac), wait for `hazir`, then `page.evaluate("EV....")`; end with `process.exit()` because `close()` can hang. Old samples: `yedek/test/*.mjs` (server on 8123; `kendi.mjs` still clicks "+ Yeni esya ekle", today's label is "+ Linksiz ekle, olcuyu elle yaz"; `oda.sh` has a temp path). The newer, larger test set lived in a temp folder and is not in the project.
State of testing: 60 fps on the development Mac; Chrome only; never tried on a real phone or in Safari.

---
## 12. How to add things

### A button in the bottom row
1. `index.html` `#alt`: `<button id="yeni">Adi</button>`.
2. `uygulama.js` next to L631: `$('#yeni').onclick = () => { sec(null); panel('Baslik', [el('p', { textContent: '...' }), el('div', { className: 'sat' }, el('button', { textContent: 'Yap', onclick: () => { gecmisEkle(); /* degistir */ kaydet(); } }))]); };`
3. Rule: `gecmisEkle()` BEFORE a change, `kaydet()` AFTER.
4. Phone: the row already holds 4 buttons with tightened padding under 480 px (stil.css, `@media (max-width:480px)`); a fifth probably overflows at ~390 px, check it, or put it in the panel / header `.sag` instead.

### A room button
Buttons are generated from `ev.json odalar` in key order; label = `ad`.
- Rename or change the arrival view: edit `ad` / `g` in `gezinti/data/ev.json`, and mirror in `scripts/web_isik.py` `AD` / `data/bakis.json`.
- Extra viewpoint inside an existing room [untested], after L181:
```js
function bakisDugme(ad, x, y, derece, egim = -.08) { $('#odalar').append(el('button', { textContent: ad, onclick: () => { if (ustten) usttenAc(); cv._w = 0; const q = enYakin(x, y) || [x, y]; kam.position.copy(B(...q, goz)); yaw = -derece * Math.PI / 180; pit = egim; kam.rotation.set(pit, yaw, 0); S.pozOda = odaBul(...q); } })); }
```
  call it from `odaMenusu()` (not at top level: `el` is defined later as a const).
- A real new room (e.g. balcony) needs the whole pipeline: plan -> house.json (`outdoor` rooms are skipped) -> Blender build + bake -> web_isik.py (`AD`, door `between` rule) -> `bakis.json`, `esya_isigi.json`. Conditions the page assumes: **every polygon edge exactly horizontal or vertical, corners counter-clockwise in plan coords** (all 9 rooms pass); `h`, `m`, `pz`, `ek` present; ids `salon` and `hol` must exist (hard fallbacks in `ciz`, `ekleYer`, `esyaIsik`, `probKur`, `uygula`, `kucukResim`).

### A built-in (code-drawn) shape
1. `kalip.js` `CIZ`: `ad(g, W, D, H, r) { ... }` in metres, front +z, base y=0. Helpers: `g.kutu(part, w, h, d, x, yBottom, z, radius, bend, grain)`, `g.boru(part, V(from), V(to), r, r2)`, `g.disk`, `g.p(part, geometry, x,y,z, rx,ry,rz)`, `lathe`, `halkaG`, `sekilG`, `kabar`. Part name = material name; free names come from `PARCA`, fixed ones from `katalog.json sabit` (metal, siyahmetal, celik, siyah, plastik, cam, ayna, seramik, ekran, isik, tul...).
2. `kalip.js` `PARCA`: changeable parts, `urun` = parts that take the product's colour, `grup`, `golge` 0-1.
3. `scripts/turler.py`: `t("id","Ad","b:ad",[en,der,yuk cm],"aranan sozler|...",uzun=...,...)`, then `python3 scripts/turler.py` rewrites `gezinti/data/turler.json`. New type now appears in the link form's list.
4. If needed: `YUMUSAKUST` L486 (nothing may stand on it), `sirt` regex L573 (does not need a wall behind), `RENKLI` L406.
Sample that I ran outside the browser, geometry came out exactly 45x35x60 cm:
```js
yansehpa(g, W, D, H) { g.kutu('ahsap', W, .03, D, 0, H - .03, 0, .004, null, 'x'); for (const x of [-1, 1]) g.boru('ayak', V(x * (W / 2 - .04), 0, 0), V(x * (W / 2 - .04), H - .03, 0), .012); },
// PARCA: yansehpa: { parca: { ahsap: O, ayak: A }, urun: ['ahsap'], grup: 'Masa ve sehpa', golge: .35 },
```
All 19 existing shapes also build at their default size. `baslik` is the heaviest (48.6k triangles).
Shapes are reachable only through "add from link / own item", not in the ready list. Putting one in `katalog.json` with `bic` crashes today: `modelAl` L443 reads `u.yerel.sekil` (needs `u.yerel?.sekil`) [read, not run]. And `scripts/urun_katalog.py` rewrites the whole `urun` list from `data/urun_kayit/*.json`, so hand-added entries vanish on its next run.

### A catalogue item / material
Items: `scripts/urunler.py` LISTE -> `urun_ekle.py` (Blender) -> `urun_katalog.py`. OKU.md stops there, but the picture `urun/<id>.webp` comes from a separate tool: `yedek/test/kucuk.mjs <id>` (server on 8123, calls `EV.kucukResim`). Materials: `scripts/katalog.py` (rewrites `malzeme` and `sabit`, keeps `urun`).

### Publish
Page changes need no build for local use: save, reload (server sends no-cache). For the live site: `yayinla.py`, then deploy. Deploy only when the owner says so.

---
## 13. Constraints to respect

1. **Names are an interface.** `birim` and material names from Blender are saved keys and are matched by regex in many places: `anahtar`, `gizli`, `sokul`, `engel.b`, `magnet.birim`, `takim.gizle`, `petekler`, `demirbas`, `alcak`, `ustOlmaz`, `soy`, `usttenAc`, `yuzeyPanel`. Renaming breaks saved options silently. Same for catalogue `id`s.
2. No build step, no npm, no CDN. New library -> file in `lib/`, exact version. three is r180; `yama`, `yamaE`, `logoMal` replace strings inside three's shader chunks, so upgrading three can silently break the light.
3. Browser floor: import maps, `DecompressionStream`, `AbortSignal.timeout`, `inert`, `||=` (my knowledge: about Safari 16.4 / Chrome 113 / Firefox 113; not tested).
4. Performance: 637 meshes / 749k triangles are drawn every frame, mirrors draw the room again. `probKur` = 9 rooms x 6 faces: never call per frame or during a drag. Raycasts are brute force. No new live lights/shadows without checking phones.
5. Phone memory: keep `isik_k`; do not hold both modes on the GPU.
6. `#panel .ic` is replaced on every `panel()` call: keep scroll/focus like `yuzeyPanel`/`linkForm.yen` do. `formTaze` detects the link form by `.dip`, `linkGetir` by the panel title text: changing titles breaks them.
7. Async item loading races: after each `await` compare `kurNo` (and `takNo` for sets).
8. User-visible text: natural Turkish with proper letters, short, no technical words. Escape is automatic because `el()` uses `textContent`; do not use innerHTML with product data.
9. Style: very dense lines (average 190, longest 1444 chars), Turkish ASCII names, 2 spaces, single quotes, arrows, `const a = .., b = ..` chains, Turkish ASCII comments. **Never put a `//` comment in the middle of a line, use `/* */`** (it swallowed code once). Use exact-string edits.
10. Prices, sizes: anything guessed must stay marked orange ("tahmin"); room sizes come from photos, 10-12 cm error possible.
11. Keep house data (`ev.*`, `sokul`, sets) apart from engine code: idea of turning it into a product. Still coupled in code: room ids, `ISLAK`, `TRK` names, the regexes in rule 1.

---
## 14. Found while reading (for whoever writes the final files)

Contradictions
- OKU.md: "`yayin/public` ve `yayin/py` elle degistirilmez", suggesting both are generated. But `yayin/py/scripts/uc.py` is hand-written, exists nowhere else, and both `api/link.py` and `api/al.py` import it. yayinla.py only refreshes `link.py` and `turler.json` there. If `yayin/py` is git-ignored or deleted, link adding online dies. Commit it.
- L593 says thumbnails are made by `scripts/kucuk_resim.mjs`: no such file (it is `yedek/test/kucuk.mjs`). OKU.md does not mention the step.
- OKU.md says options are shared, not that this needs port 8130 exactly. `Evi Gez.command` moves to 8131+ if 8130 is taken by something else, and then sharing is refused.
- `urun_ekle.py` docstring says records go to `data/urun_ham/_kayit/`; the code and urun_katalog.py use `data/urun_kayit/`.

Privacy check before pushing to a repo
- The magnet's picture file name, `data/magnet.json`, `ev.json` and one OKU.md line carry the brand of another project of the owner. Decide: keep the file, but do not explain it in the docs, or rename.
- `scripts/yayinla.py` L53 has a check pattern containing the owner's name and a domain of another project. Absolute home paths also appear in `data/malzeme_ham.json` (texture sources: breaks `web_doku.py` elsewhere until web_aktar.py re-runs), `yedek/journal.jsonl`, `yedek/test/ters.py`.
- `yayin/.vercel` (project link) is ignored only by `yayin/.gitignore`; keep it out. `yayin/ad.txt` holds the hosting project name.
- `ev.json muzik.ad` names a third party's TikTok account (shown as the button's tooltip).

Known gaps / ideas visible from the code
- No accent wall; walls cannot be moved; doors cannot be removed; no collision with added furniture; balconies missing; day/night and camera not saved in options; undo lost on reload; music and link adding need internet.
- `#olcu` element, `S.durum.esya`, `rk/boya` are leftovers.
- Anyone who knows the live address can add and delete shared options.
- Small: drag-end pushes to `S.gecmis` without the 60 limit; a failed night download leaves the button unchanged without a message (press again retries).

Could not confirm: real phone and Safari behaviour; whether the live site equals `yayin/public`; true compass directions; whether a fifth bottom button fits a phone; my two code samples in the page itself.
