# Oyun içi doğrulama sonuçları

Test tarihi: **3 Aralık 2026**  
Hedef: **Minecraft Java 26.3**, datapack **121.0**, resource pack **97.1**  
Sunucu: resmi `server-26.3.jar` (`online-mode=false`, test oyuncusu `TestBot`)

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

## Varyant yerleştirme testleri

Test fonksiyonları kayıt defterindeki her varyant için `engine/place/load_variant`
çağırır; ardından taşıyıcı blok, `item_display`, `interaction` hitbox ve model
kontrol edilir. Test alanı (100, 0, 100) `forceload` ile yüklü tutulmuştur.

| Aile | Kontrol edilen varyant | Sonuç |
|---|---:|---|
| Paths & Pavings | 2.580 | 0 hata |
| Trapdoors | 2.704 | 0 hata |

Aynı testler hem klasör hem de `dist/Macaws_Unified.zip` datapack'i etkinken
çalıştırıldı. ZIP ile yapılan son turda `FAIL_` sayacı değişmedi (önce 5.375,
sonra 5.375); sayaçtaki eski kayıtlar, test alanının yüklü olmadığı ilk denemeye
aittir. Son tur tamamlama işaretleri:

```
[10:16:40] CHUNK_PATHS_25_DONE
[10:16:50] CHUNK_TRAPDOORS_27_DONE
```

## Kar ve taşıyıcı testleri

Gerçek oyuncu `block_place` paketleriyle, doğru nişan alınarak yapılan testler:

| Blok | Kar tabakası (`snow`) | Kar bloğu (`snow_block`) |
|---|---|---|
| `oak_planks_path` | PASS | PASS |
| `andesite_basket_weave_paving` | PASS | PASS |
| `andesite_flagstone_slab` | PASS | PASS |
| `andesite_flagstone_stairs` | PASS | PASS |
| `acacia_bamboo_trapdoor` | PASS | PASS |

Her durumda taşıyıcı blok, display ve hitbox oluştu. Ayrıca `structure_void`
artık `#minecraft:replaceable` ve `#macaws_unified:ray_pass` içinde değildir:

```
VOID_NOT_REPLACEABLE
VOID_NOT_RAYPASS
```

## Tablo testleri

- 46 painting variant'ının tamamı `summon minecraft:painting {variant:"..."}`
  ile oluşturulabildi: **46 × PAINTING_VARIANT_OK**.
- `macaws_unified:give/paintings/bonsai` eşyası `minecraft:painting/variant` ve
  `minecraft:item_model="macaws_unified:painting/bonsai"` bileşenleriyle verildi.
- Eşya duvara yerleştirildiğinde oluşan entity'nin variant'ı
  `"macaws_unified:bonsai"` olarak doğrulandı.
- Her tablo için `textures/item/painting/<id>.png`,
  `models/item/painting/<id>.json` ve `items/painting/<id>.json` üretildiği
  statik doğrulamayla kontrol edildi. Görsel istemci bu ortamda
  çalıştırılamadığından ikonların ekran görüntüsü alınmamıştır.

## ZIP yükleme testi

```
There are 3 data pack(s) enabled: [vanilla (built-in)],
[file/testtrigger (world)], [file/Macaws_Unified.zip (world)]
```

Resource pack ZIP'i de aynı `pack.mcmeta` kök yapısıyla üretildi.
