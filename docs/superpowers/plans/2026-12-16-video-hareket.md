# Video: hareket + renk uygulama planı

**Spec:** `docs/superpowers/specs/2026-12-09-kepce-guvenlik-design.md`, "Değişiklik (2026-12-16)". Uygulama: aynı oturumda, TDD, görev başına commit.

**Arayüz (`hareket.py`):**
- `HareketAyar`: eşikler; boyutlar görüntüye oranlı.
- `Aday(kutu, hareketli)`.
- `HareketBulucu(oran, ayar).isle(bgr) -> list[Aday]`: kareler sırayla verilir, ısınmada `[]`.
- `uyari_seviyesi(kutu, makine_uzakligi, dikkat, tehlike) -> (seviye, norm)`; `uzaklik_haritasi(cokgen, boyut)`.

- [x] 1. Hareket + renk: hareketsiz yelek renkli nesne bulunmaz; hareketli yelekli bulunur; hareketli yeleksiz bulunmaz; ısınmada boş; 640 ve 1280 genişlikte aynı sonuç.
- [x] 2. Hafıza: duran işçi tutulur; ayrılan işçinin eski yeri tutulmaz; `hafiza=0` kapatır; tek karelik parlama hafızaya girmez.
- [x] 3. Makine çokgeni ve uyarı: bilinen uzaklıkta seviye doğru; çokgen içi uzaklık 0.
- [x] 4. Ayar (0024, 0027, 0029) ve son ölçüm (0026, 0028, 0030, bir kez). Ölçütler: insan bulma, kare başına yanlış alarm, IoU ≥ 0.3 eşleşmesi. Hafıza ve renk kontrolü ayrı ayrı kapatılarak da ölçülür.
- [x] 5. Video demosu: `demo_video.py`.
