# Oyun içi doğrulama sonuçları

Test tarihi: **3 Aralık 2026**

Hedef: **Minecraft Java 1.21.11**, datapack **94.1**, resource pack **75.0**

Sunucu: resmi `server-1.21.11.jar` (`world_version` 4671, protocol 774,
`online-mode=false`, test oyuncusu `TestBot`)

## Derleme ve statik doğrulama

```
$ python3 tools/build.py
Validation OK: 485 blocks, 483 recipes, 485 advancements
Packaged dist/Macaws_Unified.zip
Packaged dist/Macaws_Unified_ResourcePack.zip
Build complete.

$ python3 tools/validate.py
VALIDATION OK: 1340 functions, 485 registered blocks, 483 recipes, 46 paintings
```

Statik doğrulama ayrıca 1.21.11'in liste tabanlı `location`/`entity`
advancement koşullarını, `condition` alanlı bağımsız predicate dosyalarını ve
`structure_void` içermeyen `minecraft:replaceable` geçersiz kılmasını kontrol
eder.

## Sunucu yükleme testi

`dist/Macaws_Unified.zip`, temiz bir 1.21.11 dünyasının `datapacks` klasörüne
kopyalanarak etkinleştirildi. Sunucu **1953 tarif** ve **2071 advancement**
yükledi; Macaw's paketine ait etiket, predicate, fonksiyon veya advancement
parse hatası oluşmadı. `give/paths/all`, `give/trapdoors/all` ve
`give/paintings/all` fonksiyonları da hatasız çalıştırıldı.

## Varyant yerleştirme testleri

Test fonksiyonları kayıt defterindeki her varyant için `engine/place/load_variant`
çağırır; ardından taşıyıcı blok, `item_display`, `interaction` hitbox ve model
kontrol edilir. Test alanı (100, 0, 100) `forceload` ile yüklü tutulmuştur.

| Aile | Kontrol edilen varyant | Sonuç |
|---|---:|---|
| Paths & Pavings | 2.580 | 0 hata |
| Trapdoors | 2.704 | 0 hata |

Testler `dist/Macaws_Unified.zip` etkinken çalıştırıldı. 26 Paths ve 28
Trapdoors test fonksiyonunun tamamı bitti; sunucu günlüğünde `[Server] FAIL_`
ile başlayan sıfır satır vardır. Tamamlama işaretleri:

```
[11:16:05] CHUNK_PATHS_25_DONE
[11:16:08] CHUNK_TRAPDOORS_27_DONE
```

Son üretimdeki ZIP ile testte kullanılan ZIP'in bütün girdileri CRC düzeyinde
karşılaştırıldı; içerik farkı yoktur.

## Kar ve taşıyıcı testleri

Gerçek oyuncu `block_place` paketleriyle, bakış açısı yerleştirilen taşıyıcıya
doğrultularak yapılan testler:

| Blok | Kar tabakası (`snow`) | Kar bloğu (`snow_block`) |
|---|---|---|
| `oak_planks_path` | PASS | PASS |
| `andesite_basket_weave_paving` | PASS | PASS |
| `andesite_flagstone_slab` | PASS | PASS |
| `andesite_flagstone_stairs` | PASS | PASS |
| `acacia_bamboo_trapdoor` | PASS | PASS |

**10/10 PASS.** Her durumda taşıyıcı blok, display ve hitbox oluştu. İlk
denemelerdeki başarısızlıklar paket hatası değil, test botunun yatay bakıp
ışının taşıyıcıya ulaşmamasıydı; nişan düzeltildiğinde aynı paketlerle bütün
testler geçti.

Ayrıca `structure_void` artık `#minecraft:replaceable` ve
`#macaws_unified:ray_pass` içinde değildir:

```
VOID_NOT_REPLACEABLE
VOID_NOT_RAYPASS
```

## Tablo testleri

- 46 painting variant'ının tamamı `summon minecraft:painting {variant:"..."}`
  ile oluşturulabildi: **46 × PAINTING_VARIANT_OK**.
- `macaws_unified:give/paintings/bonsai` eşyası
  `minecraft:painting/variant="macaws_unified:bonsai"` ve
  `minecraft:item_model="macaws_unified:painting/bonsai"` bileşenleriyle verildi.
- Eşya duvara gerçekten yerleştirildi; oluşan entity'nin variant'ı
  `"macaws_unified:bonsai"` olarak doğrulandı.
- Her tablo için `textures/item/painting/<id>.png`,
  `models/item/painting/<id>.json` ve `items/painting/<id>.json` üretildiği
  statik doğrulamayla kontrol edildi. Görsel istemci bu ortamda
  çalıştırılamadığından ikonların ekran görüntüsü alınmamıştır; doğrulama
  yapısal ve sunucu tarafıdır.

## ZIP paketleme testi

İki arşiv de deflate ZIP olarak `dist/` altında üretildi:

- `Macaws_Unified.zip` — datapack
- `Macaws_Unified_ResourcePack.zip` — resource pack

Datapack ZIP'i doğrudan dünya `datapacks` klasöründen yüklendi. Resource pack
ZIP'i `pack.mcmeta` kök yapısıyla oluşturuldu; 46 tablo ikonu ve item-model
tanımları arşiv içinde doğrulandı.

## Özgün Doors / Fences / Walls genişletmesi

Son build: **526 blok, 524 tarif, 46 tablo, 1.447 fonksiyon**.
`python3 tools/build.py`, `python3 tools/validate.py` ve
`python3 tools/make_inventory.py` başarılı.

- 14 panel kapı × 8 yön/açılma durumu = **112** varyant.
- 12 picket fence × 16 bağlantı maskesi = **192** varyant.
- 15 garden wall × 16 bağlantı maskesi = **240** varyant.
- Son ZIP, Java 1.21.11 test sunucusuna kopyalanıp `/reload` ile yüklendi.
  Üç ailenin tüm **544 varyantında** display, interaction, model ve taşıyıcı
  denetimleri geçti; bu son koşuda `FAIL_` kaydı yok.
- Gerçek oyuncu paketleriyle ahşap kapı, cam kapı, çit ve duvar yerleştirildi:
  `EXP_DOOR_PLACE_PASS` (iki malzeme), `EXP_FENCE_PLACE_PASS`,
  `EXP_WALL_PLACE_PASS`. İlk kapı denemesi yanlış nişan yüzünden başarısızdı;
  düzeltilmiş bakışla geçti.
- Sağ tıklama paketleriyle kapının alt/üst taşıyıcı ve kayıtlı model durumu
  doğrulandı: `EXP_DOOR_OPEN_PASS`, `EXP_DOOR_CLOSE_PASS`. Ara geliştirme
  koşularında görülen variant hataları son iki kontrolde tekrar etmedi.
- Son ZIP üzerinde **2.580 Paths + 2.704 Trapdoors** varyant regresyonu yeniden
  çalıştırıldı: `CHUNK_PATHS_25_DONE`, `CHUNK_TRAPDOORS_27_DONE`,
  `REGRESSION_FINAL_DONE`; `FAIL_` yok.
- Çit/duvar komşu ekleme ve kaldırma, özel drop, display/hitbox temizliği ve
  kapının iki taşıyıcısının kırılma sırasında kaldırılması runtime fonksiyonları
  üzerinden denetlendi: `PASS_CONNECT_fence`, `PASS_CONNECT_wall`,
  `BEHAVIOR_TEST_DONE`; `FAIL_` yok. Tekrar kullanılabilir senaryo
  `tools/tests/` içindedir (yalnızca atıl test dünyasında çalıştırın).
- Son reload’da Macaw namespace parse/function/tag/advancement hatası yok.
  Eski deneysel `test:*` advancement dosyaları son koşudan önce test dünyasından
  kaldırıldı; önceki loglardaki bunlara ait parse hataları pakete ait değildir.

Bu genişletme Macaw’s Doors/Fences modlarının tam varyant portu değildir:
**41 özgün, vanilla dokulu blok** ekler. Grafik istemci çalıştırılmadığı için
texture/model görünümü ekran görüntüsüyle doğrulanmadı. Kar **10/10** ve tablo
**46/46** gerçek yerleştirme/variant sonuçları önceki 1.21.11 baseline testleridir;
son genişletmede bunların görsel/oyuncu-paketi testlerinin tamamı tekrar edilmedi.

## Özgün Bridges / Roofs eklemesi

- **12 köprü döşemesi**: 12 ahşap, alt/üst/çift slab → 36 durum.
- **30 çatı parçası**: 15 malzemede 40 durumlu çatı basamağı ve 3 durumlu saçak
  → 645 durum. Çatı basamakları vanilla basamak model şablonlarını kullanır.
- Son build/statik doğrulama: **568 blok, 566 tarif, 46 tablo, 1.555 fonksiyon**.
  Build, validate, inventory üretimi ve her iki ZIP'in CRC/kaynak eşleşmesi geçti.
- Java 1.21.11 üzerinde `tools/tests/generate_building_checks.py` ile üretilen
  **681 durum** testinde taşıyıcı, model ve interaction denetimleri uygulandı.
  İlk koşu ve son ZIP ile yeniden koşu `BUILDING_ALL_DONE 681` ile tamamlandı;
  `FAIL_BUILDING_` yok.
- Oyuncu `block_place` paketleriyle meşe köprü döşemesi, deepslate tile çatı
  basamağı ve tuğla saçak yerleştirildi: `PLAYER_bridge_PASS`, `PLAYER_roof_PASS`,
  `PLAYER_eave_PASS`. Bunlar tüm malzemelerin oyuncu-paketi testi değildir.
- Üç parça türünde runtime kırma fonksiyonu çağrıldı; taşıyıcı/display/hitbox
  temizliği ve özel eşya düşmesi denetlendi: `BUILDING_BREAK_DONE`, hata yok.
- Önceki kapı/çit/duvar 544 durum testleri yeniden çalıştırıldı. Paths 2.580 ve
  Trapdoors 2.704 durum regresyonları da yeniden çalıştırıldı; `FAIL_` yok.
- Bu koşuda kapı açma/kapama, tüm kar ve tablo oyuncu testleri tekrar edilmedi;
  önceki bölümdeki sonuçlar kendi build'lerine aittir. Grafik istemci ve ekran
  görüntüsü testi yapılmadı. Özel eğimli collision veya otomatik köprü yapımı
  sağlandığı iddia edilmez.

## Kapılara erişim / 1.21.11 metin bağlantısı düzeltmesi

Kullanıcı kapıların görünmediğini bildirdi. İncelemede menülerdeki eski
`clickEvent`/`hoverEvent` biçiminin 1.21.11'de sessizce yok sayıldığı bulundu.
Bu, kullanıcının kurulu kopyasının hangisi olduğunu kanıtlamaz; gerçek bir
menü erişim hatasıdır ve tüm kategori/sayfa/yükleme bağlantılarında düzeltildi.

- Eski alanla gönderilen `LEGACY_EVENT_PROBE`, test istemcisine yalnızca metin
  olarak ulaştı (click event yok).
- Düzeltilmiş kapı menüsü test istemcisinde `click_event.action=run_command`,
  `command=/function macaws_unified:give/doors/...` ve
  `hover_event.action=show_text,value=...` alanlarıyla alındı.
- Yeni `give/doors/give_set` komutu boş envantere 14 ayrı `kind:"door"` eşya
  verdi. `tools/tests/door_set_check.mcfunction`: `DOOR_SET_CHECK_DONE 14`,
  son koşuda `FAIL_DOOR_SET` yok. İlk testte `inventory.*` hotbar yuvalarını
  kapsamıyordu; test `container.*` ile düzeltildi (paket verme hatası değildi).
- Statik doğrulama eski event anahtarlarını artık reddeder. Grafik istemcide
  fareyle tıklama testi yapılmadı; doğrulama sunucu + istemci paket içeriğidir.
- Bu güncelleme içerik eklemez: 568 blok, 566 tarif, 46 tablo; 1.556 fonksiyon.

## Kapsamlı kapı / tuzak kapısı hata ayıklama denetimi

Rapor: [`door-trapdoor-audit.md`](door-trapdoor-audit.md).
Tür başına 183 ayrı kayıt: [`door-audit-results.json`](door-audit-results.json).

- Parametresiz çağrılan bakım makrosu ve eksik owner alanında scratch UUID'nin
  başka bloğa taşınması **düzeltmeden önce sunucuda yeniden üretildi**.
- Kapının ek yarım blok Y ötelemesi kaldırıldı. Dünya/GUI model referansları
  ayrıldı; iki blokluk modelin yüzleri 0..16 explicit UV ile karolandı.
- Eski sağlam entity'ler runtime v2'ye UUID korunarak geçirilir. İki taşıyıcı
  temizliği ve canonical custom item eşlemesi denetlendi.
- Son build: **568 blok, 566 tarif, 46 tablo, 1.558 fonksiyon**.
- 2.816 kapı/trapdoor runtime durum yaşam döngüsü testi geçti.
- Son oyuncu-paketi koşusu **183/183 tür, 0 assertion hatası**; her türde
  yerleştirme, açma, kapama, saldırıyla kırma, yerel tek doğru drop ve yeniden
  yerleştirme test edildi (creative, tür başına bir yön).
- 183 tür için `/reload` ve ayrı bir gerçek Java save/stop/restart sonrasında
  kayıtlı hitbox bağlantısıyla etkileşim kontrolü geçti.
- Paths 2.580, Trapdoors eski süpürmesi 2.704, Fences 192, Walls 240,
  Bridges/Roofs 681 durum regresyonları geçti.
- Hedefli migration, eksik link ve üst hücreye başka blok koyma testleri geçti.
- İki ZIP yeniden üretildi; CRC/kaynak eşleşmesi ve SHA-256 değerleri
  `door-audit-results.json` içinde kayıtlı.

**Paper 1.21.11 testi yapılmadı.** Resmi vanilla Java 1.21.11 çalıştırıldı;
Paper JAR, plugin/survival ortamı ve grafik istemci bulunmadığından bu alanlar
onaylanmadı. Önceki hatalı fixture denemeleri ve dış auth-servisi ağ hatası ana
raporda saklanmadan açıklanmıştır. Redstone, menteşe seçimi ve gerçek ince
collision henüz modlarla birebir eşdeğer değildir.
