# Macaw's Unified (Datapack + Resource Pack)

**Macaw's Unified**, Macaw's Paths & Pavings, Macaw's Trapdoors ve Macaw's Paintings içeriklerini tek bir veri paketinde birleştiren, **Minecraft Java 1.21.11** için hazırlanmış bağımsız bir datapack/resource-pack projesidir. Ayrıca özgün, vanilla dokulu Doors, Fences/Walls, Bridges ve Roofs koleksiyonları içerir. Mod veya plugin gerekmez.

> Bu proje Macaw's modlarının resmi bir parçası değildir. Yalnızca MIT lisanslı kaynaklardan türetilmiştir; üçüncü taraf bildirimleri için `THIRD_PARTY_NOTICES.md` dosyasına bakın.

## Kapı / tuzak kapısı denetimi

Ayrıntılı hata nedenleri, değişiklikler ve test sınırları:
[`docs/door-trapdoor-audit.md`](docs/door-trapdoor-audit.md).
**Vanilla Java 1.21.11 testleri, Paper 1.21.11 doğrulaması yerine geçmez;
Paper ve grafik istemci testi henüz tamamlanmadı.** Mevcut dünyayı güncellemeden
önce yedek alın. Sağlam eski kapılar yüklü chunk'larda 10 saniyelik bakım
sırasında yeni model/durum verisine geçirilir.

## İçerik

| Aile | Tür | Adet | Durum |
|---|---|---:|---|
| Macaw's Paths & Pavings | Blok | 316 | Uygulandı (155 path, 52 engraved, 52 slab, 52 stairs, 5 flattened) |
| Macaw's Trapdoors | Blok | 169 | Uygulandı (167 tarif + 2 tarifsiz kaynak varyantı) |
| Macaw's Paintings | Tablo | 46 | Uygulandı (yerleştirilebilir variant + özel envanter ikonları) |
| Özgün Doors | Blok | 14 | 12 ahşap + demir + cam panel kapı |
| Özgün Fences and Walls | Blok | 27 | 12 ahşap picket fence + 15 garden wall |
| Özgün Bridges | Blok | 12 | Ahşap köprü döşemeleri (alt/üst/çift slab) |
| Özgün Roofs | Blok | 30 | 15 malzemede çatı basamağı + saçak |
| Macaw's Stairs and Balconies | Blok | — | Bu datapack sürümünde yok (ARR) |
| Macaw's Windows | Blok | — | Bu datapack sürümünde yok (ARR) |
| Furniture / Lights and Lamps | — | — | GitHub kaynağı bulunamadı; incelenmedi |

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
- **Doors:** İki blok yüksekliğinde panel kapılar; sağ tıklayarak açıp kapatın. Üstte boş alan gerekir. Demir kapı da elle açılır; redstone desteği yoktur.
- **Fences/Walls:** Vanilla taşıyıcı collision’ı ve özgün ek geometri kullanır. Çitler çit/çit kapılarına, duvarlar diğer duvarlara bağlanır; özel model bağlantıları saniyede bir yenilenir.
- **Bridges:** 12 ahşap türünde destek kirişli döşeme. Slab gibi alt/üst yarıya yerleştirin; yan yana dizerek köprüyü kurun, korkuluk için çitleri ayrıca ekleyin. Hazır çok bloklu köprü üretmez.
- **Roofs:** 12 ahşap + tuğla, deepslate tile ve prismarine çatı basamağı/saçak. Basamaklar vanilla merdiven yerleştirme yönü, alt/üst yarı ve iç/dış köşe durumlarını kullanır. Saçaklar slab gibi yerleşir.
- **Kırma:** Bloğa sol tıklayın; özel eşya düşer.
- **Paintings:** Tarayıcıdan tablo alın veya vanilla `painting` eşyasını kullanın. 46 tablo `placeable` etiketine eklenmiştir; tarayıcıdaki her tablo, kendi sanatını gösteren özel bir envanter ikonuna sahiptir.
- **Tarifler:** 566 tarif datapack içinde yeniden üretilmiştir. Trapdoor tariflerindeki mod içi "print" ara eşyaları, ilgili vanilla malzemelerle değiştirilmiştir.

### Özgün koleksiyon tarifleri

- Panel kapı: 2×3 ilgili tahta / demir külçesi / cam → 3 kapı.
- Picket fence: iki sıra `tahta–çubuk–tahta` → 3 çit.
- Köprü döşemesi: tek sıra `tahta–çubuk–tahta` → 6 döşeme.
- Çatı basamağı: ilgili malzemeyle vanilla basamak deseni → 4 parça.
- Çatı saçağı: tek sıra 3 ilgili malzeme → 6 parça.
- Garden wall: iki sıra üç ilgili taş malzemesi → 6 duvar.

Tarif çıktıları özel eşyalardır; aynı girdili vanilla tarifleriyle tarif kitabında yan yana bulunabilir. Bunlar Macaw’s Doors/Fences/Bridges/Roofs modlarının birebir portu veya tüm mod varyantları değil, sıfırdan oluşturulmuş bağımsız bir koleksiyondur.

### Kapılar görünmüyorsa

Doors (kapılar) ve Trapdoors (tuzak kapıları) ayrı kategorilerdir. Özel eşyalar
vanilla yaratıcı envanterine ayrı blok ID’si olarak eklenmez. Kapıları doğrudan almak için:

```
/function macaws_unified:give/doors/give_set
```

14 boş envanter yuvası ayırın. Tek meşe kapı için
`/function macaws_unified:give/doors/oak_panel_door` kullanabilirsiniz.
Komut bulunamıyorsa eski datapack yüklenmiştir: dünyadaki eski kopyayı güncel
`dist/Macaws_Unified.zip` ile değiştirip `/reload` çalıştırın. Resource pack’i de
aynı sürümle değiştirin. Resource pack yoksa kapı eşyası mantar sapı gibi görünebilir.
1.21.11 menü bağlantıları `click_event` formatını kullanır.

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
- Kapılar kapalıyken iki `barrier`, açıkken iki `structure_void` kullanır; açık kapının yana açılan panelinde vanilla kapı collision’ı yoktur. Sabit menteşe kullanılır; su tutma ve redstone desteklenmez.
- Çit/duvar taşıyıcıları görünür vanilla çit/duvardır; özel geometri bunların üzerine eklenir. Tam küplere vanilla bağlantıları görünebilir, ancak özel ek model yalnızca aynı aile etiketlerini izler.
- Bridges/Roofs özgün, sınırlı bir yapı koleksiyonudur; otomatik köprü oluşturma, eğimli özel collision, halatlı köprü ve özel çatı mahyası yoktur. Köprü kirişleri görseldir; taşıyıcı collision’ı slab hacmini kullanır. Çatı basamaklarının modeli komşular değişince yeniden hesaplanmaz; gerekirse yeniden yerleştirin.
- Furniture, Lights and Lamps pakete dahil değildir.
- Bridges, Stairs and Balconies ve Windows modlarından lisans/ARR kısıtı nedeniyle kod veya asset kopyalanmamıştır; yeni Bridges tamamen bağımsızdır.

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
