# Ölçüm sonuçları (2026-12-10)

Ayarda hiç kullanılmayan ölçüm setleri: yelek için construction-safety valid + test (207 kare, 268 yelek), makine için excavators valid + test, yalnız sarı makineli ve kamyonsuz kareler (107 kare, 115 makine). Kutu eşleşmesi IoU ≥ 0.3. "Çalışan bulundu": tespit ile gerçek yelek kutusunun merkezlerinden biri ötekinin içinde.

| Ayar | Yelek isabet | Yelek kesinlik | Yelek F1 | Çalışan bulundu | Makine isabet | Makine kesinlik | Makine F1 |
|---|---|---|---|---|---|---|---|
| İlk gün (inRange, 12 karede ayar) | 0.33 | 0.20 | 0.25 | 179/268 (0.67) | 0.36 | 0.30 | 0.32 |
| Önceki hal (histerezis ve koni süzgeci yok) | 0.52 | 0.49 | 0.50 | 196/268 (0.73) | 0.83 | 0.87 | 0.85 |
| **Son hal** | 0.52 | 0.41 | 0.46 | 208/268 (0.78) | 0.83 | 0.87 | 0.85 |
| Son hal, koni süzgeci yok | 0.52 | 0.39 | 0.45 | 209/268 (0.78) | 0.83 | 0.87 | 0.85 |
| Son hal, histerezis yok | 0.52 | 0.50 | 0.51 | 196/268 (0.73) | 0.83 | 0.87 | 0.85 |
| Son hal, geri izdüşüm yok | 0.40 | 0.22 | 0.28 | 199/268 (0.74) | 0.72 | 0.73 | 0.72 |
| Son hal, birleştirme yok | 0.37 | 0.14 | 0.21 | 214/268 (0.80) | 0.88 | 0.55 | 0.68 |
| Son hal, yelek önceliği yok | 0.29 | 0.40 | 0.34 | 122/268 (0.46) | 0.83 | 0.87 | 0.85 |
| Son hal + watershed | 0.30 | 0.10 | 0.15 | 198/268 (0.74) | 0.83 | 0.87 | 0.85 |
| Son hal, ön işleme yok | 0.52 | 0.40 | 0.45 | 208/268 (0.78) | 0.83 | 0.87 | 0.85 |

Uyarı ölçümü (seçilen 24 kare, yakın/uzak etiketleri geçici):

| Ayar | Uyarı uyuşması | Çalışan bulundu | Makine bulundu |
|---|---|---|---|
| İlk gün | 13/24 | 30/67 | 9/25 |
| Önceki hal | 16/24 | 37/67 | 17/25 |
| Son hal | 17/24 | 40/67 | 17/25 |

Notlar:
- Son halde Ayberk'in tercihiyle çalışan bulma öne alındı: histerezis (zayıf eşik 0.4, tohum 0.6) ve en küçük yelek 0.001; bedeli daha çok yanlış yelek (kesinlik 0.49 → 0.41).
- Koni süzgeci: lekenin alanı / onu saran en küçük üçgenin alanı ≥ 0.75 ise yelek sayılmaz. Bu sette koni az olduğu için katkısı küçük.
- Baret ve yeleksiz insanların sarı/turuncu kıyafetleri şekil özellikleriyle ayrılamadı; renk tabanlı yöntemin sınırı.
- 24 kareye eşik ayarı sırasında iki kez bakıldı; son ayar büyük setlerde yapıldı, 24 kare ayarda kullanılmadı.
- Ön işleme bu karelerde neredeyse hiç tetiklenmiyor. Watershed şeritli yelekleri fazla bölüyor, varsayılan kapalı.
- Yelek önceliği, kabindeki operatör kuralını pratikte devre dışı bırakıyor (sınırlılık).
