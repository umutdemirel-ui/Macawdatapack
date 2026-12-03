# Kapı / tuzak kapısı hata ayıklama raporu

## Kapsam ve doğrulama sınırı

Mevcut entity + vanilla taşıyıcı mimarisi korunmuştur; proje baştan yazılmamıştır.
Denetlenen içerik **14 özgün panel kapı + 169 MIT-kaynaklı Macaw tuzak kapısıdır**.
Özgün panel kapıları, Macaw's Doors modunun bütün varyantları olarak sunmuyoruz.

Hedef Minecraft **Java / Paper 1.21.11**. Çalıştırılabilen sunucu resmi vanilla
1.21.11 (protocol 774, data format 94.1); **Paper üzerinde çalışma testi henüz
yapılmadı**. Ortamda resmi Paper 1.21.11 JAR yok; dış ağ izinleri resmi Paper
dağıtım servisine erişimi kapsamıyor. Vanilla başarısı Paper/plugin/koruma
konfigürasyonlarının doğrulandığı anlamına gelmez. Bu rapor Paper uyumluluk
sertifikası değildir.

## Doğrulanan kök nedenler ve düzeltmeler

### 1. Üst/alt taşıyıcı temizliği çalışmıyordu

`engine/maintenance/check_base.mcfunction` içinde `$(cleanup_base_id)` makrosu
vardı, fakat bakım görevi fonksiyonu **parametresiz** çağırıyordu. Makro
çalıştırılmadan önce gerekli değerleri aynı fonksiyon içinde yazmak yetmez:
Minecraft makroyu fonksiyona girişte instantiate eder.

Düzeltmeden önce üst taşıyıcı kaldırılarak gerçek sunucuda yeniden üretildi:
`AUDIT_REPRO_ORPHAN_DISPLAY`, `AUDIT_REPRO_ORPHAN_LOWER`.

**Düzeltme:** parametresiz wrapper önce entity'nin kendi base/item bilgisini alır;
sonra ayrı `check_base_macro` fonksiyonunu `with storage` ile çağırır. Sağlam alt
parça üst parçanın varlığını da kontrol eder. Eksik taşıyıcıda kalan taşıyıcı,
display ve hitbox temizlenir; yalnızca entity'ye ait custom item düşürülür.
Dışarıdan başka blokla değiştirilmiş üst hücre silinmez.

### 2. Eksik sahiplik verisi başka bloğu kırabiliyordu

`data modify ... set from entity ...` kaynak alan bulunamazsa hedef scratch
alanını silmez. `as_hitbox` fonksiyonlarında önceki işlemden kalan UUID böylece
tekrar kullanılabiliyordu. Sahibi eksik bir hitbox ve önceden dolu scratch UUID
ile `AUDIT_REPRO_STALE_LINK_BROKE_OTHER_BLOCK` yeniden üretildi.

**Düzeltme:** etkileşim/kırma/temizlik işlemlerinden önce ilgili scratch UUID
silinir. Eksik bağlantı başka bloğa yönlendirilmez. Kırma display'inin hitbox
alanı ve placement registry tanımı da kullanılmadan önce temizlenir. Eşya
seçiminde yakın entity veya global son ID kullanılmaz; display'nin kendi
`data.macaws_unified.item` stack'i kullanılır.

Bu koruma eksik bağlantı içindir. Dışarıdan elle yanlış ama mevcut bir UUID
atanmış, karşılıklı bağları bozulmuş NBT için genel dünya onarım aracı yazılmadı.

### 3. İki blokluk kapıda fazla Y ötelemesi

Kapı geometrisi model koordinatlarında Y=0..32 (iki blok), item-display kökeni
ise alt hücrenin merkezindedir (alt Y + 0.5). Item-model merkezleme dönüşümü
(-0.5) zaten alt noktayı alt hücre Y'sine taşır. Buna ayrıca `(0,0.5,0)`
eklemek kapıyı **yarım blok yukarı** taşıyordu.

**Düzeltme:** dünya dönüşümündeki ek Y ötelemesi sıfırlandı. Tüm kapı durumları
`scale=1`, `translation=[0,0,0]`, `item_display=none`, interaction yüksekliği 2
kullanır. Dünya modeli envanter model ID'sinden ayrıldı; envanter GUI ölçeği
artık dünya-model referansı olarak kullanılmaz. Dört yön/açık-kapalı modellerin
hesaplanan dünya Y aralığı **alt hücre Y .. Y+2** olarak test edilir.

Grafik istemci çalıştırılmadı. Bu, koordinat/model/transform doğrulamasıdır;
"ekranda kesinlikle kusursuz görünüyor" veya küçülme semptomunun her istemcide
ortadan kalktığı iddiası değildir.

### 4. İki blokluk modelin örtük UV koordinatları

32 piksel yüksekliğindeki elemanlarda yüz UV'leri belirtilmemişti. Vanilla'nın
örtük dikey UV hesabı `16 - y` olduğundan Y=32 için -16 elde ediliyordu; bu,
texture sprite sınırlarının dışına örnekleme riski yaratır.

**Düzeltme:** kapı elemanları Y=16 sınırında bölündü ve her yüze 0..16 aralığında
explicit UV yazıldı. Kapının geometri boyutu veya collision'ı küçültülmedi;
üst/alt doku karoları kendi yerel UV alanlarını kullanır. Statik denetim artık
bütün kapı yüzlerinin UV aralıklarını da kontrol eder. Grafik görüntü testi yok.

### 5. Kapanırken açılma sesi seçiliyordu

Toggle her iki yönde de `.open` sesi çağırıyordu. Registry durumuna kalıcı
`open_state` alanı eklendi; açıkken kapanma, kapalıyken açılma sesi seçilir.
Tüm malzemelerin özgün mod seslerini birebir eşleyen yeni bir ses sistemi
oluşturulmadı; ses seçimi kodu doğrulandı, işitsel dinleme testi yapılmadı.

### 6. Mevcut dünyadaki blokları koruyan geçiş

Yeni durumlara `runtime_version:2` eklendi. Eski, **taşıyıcıları sağlam**
kapı/tuzak kapıları 10 saniyelik bakımda mevcut registry durumuna yenilenir;
UUID/hitbox bağlantıları ve açık/kapalı durum korunur. Kapı koordinat düzeltmesi
ve canonical item stack bu geçişte uygulanır. Eski yön model ID'leri alias olarak
korunur; henüz yüklenmemiş chunk'larda kayıtlı eski model adları silinmez.
Üst taşıyıcısı eksik kapı geçiş sırasında yeniden oluşturulmaz, temizlenir.

## Blockstate, ID, tarif ve loot incelemesi

- 183 ayrı custom ID; her eşyanın `custom_data.id/kind`, item-model ve vanilla
  taşıyıcı ID'si denetlendi. Aynı custom ID'yi yeniden kaydetme build hatasıdır.
- Tuzak kapılarının **2.704** durumundaki model yolu ve quaternion dönüşümü,
  kullanılan kaynak blockstate'lerin model/X/Y değerleriyle karşılaştırıldı.
- Toggle grafiğinde aynı facing/half korunur; ikinci toggle ilk duruma döner.
- Kapılar: 4 yön × 2 durum = 8 durum; iki taşıyıcı alt Y ve Y+1 hücrelerindedir.
- Kapı/tuzak kapısı için **181 tarif** (14 + 167) çıktısı kontrol edildi. Kaynakta
  tarifsiz iki trapdoor varyantına bu işlemde hayali tarif eklenmedi.
- Paket içindeki shaped tariflerin aynı anahtar-adlarından bağımsız, birebir
  ingredient/matris karşılaştırmasında aynı desenli bir çift bulunmadı.
  Ayna/kaydırma/tag genişletmesiyle tüm olası recipe-book belirsizliklerinin
  çözüldüğü iddia edilmez. Vanilla tariflerle aynı girdiler kullanılabilir;
  tarif kitabından özel çıktıyı seçmek gerekebilir.
- Özel bloklar için ayrı vanilla block loot table kaydı yoktur: datapack gerçek
  özel blok ID'si kaydedemez. Drop zinciri `break/as_display -> lib/spawn_drop`
  veya `maintenance -> lib/spawn_cleanup_drop` fonksiyonlarıdır. Vanilla taşıyıcı
  loot table'ları global olarak değiştirilmedi. Bu nedenle koruma/plugin veya
  entity'leri atlayan farklı kırma yöntemleri ayrıca Paper'da test edilmelidir.

## Test planı ve kanıt dosyaları

- `tools/tests/door_audit.py`: yapısal denetim, kaynak dönüşüm karşılaştırması ve
  2.816 durumluk runtime fixture üretimi.
- `tools/tests/generate_player_audit.py` + `player_audit.js`: her tür için gerçek
  `block_place`, `use_entity` sağ tık ve saldırı paketleri.
- `audit_migrate.mcfunction`: eski Y ötelemesi/sürüm verisinden geçiş ve UUID
  korunması.
- `audit_stale_link.mcfunction`: eksik owner ile başka bloğun kırılmaması.
- `watch_server_audit.py`: yalnızca tamamlanma işaretine değil, `FAIL_` ve server
  hata kayıtlarına da bakan test gözlemcisi.
- Ayrıntılı tür listesi ve son koşu sonuçları: `docs/door-audit-results.json`.

Testler yalnızca **atıl test dünyasında** kullanılmalıdır: bütün yüklü özel
blok entity'lerini/eşyaları silebilir ve test alanlarını overwrite ederler.
Gerçek oyuncu testleri creative modda yapılır; survival macera/izin/saldırı
kısıtlarını veya Bukkit plugin event iptallerini doğrulamaz.

## Değiştirilen dosyalar

- `tools/build.py`: kapı dünya-model ID'leri ve koordinatları, eski alias'lar,
  `open_state` / `runtime_version` üretimi ve explicit UV karoları.
- `tools/validate.py`: makro fonksiyonların argümansız çağrılmasını engelleyen
  kontrol (önceki menü biçimi kontrolleri de korunur).
- `engine/maintenance/check_base*`, `check_top*`, `check_hitbox*`, yeni
  `migrate_owned*`: taşıyıcı/owner kontrolü ve geçiş.
- `engine/break/as_display`, `break/as_hitbox`, `interact/as_hitbox`,
  `interact/toggle`, `place/load_def`: entity sahipliği/scratch güvenliği ve ses.
- Üretilen `registry/doors`, `registry/trapdoors`, kapı item-model tanımları;
  iki `dist/` ZIP'i, test araçları ve dokümantasyon.

## Kalan sınırlar

- **Paper 1.21.11, grafik istemci, survival modu ve plugin etkileşimi doğrulanmadı.**
- Tam Macaw mod eşdeğerliği yok: redstone, çift kapı eşleme, sol/sağ menteşe
  seçimi, su tutma, vanilla kapı/panel inceliğinde collision henüz yok.
- Kapalı kapı iki tam `barrier`, açık kapı iki `structure_void` kullanır. Trapdoor
  kapalıyken yarım slab, açıkken `structure_void` kullanır. Bu collision farkları
  görsel ölçek değiştirerek saklanmadı; mevcut mimarinin gerçek sınırlamalarıdır.
- Entity hitbox üzerinden kırma anlıktır. Taşıyıcı dışarıdan silinirse temizlik
  yüklü chunk'larda en geç sonraki 10 saniyelik bakımda olur; chunk yüklenmemişken
  fonksiyon o entity üzerinde çalışamaz.
- Mevcut geçersiz NBT'ye sahip her bloğu kurtaran genel bir onarım/göç sistemi
  yoktur. Dünyayı ve iki paketi değiştirmeden önce yedek alın.

## Son koşu sonuçları

| Kontrol | Kapsam | Sonuç |
|---|---:|---|
| Statik custom ID / item / tarif eşleşmesi | 183 tür, 181 tarif | PASS |
| Kaynak trapdoor model + dönüşüm eşleşmesi | 2.704 durum | PASS |
| Runtime yerleştirme, iki toggle, kırma, tek doğru drop, tekrar oluşturma, taşıyıcı temizliği | 2.816 durum | PASS, assertion hatası yok |
| Gerçek oyuncu paketleri: yerleştirme/açma/kapama/saldırı/yerel tek doğru drop/yeniden yerleştirme | 183/183 tür, tür başına bir yerleştirme yönü | PASS, son koşuda 0 assertion hatası |
| `/reload` sonrası ID/konum/183 display+hitbox ve hitbox üzerinden toggle | 183/183 türden açık birer örnek | PASS |
| Save/stop + Java sunucusunu yeniden başlatma sonrası aynı denetim | 183/183 tür | PASS |
| Eski entity geçişi, eksik-owner saldırısı, başka üst blok korunması, bilinmeyen registry ID | Hedefli edge fixture'ları | PASS |
| Eski Paths / Trapdoors durum regresyonu | 2.580 + 2.704 durum | PASS |
| Fences / Walls / Bridges-Roofs regresyonu | 192 + 240 + 681 durum | PASS |
| ZIP CRC ve kaynak dosyalarla birebir eşleşme | Datapack + resource pack | PASS |
| Paper 1.21.11 / survival / grafik istemci | Çalıştırılamadı | **DOĞRULANMADI** |

Her türün ayrı sonucu `door-audit-results.json` içindedir. Runtime durum süpürmesi
engine fonksiyonlarını çağırır; bunu 2.816 gerçek oyuncu yerleştirmesi olarak
sunmuyoruz. Gerçek oyuncu testi her türü bir yönde test eder; bütün yön ve
half kombinasyonları ayrıca kaynak/durum/transform süpürmesinde kontrol edilir.

### Test araçlarında ayrıştırılan hatalar

- İlk istemcide chunk batch onayı yoktu; runner'a protokol onayı eklendi.
- İlk denemede yakındaki diğer test oyuncusu drop'ları topluyordu; alandan çıkarıldı.
- İlk persistence batch'i chunk'lar hazır olmadan oluşturulduğundan eksik
  entity-initialization kayıtları üretti. Yüklü alanda tekrarlandığında geçti;
  fixture'a iki saniyelik forceload hazırlığı eklendi. Bu ilk başarısız koşu
  "dünya yeniden yüklenince veri kaybı" kanıtı olarak raporlanmadı.
- Restart sonrası bir oyuncu koşusunda dünya genelindeki eşya sayımı beş
  count-only hata verdi. Bu sayım başka chunk'ların drop'larını da kapsıyordu;
  kontrol test noktasının üç blok çevresine sınırlandı. Düzeltilmiş fixture ile
  183 türün tamamı yeniden test edilip 0 hatayla tamamlandı. Önceki bu beş sayım
  hatasının her birinin eşya kaynağı ayrı ayrı yakalanmadığından buna ilişkin
  daha kesin bir kök-neden iddiasında bulunmuyoruz.
- Süpürmede bir Yggdrasil public-key erişim hatası görüldü. Offline test sunucusunda
  dış kimlik-servisi ağ hatasıdır; Macaw function/tag/advancement parse hatası
  değildir. Gözlemci bunu ayrı sayaçta raporlar. Diğer server hataları gizlenmez.
- Büyük test datapack'ini reload ederken `Can't keep up` uyarıları görüldü.
  Bu çalışma performans veya production Paper yük testi değildir.
