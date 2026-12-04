# Uyumluluk ve kapsam

## Hedef sürüm

- Minecraft Java **1.21.11** (9 Aralık 2025)
- Data pack formatı: **94.1** (`min_format`/`max_format`: `[94, 1]`)
- Resource pack formatı: **75.0** (`min_format`/`max_format`: `[75, 0]`)
- Dizin adları: `advancement`, `recipe`, `painting_variant`, `tags/function`, `tags/block`, `items` (tekil/yeni düzen)

Bu değerler resmi `server-1.21.11.jar` içindeki `version.json` (`world_version` 4671, `protocol_version` 774) ve vanilla datapack `pack.mcmeta` metadata'sı ile doğrulanmıştır.

## Paper doğrulama durumu

Hedef Paper **1.21.11** olmakla birlikte bu ortamda Paper JAR bulunmadığından
çalışma testi yapılmadı. Aşağıdaki teknikler ve son kapı/tuzak kapısı yaşam
döngüsü testleri resmi vanilla 1.21.11 üzerinde çalıştırıldı. Bukkit/Paper
plugin event'leri, koruma eklentileri, entity sınırlayıcıları ve survival izinleri
henüz doğrulanmış değildir. Ayrıntılı rapor: `door-trapdoor-audit.md`.

## Uygulanan teknik

Datapack'ler gerçek blok ID'si kaydedemez. Bu nedenle bloklar şu yapıyla taklit edilir:

1. Özel eşya, vanilla bir blok eşyasının (`mushroom_stem`, `petrified_oak_slab`, `oak_stairs`, `oak_trapdoor`) üzerine `minecraft:item_model` ve `minecraft:custom_data` bileşenleri eklenerek üretilir.
2. Yerleştirme, `placed_block` advancement tetikleyicisi ve `match_tool` + `custom_data` predicate'i ile algılanır. 1.21.11'de `location` ve `entity` koşulları `condition` alanlı bir liste kullanır; bağımsız predicate dosyaları da `condition` alanlı loot-condition formatındadır.
3. Oyuncunun bakış ışını, yerleştirilen vanilla bloğu bulur; blok durumuna göre model varyantı seçilir.
4. Vanilla blok, taşıyıcı bir bloğa çevrilir; `item_display` modeli ve `interaction` hitbox'ı oluşturulur.
5. Sol tıklama `player_hurt_entity`, sağ tıklama `player_interacted_with_entity` advancement'ları ile izlenir.
6. Kırma, özel eşyayı düşürür ve entity'leri temizler. 10 saniyelik düşük frekanslı bakım görevi, taşıyıcı bloğu kaybolan display'leri temizler.
7. İnce path/trapdoor taşıyıcıları `structure_void` kullanır. Vanilla 1.21.11 `minecraft:replaceable` etiketinde `structure_void` bulunduğundan, bu etiket 1.21.11 listesinin `structure_void` hariç birebir kopyasıyla geçersiz kılınır. Böylece oyuncular taşıyıcıyı başka bir blokla değiştiremez ve yerleştirme ışını mevcut taşıyıcıların içinden geçmez.

Her-tick döngüsü kullanılmaz. Oyuncu etkileşimleri advancement tabanlıdır; çit/duvar bağlantıları 1 saniyelik, taşıyıcı temizliği 10 saniyelik scheduled function ile yenilenir.

## Aile bazında durum

| Macaw's ailesi | Kaynak durumu | Bu pakette |
|---|---|---|
| Paths and Pavings | MIT, 1.21+ kaynak ağacı | 316 blok, 316 tarif, modeller/texture'lar |
| Trapdoors | MIT, 1.20.2 kaynak ağacı | 169 blok, 167 tarif, modeller/texture'lar |
| Paintings | MIT, 1.19.3 kaynak ağacı | 46 tablo, 46 painting variant |
| Doors | Üst kaynak kullanılmadı; özgün uygulama | 14 panel kapı, 14 tarif, 112 yön/açılma varyantı |
| Fences and Walls | Üst kaynak kullanılmadı; özgün uygulama | 12 çit + 15 duvar, 27 tarif, 432 bağlantı varyantı |
| Bridges | Özgün uygulama; ARR mod kaynağı kullanılmadı | 12 köprü döşemesi, 36 slab durumu |
| Stairs and Balconies | Lisans yok / ARR | Kod/asset kopyalanmadı |
| Windows | Lisans yok / ARR | Kod/asset kopyalanmadı |
| Roofs | Özgün uygulama; mod kaynağı kullanılmadı | 15 çatı basamağı + 15 saçak, 645 durum |
| Furniture | GitHub'da bulunamadı | İncelenmedi / dahil değil |
| Lights and Lamps | GitHub'da bulunamadı | İncelenmedi / dahil değil |

## Bilinen davranış farkları

- Path blokları `structure_void` üzerinde görüntülenir; ince collision veya vanilla path'in basınca çim/toprak dönüşümü yoktur.
- Paving/engraved/flattened bloklar `mushroom_stem` üzerinde görüntülenir; vanilla küp collision'ı kullanılır.
- Slab'ler `petrified_oak_slab`, stairs'ler `oak_stairs` state'leri ile eşleştirilir. Görsel model ile taşıyıcı state aynı yönde döndürülür.
- Trapdoor'larda kapalı durum `petrified_oak_slab` (alt/üst yarım), açık durum `structure_void` kullanır. Hitbox ve taşıyıcı, açma/kapama sırasında güncellenir; redstone/menteşe davranışı yoktur.
- Komşu blok değişiminde stairs/trapdoor modeli yeniden hesaplanmaz.
- Display entity'ler sunucu tarafında entity olduğu için çok sayıda blok, entity sayısını artırır. Aşırı kullanımda performans etkisi olabilir.

## Kaynak paketleme notları

- Trapdoors 1.20.2 kaynağında `crimson_barred_trapdoor` ve `warped_mystic_trapdoor` için blockstate ve texture bulunmasına rağmen model dosyaları eksiktir. Build scripti, aynı stildeki kardeş modellerden bu 6 model dosyasını doğru texture ile yeniden üretir.
- Trapdoors kaynağında `snow_path` yerine Paths kaynağındaki eksik `snow_path` texture'ı için vanilla `minecraft:block/snow` kullanılır.
- Trapdoors `bamboo_bamboo_trapdoor` modelindeki hatalı texture yolu, paketteki `block/bamboo/bamboo_trapdoor` texture'ına düzeltilir.
- Vanilla painting eşyası tek bir genel ikon kullandığı için her tabloya 16×16 envanter ikonu, `item/generated` modeli ve `minecraft:item_model` bileşeni üretilir. İkonlar kaynak PNG'lerden en-boy oranı korunarak nearest-neighbor ile oluşturulur.
- Mod içi `print_*` ara eşyaları pakete eklenmemiştir. Bu eşyaları kullanan tarifler, ilgili vanilla malzemelerle değiştirilmiştir. Cam ve metal trapdoor'lar ise kendi özel eşyalarıyla tarif girdisi olarak korunmuştur.
## Özgün Doors / Fences / Walls

Geometri, blockstate referansları, envanter modelleri, tarifler ve fonksiyonlar `tools/build.py` tarafından sıfırdan üretilir. Yalnızca vanilla texture yolları kullanılır; Doors/Fences mod asset’i veya kodu kopyalanmaz. Resource-pack blockstate dosyaları model eşlemelerini belgeler; gerçek custom blok kaydı oluşturmaz, çalışma anında modeller `item_display` ile seçilir.

- Kapılar iki blokluk boş alanı denetler, dört yön ve açık/kapalı durum içerir. Alt/üst taşıyıcı ve iki blok yüksekliğinde interaction birlikte yönetilir; kırma tek özel eşya düşürür. Kapalı collision tam küptür; açık panelde collision, çift kapı/menteşe seçimi, waterlogging ve redstone yoktur. Demir kapı da elle açılır.
- Çit/duvarlar kendi malzemelerinin görünür vanilla taşıyıcısını kullanır; özgün geometri taşıyıcıya eklenir, global vanilla modeller değiştirilmez. Dört yatay yönde 16 model maskesi bulunur. Çitler `#minecraft:fences` ve `#minecraft:fence_gates`, duvarlar `#minecraft:walls` komşularını izler. Tam küplere vanilla taşıyıcı bağlantısı ile özel ek geometrinin bağlantısı farklı olabilir.
- Tarifler vanilla girdiler kullanır ve aynı girdili vanilla tariflerle çakışabilir; tarif kitabından özel çıktıyı seçin.

## Özgün Bridges / Roofs

- Köprü döşemesi bir hücrelik modüler, kirişli ahşap slab’dır. 12 ahşap türü,
  alt/üst/çift durumları ve vanilla slab collision kullanılır. Korkuluklar mevcut
  Fences koleksiyonundan ayrıca yerleştirilir; otomatik yapı veya çok hücreli
  kaplama/taşıyıcı oluşturulmaz.
- Çatı basamakları 15 malzemede vanilla `stairs`, `inner_stairs`, `outer_stairs`
  model şablonlarını vanilla texture referanslarıyla kullanır. Dört yön, iki yarı
  ve beş köşe şekli (40 durum) desteklenir. Bunlar özel eğimli mesh değil,
  basamaklı çatı parçalarıdır. Aynı malzemelerde slab saçaklar bulunur.
- Slab taşıyıcısı `petrified_oak_slab`, basamak taşıyıcısı `oak_stairs` olduğundan
  resource pack hem görünüm hem yerleştirme için gereklidir. Taşıyıcı kenarları
  yer yer görülebilir. Su tutma desteklenmez; komşu değişiminden sonra basamak
  modelinin otomatik güncellenmesi yoktur.
- Geometri/registry/tarif/yerleştirme üretimi projeye aittir; Bridges/Roofs mod
  kodu, modeli veya texture’ı alınmamıştır. Tam mod varyant portu değildir.

## Kapı/trapdoor runtime v2

Parametresiz wrapper ile makro gövdesi ayrıldı; taşıyıcı bakımında eksik alt/üst
parça ve sahipsiz hitbox temizliği tekrar çalışır. Scratch UUID'ler her işlem
başında silinir. 14 kapının dünya model referansları GUI modelinden ayrıdır;
Y ötelemesi 0, dünya ölçeği 1, iki hücre yüksekliği 2'dir. Kapı yüzleri explicit
0..16 UV kullanır. Sağlam eski entity'ler bakımda runtime_version=2 verisine
geçer; eski yön model adları alias olarak kalır. Bu değişiklik redstone veya
gerçek ince kapı collision'ı eklemez.
