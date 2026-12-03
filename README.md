# Macaw's Unified (Datapack + Resource Pack)

**Macaw's Unified**, Macaw's Paths & Pavings, Macaw's Trapdoors ve Macaw's Paintings içeriklerini tek bir veri paketinde birleştiren, **Minecraft Java 1.21.11** için hazırlanmış bağımsız bir datapack/resource-pack projesidir. Mod veya plugin gerekmez.

> Bu proje Macaw's modlarının resmi bir parçası değildir. Yalnızca MIT lisanslı kaynaklardan türetilmiştir; üçüncü taraf bildirimleri için `THIRD_PARTY_NOTICES.md` dosyasına bakın.

## İçerik

| Aile | Tür | Adet | Durum |
|---|---|---:|---|
| Macaw's Paths & Pavings | Blok | 316 | Uygulandı (155 path, 52 engraved, 52 slab, 52 stairs, 5 flattened) |
| Macaw's Trapdoors | Blok | 169 | Uygulandı (167 tarif + 2 tarifsiz kaynak varyantı) |
| Macaw's Paintings | Tablo | 46 | Uygulandı (yerleştirilebilir variant + özel envanter ikonları) |
| Macaw's Doors | Blok | — | Bu datapack sürümünde yok |
| Macaw's Fences and Walls | Blok | — | Bu datapack sürümünde yok |
| Macaw's Bridges | Blok | — | Bu datapack sürümünde yok (ARR) |
| Macaw's Stairs and Balconies | Blok | — | Bu datapack sürümünde yok (ARR) |
| Macaw's Windows | Blok | — | Bu datapack sürümünde yok (ARR) |
| Roofs / Furniture / Lights and Lamps | — | — | GitHub kaynağı bulunamadı; incelenmedi |

Ayrıntılı envanter için `docs/inventory.md`, uyumluluk notları için `docs/compatibility.md` dosyasına bakın.

## Kurulum

1. `Macaws_Unified` klasörünü dünyanızın `datapacks` klasörüne kopyalayın:
   `.minecraft/saves/<dünya>/datapacks/Macaws_Unified`
2. `Macaws_Unified_ResourcePack` klasörünü `resourcepacks` klasörüne kopyalayın ve oyunda etkinleştirin:
   `.minecraft/resourcepacks/Macaws_Unified_ResourcePack`
3. Dünyaya girip `/reload` çalıştırın.
4. Eşya tarayıcısını açın:
   `/function macaws_unified:give/all`

Hazır ZIP dosyaları `dist/` klasöründedir: `Macaws_Unified.zip` (datapack) ve `Macaws_Unified_ResourcePack.zip` (resource pack).

## Kullanım

- **Paths/Pavings/Trapdoors:** Tarayıcıdan aldığınız blokları normal blok gibi yerleştirin. Blok, vanilla bir taşıyıcı blok + `item_display` + `interaction` hitbox ile oluşturulur.
- **Engraved bloklar:** Elinizde kazma ile bloğa sağ tıklayın.
- **Flattened bloklar:** Elinizde kürek ile bloğa sağ tıklayın.
- **Trapdoor:** Sağ tıklayarak açıp kapatın.
- **Kırma:** Bloğa sol tıklayın; özel eşya düşer.
- **Paintings:** Tarayıcıdan tablo alın veya vanilla `painting` eşyasını kullanın. 46 tablo `placeable` etiketine eklenmiştir; tarayıcıdaki her tablo, kendi sanatını gösteren özel bir envanter ikonuna sahiptir.
- **Tarifler:** 483 tarif datapack içinde yeniden üretilmiştir. Trapdoor tariflerindeki mod içi "print" ara eşyaları, ilgili vanilla malzemelerle değiştirilmiştir.

## Kaldırma

Önce dünyadayken:

```
/function macaws_unified:uninstall
```

Ardından datapack klasörünü silebilirsiniz. Bu komut oluşturulan display/hitbox entity'lerini temizler ve taşıyıcı blokları kaldırır.

## Bilinen sınırlamalar

- Gerçek özel blok ID'leri datapack ile oluşturulamaz. Bloklar `mushroom_stem`, `petrified_oak_slab`, `oak_stairs`, `structure_void` gibi vanilla taşıyıcılar üzerinde görüntülenir.
- Bu nedenle bloklar vanilla blokların tüm davranışlarına sahip değildir; örneğin path'lerin ince collision'ı, trapdoor'ların menteşe/redstone davranışı ve stairs'in komşu durumuna göre şekil güncellemesi birebir aynı değildir.
- Stairs/trapdoor model yönü yerleştirme anındaki duruma göre hesaplanır; sonradan komşu blok değişimi modeli güncellemez.
- Yaratıcı modda taşıyıcı bloğun doğrudan kırılması veya `/setblock` ile silinmesi, 10 saniyelik temizlik döngüsünde eşya düşürür.
- `structure_void` taşıyıcılarının yanlışlıkla değiştirilmesini önlemek için vanilla `minecraft:replaceable` etiketi, 1.21.11 listesinin `structure_void` hariç birebir kopyasıyla geçersiz kılınır. Başka datapack'lerle etiket çakışması olursa bu dosya gözden geçirilmelidir.
- Roofs, Furniture, Lights and Lamps kaynakları bulunamadığı için bu aileler pakete dahil değildir.
- Bridges, Stairs and Balconies ve Windows için lisans/ARR kısıtı nedeniyle kod veya asset kopyalanmamıştır.

## Geliştirici notları

Üretim scripti ve doğrulayıcı:

```
MACAW_SOURCES=/path/to/macaw_sources \
MACAW_VANILLA=/path/to/1.21.11/assets/minecraft \
MACAW_VANILLA_DATA=/path/to/1.21.11/data/minecraft \
python3 tools/build.py
python3 tools/validate.py
```

`MACAW_VANILLA` ve `MACAW_VANILLA_DATA` verilmezse build, kaynak dizini altındaki
`mc-assets/minecraft-assets-1.21.11/assets/minecraft` ve
`mc-assets/minecraft-data-1.21.11/data/minecraft` yollarını kullanır.
`tools/build.py` resmi MIT kaynaklarındaki model/texture/blockstate/tarifleri hedef sürümün bileşen ve dizin formatına dönüştürür. `tools/validate.py` JSON, model parent/texture, item-model, registry, fonksiyon referansı, tarif, painting ve 1.21.11 advancement/predicate formatlarını kontrol eder.

Hedef sürüm `version.json` içindedir: **1.21.11 / data pack 94.1 / resource pack 75.0** (resmi `server-1.21.11.jar` sürüm metadata'sı ile doğrulanmıştır).
