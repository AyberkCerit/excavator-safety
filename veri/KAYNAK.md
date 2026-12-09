# Veri kaynağı

Seçilen 24 kare iki açık veri setinden alındı (Roboflow 100, Hugging Face'te `Francesco/` altında):

| Set | Bağlantı | Görüntü | Etiketler | Lisans |
|---|---|---|---|---|
| excavators-czvg9 | https://huggingface.co/datasets/Francesco/excavators-czvg9 | 2.655 | excavators, dump truck, wheel loader | CC BY 4.0 |
| construction-safety-gsnvb | https://huggingface.co/datasets/Francesco/construction-safety-gsnvb | 1.206 | person, vest, helmet, no-vest, no-helmet | CC BY 4.0 |

Lisans, arşivdeki COCO dosyalarının `licenses` alanından okundu (`CC BY 4.0`, https://creativecommons.org/licenses/by/4.0/). Atıf: Roboflow 100, Roboflow Universe, 2022.

- Görüntüler 640x640, `dataset.tar.gz` (COCO formatı) olarak indirildi.
- İki sette de insan ve makine birlikte etiketli değil. Eksik sınıfın kutuları (51 kutu: excavators karelerinde `yelek`, construction-safety karelerinde `makine`) bir dil modeline koordinat ızgarası üzerinde tahmin ettirildi, Ayberk kontrol sayfalarında tek tek gözden geçirip onayladı (2026-12-09). Bir yanlış kutu silindi; yelekleri seçilemeyecek kadar küçük olan bir kare (excavators-czvg9_72) setten çıkarıldı.
- Lastikli yükleyici (wheel loader) da makine sayıldı.
- Seçimde yalnız sarı makineli kareler var. Setlerde yelekli insanla turuncu makinenin birlikte olduğu kare bulunamadı.
- `etiketler.json`: kare başına ışık, makine rengi, yakın/uzak durumu, ayar/ölçüm bölümü ve kutular.
