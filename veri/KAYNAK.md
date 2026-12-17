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

- `ornek/`: `analiz.ipynb` için seçilen 6 saha karesi (2026-12-17'de yakın plan fotoğrafların yerine geniş açılı olanlar kondu). construction-safety train: 285 (`yakin`), 448 (`orta`), 181 (`uzak`), 824 (`los_1`), 907 (`los_2`). CrowdTrack 0030, kare 269 (`iki_uzaklik`, 1280x720, Apache-2.0). Sonuca bakılarak seçildiler; başarı ölçüsü değildir.
- `deneme/`: construction-safety valid ve test bölümlerinden rastgele alınan 20 yelekli kare (tohum 2026). Sonuca bakılarak seçilmedi.
- `alanlar.json`: 23 karede makinenin çevresi, Ayberk'in elle çizimi (2026-12-17).

## Video: CrowdTrack

Sabit güvenlik kamerası dizileri, `Fleyderer/CrowdTrack-MOT` (https://huggingface.co/datasets/Fleyderer/CrowdTrack-MOT, Apache-2.0); asıl kaynak `Loseevaya/CrowdTrack`. Atıf: Fu vd., *CrowdTrack: A Benchmark for Difficult Multiple Pedestrian Tracking in Real Scenarios*, arXiv:2507.02479, 2025.

| Dizi | Sahne | Kare | Özgün boyut |
|---|---|---|---|
| 0024 | demiryolu kenarı, yelekli işçiler | 1200 | 2560x1440 |
| 0026, 0027 | köprü şantiyesi, sarı mobil vinç | 1018, 1076 | 1920x1080 |
| 0028 | temel çukuru | 1200 | 1920x1080 |
| 0029, 0030 | işçi yürüme yolu | 749, 567 | 1920x1080 |

- `veri.dizi_indir` kareleri 1280 piksel genişliğe küçültür, kutuları aynı oranda ölçekler. Dosyalar `veri/ham/crowdtrack/` altında, depoya girmez.
- Etiket yalnız insan kutusu: yelek ve makine etiketi yok. Yelekli ve yeleksiz kişi ayrılmıyor; 0026'da yoldan geçen motosikletliler de insan olarak etiketli.
- Gerçek kare hızı bilinmiyor (`seqinfo.ini`'deki 25, setin kendi notuna göre yer tutucu).
- Diziler tek sürekli çekim değil. Ekrandaki saate göre 0026 ve 0027 ikişer parçadan oluşuyor (parça içinde saniyede yaklaşık 12 kare), 0028'in ilk yarısı her 25 karede bir ileri atlıyor.
- `makine_alani.json`: 0026 ve 0027'deki vinç gövdesinin elle çizilmiş çokgeni (1280x720).
