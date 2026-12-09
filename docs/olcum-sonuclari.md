# Ölçüm sonuçları (2026-12-09)

Ayarda hiç kullanılmayan ölçüm setleri: yelek için construction-safety valid + test (207 kare, 268 yelek), makine için excavators valid + test, yalnız sarı makineli ve kamyonsuz kareler (107 kare, 115 makine). Kutu eşleşmesi IoU ≥ 0.3. "Çalışan bulundu": tespit ile gerçek yelek kutusunun merkezlerinden biri ötekinin içinde.

| Ayar | Yelek isabet | Yelek kesinlik | Yelek F1 | Çalışan bulundu | Makine isabet | Makine kesinlik | Makine F1 |
|---|---|---|---|---|---|---|---|
| İlk gün (inRange, 12 karede ayar) | 0.33 | 0.20 | 0.25 | 179/268 (0.67) | 0.36 | 0.30 | 0.32 |
| Son hal | 0.52 | 0.49 | 0.50 | 196/268 (0.73) | 0.83 | 0.87 | 0.85 |
| Son hal, geri izdüşüm yok | 0.39 | 0.30 | 0.34 | 182/268 (0.68) | 0.72 | 0.73 | 0.72 |
| Son hal, birleştirme yok | 0.36 | 0.17 | 0.23 | 191/268 (0.71) | 0.87 | 0.55 | 0.67 |
| Son hal, yelek önceliği yok | 0.29 | 0.49 | 0.36 | 109/268 (0.41) | 0.83 | 0.87 | 0.85 |
| Son hal + watershed | 0.29 | 0.11 | 0.16 | 185/268 (0.69) | 0.83 | 0.87 | 0.85 |
| Son hal, ön işleme yok | 0.51 | 0.48 | 0.50 | 196/268 (0.73) | 0.83 | 0.87 | 0.85 |

Uyarı ölçümü (seçilen 24 kare, yakın/uzak etiketleri geçici):

| Ayar | Uyarı uyuşması | Çalışan bulundu | Makine bulundu |
|---|---|---|---|
| İlk gün | 13/24 | 30/67 | 9/25 |
| Son hal | 16/24 | 37/67 | 17/25 |

Notlar:
- 24 kareye eşik ayarı sırasında iki kez bakıldı (ilk ayar ve geri izdüşüm denemesi); son ayar büyük setlerde yapıldı, 24 kare ayarda kullanılmadı.
- Ön işleme (gama/eşitleme) bu karelerde neredeyse hiç tetiklenmiyor; etkisi ölçülemeyecek kadar küçük.
- Watershed şeritli yelekleri fazla bölüyor; varsayılan kapalı.
- Yelek önceliği, kabindeki operatör kuralını pratikte devre dışı bırakıyor (sınırlılık).
