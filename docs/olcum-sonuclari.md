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

## İnsan düzeyinde ölçüt (2026-12-14)

Sistemin amacı kepçeye yaklaşan insanı bulmak, yeleğin kutusunu tam çizmek değil. Bu yüzden yelek tespitleri bir de veri setindeki insan kutularına göre ölçüldü (`olcum.insan_olcutu`). Bir tespit, ortası insan kutusunun içindeyse ya da insan kutusunun ortası tespitin içindeyse "insan üzerinde" sayılır. Aynı ölçüm seti (207 kare, 452 insan, bunların 259'u yelekli).

| Ayar | Tespit | İnsan dışı tespit (yanlış alarm) | İnsan kesinliği | Yelekli insan bulma | Tüm insanları bulma |
|---|---|---|---|---|---|
| İlk gün | 441 | 84 | 0.81 | 184/259 (0.71) | 243/452 (0.54) |
| Önceki hal | 283 | 53 | 0.81 | 191/259 (0.74) | 222/452 (0.49) |
| **Son hal** | 344 | 73 | 0.79 | 205/259 (0.79) | 242/452 (0.54) |
| Son hal, koni süzgeci yok | 357 | 77 | 0.78 | 206/259 (0.80) | 244/452 (0.54) |
| Son hal, histerezis yok | 280 | 52 | 0.81 | 191/259 (0.74) | 221/452 (0.49) |
| Son hal, geri izdüşüm yok | 480 | 117 | 0.76 | 204/259 (0.79) | 285/452 (0.63) |
| Son hal, birleştirme yok | 694 | 110 | 0.84 | 211/259 (0.81) | 242/452 (0.54) |
| Son hal, yelek önceliği yok | 200 | 54 | 0.73 | 120/259 (0.46) | 142/452 (0.31) |
| Son hal + watershed | 785 | 129 | 0.84 | 197/259 (0.76) | 226/452 (0.50) |
| Son hal, ön işleme yok | 344 | 72 | 0.79 | 205/259 (0.79) | 242/452 (0.54) |

Notlar:
- İnsan kesinliği parçalı tespiti ödüllendirir: bir insanın üstündeki her parça ayrı "doğru" sayılır (birleştirme yok ve watershed satırları). Ayarları karşılaştırırken "insan dışı tespit" sütunu daha adildir.
- Bu ölçütte ilk gün ile son hal arasındaki fark, yelek kutusu ölçütündekinden küçük: yelekli insan bulma 0.71 → 0.79, yanlış alarm 84 → 73. Yelek F1'deki büyük artışın çoğu kutuların daha doğru çizilmesinden geliyor.
- Yeleksiz insanlar renkle bulunamaz; "tüm insanları bulma" bu yüzden 0.54'te kalıyor (yöntemin sınırı).

## Video başlangıç ölçümü: CrowdTrack (2026-12-16)

Fotoğraf yöntemi hiç değiştirilmeden, 6 sabit kamera dizisinde her 10. karede çalıştırıldı.

| Dizi | İnsan bulma | Yanlış alarm / kare | Makine bulunan kare |
|---|---|---|---|
| 0024 | 0/1362 (0.00) | 0.0 | 120/120 |
| 0026 | 23/2683 (0.01) | 0.7 | 102/102 |
| 0027 | 51/3023 (0.02) | 0.0 | 108/108 |
| 0028 | 0/1567 (0.00) | 0.0 | 120/120 |
| 0029 | 13/1082 (0.01) | 0.0 | 75/75 |
| 0030 | 43/989 (0.04) | 0.0 | 57/57 |
| Toplam | 130/10706 (0.01) | 0.1 | 582/582 |

Nedenler:
- Renk modeli bu kameralara taşınmıyor: işçi gövdesindeki en yüksek yelek oranının ortancası 0024, 0028 ve 0029'da 0.15-0.18, eşik 0.4.
- Boyut sınırı: rengi tutan 0030'da yelek lekesinin ortancası görüntünün 0.00015'i, alt sınır 0.001.
- **Makine maskesi genellemiyor:** iş makinesi görünmeyen 0024, 0028, 0029 ve 0030 dizilerinde de her karede (372/372) makine bulundu; örnek karelerde görüntünün %20-45'i makine sayıldı. Fotoğraf setindeki makine F1 0.85 yalnız içinde makine olan karelerde ölçüldü (`veri.buyuk_set` makinesiz kareleri atlıyor), yani makinesiz sahnedeki yanlış alarmı göstermiyor. Raporda 0.85 bu notla birlikte verilmeli.
- 0030'un 270. karesi kaynakta bozuk (alt kısmı gri).

Hareket denemesi (atılacak kod; yalnız geliştirme dizileri 0024, 0027, 0029; MOG2, geçmiş 1000 kare, ilk 100 kare ısınma):

| Dizi | Hareket + gevşek renk (0.05): bulma / yanlış alarm | Yalnız gevşek renk (0.10): bulma / yanlış alarm |
|---|---|---|
| 0024 | 0.77 / 1.3 | 0.34 / 42.6 |
| 0027 | 0.22 / 2.4 | 0.32 / 37.2 |
| 0029 | 0.47 / 0.2 | 0.90 / 17.3 |

Merkez ölçütü büyük lekelere cömert: aynı denemede IoU ≥ 0.3 ile bulma 0.20, 0.13 ve 0.23.

## Video son ölçüm: hareket + renk (2026-12-16)

Ayar 0024, 0027, 0029'da yapıldı; 0026, 0028, 0030'a sabitlenmiş ayarla bir kez bakıldı (bu dizilerde daha önce yalnız fotoğraf yönteminin başlangıç ölçümü ve nedenlerinin teşhisi yapılmıştı). İlk 100 kare ısınma, sonra her 10. kare. Ana ölçüt `olcum.birebir`: her tespit en fazla bir kişiyle eşleşir; birkaç kişiyi kapsayan leke bir kişi, parçalar bir doğru sayılır.

| Ayrılan dizilerin toplamı | Bulma | Kesinlik | F1 | İnsan dışı tespit / kare |
|---|---|---|---|---|
| Fotoğraf yöntemi | 0.01 | 0.41 | 0.02 | 0.3 |
| Yalnız hareket | 0.41 | 0.64 | 0.50 | 3.7 |
| **Hareket + renk (son hal)** | 0.37 | 0.73 | 0.49 | 2.2 |
| Hareket + renk + hafıza (50 kare) | 0.40 | 0.66 | 0.50 | 3.3 |

| Dizi (son hal) | Bölüm | Bulma | Kesinlik | F1 | IoU ≥ 0.3 bulma |
|---|---|---|---|---|---|
| 0026 | ayrılan | 0.33 | 0.72 | 0.45 | 0.20 |
| 0028 | ayrılan, yeni sahne | 0.50 | 0.69 | 0.58 | 0.37 |
| 0030 | ayrılan | 0.29 | 0.88 | 0.44 | 0.25 |
| 0024 | geliştirme | 0.91 | 0.54 | 0.68 | 0.34 |
| 0027 | geliştirme | 0.30 | 0.68 | 0.42 | 0.19 |
| 0029 | geliştirme | 0.27 | 0.87 | 0.42 | 0.24 |

Uyarı (makine alanı elle çizildi, Ayberk'in kontrolü bekleniyor; gerçek seviye insan kutularından hesaplandı): ölçülen karelerin hepsinde gerçek seviye "tehlike". Sistem 0026'da 51/92 karede uyarı verdi (31'i tehlike, 20'si dikkat), 0027'de 65/98 (56 ve 9). Güvenli kare bulunmadığı için yanlış uyarı oranı bu dizilerde ölçülemiyor.

Notlar:
- Kazancın neredeyse tamamı hareketten geliyor. Renk kontrolü F1'i değiştirmiyor; yanlış alarmı 3.7'den 2.2'ye indiriyor, karşılığında bulma 0.41'den 0.37'ye düşüyor.
- Hafıza net kazanç vermedi (bulma biraz artıyor, yanlış alarm da), varsayılan kapalı. Bu yüzden duran işçi kaçabiliyor; 0026'da vincin yanında duran yelekli işçi örnek karede bulunmadı.
- Yan yana işçiler tek leke oluyor: 0030'da insanların 0.82'si bir lekenin içinde, bire bir bulma 0.29. Yelek lekesine göre bölme denendi, geliştirme F1'i 0.504'ten 0.520'ye çıktı; kazanç küçük olduğu için eklenmedi.
- Yoldan geçen araçlar işçi sanılabiliyor (0026).
- Hız: 1280x720 karede ortalama yaklaşık 40 ms (tek iş parçacığı).

## Duran işçiler: kıpırtı birikimi (2026-12-16)

**Neden kaçıyorlardı:** 0027'de 25 kare önce ve sonrası içinde boyunun onda birinden az yer değiştiren işçilerin 0.19'u, boyundan fazla yer değiştirenlerin 0.76'sı bulunuyordu. Kaçanların 0.68'i hareket maskesinde hiç yoktu.

**Çözüm:** küçük hareketler 50 kare boyunca biriktirilir (`kipirdayanlar`). Bu yolla gelen leke daha güçlü yelek rengi ister. "Duran" = aynı pencerede boyunun dörtte birinden az yer değiştiren kişi.

| | Bulma | Kesinlik | F1 | Duran işçi bulma | İnsan dışı tespit / kare |
|---|---|---|---|---|---|
| Ayrılan, önce | 0.37 | 0.73 | 0.49 | 0.35 | 2.2 |
| **Ayrılan, sonra** | 0.44 | 0.70 | 0.54 | 0.48 | 3.2 |
| Geliştirme, önce | 0.45 | 0.62 | 0.52 | 0.43 | 3.1 |
| Geliştirme, sonra | 0.49 | 0.59 | 0.54 | 0.52 | 4.2 |

Ayrılan diziler (sonra): 0026 F1 0.52 (duran 0.27 → 0.42), 0028 F1 0.61 (0.41 → 0.53), 0030 F1 0.43 (0.67, değişmedi; öncesi 0.44).
Uyarı verilen kare: 0026'da 51 → 55 / 92, 0027'de 65 → 73 / 98. 0026'dakilerin hepsinde, 0027'de 69'unda uyarı gerçek bir kişiye denk geliyor.

**Ölçüm notu:** ayrılan dizilere bu değişiklikle ikinci kez bakıldı. Ayar yalnız geliştirme dizilerinde seçildi ve ölçümden önce commit'lendi, ama "yalnız bir kez bakıldı" artık denemez.

**Denenip eklenmeyenler (geliştirme, ortalama F1; başlangıç 0.504, seçilen 0.515):** bulunan işçiyi arka plana öğretmemek 0.472; renk şartı sıkılaştırılmamış birikim 0.35-0.45 (sallanan bitkiler); son tespit yerlerini tutan iz haritası en iyi 0.520 (kazanç küçük, ek karmaşıklık); canlı turuncu-sarıyı da kanıt saymak 0.516.

**Kalan sınırlar (0027, vincin yanı):** koyu giysili kişinin kıpırtısı görülüyor ama yelek rengi yok; turuncu yelekli ise bulunmadığı karelerin çoğunda neredeyse hiç kıpırdamıyor. Sallanan vinç kolu bazen işçi sanılıyor (0026). Hız yaklaşık 60 ms / kare (önce 40 ms).

## Fotoğrafta makine kutusu fazla geniş (2026-12-16)

Seçilen 24 karede makine kutusu ortanca olarak resmin 0.95'ini kaplıyor (etiketlerde 0.35); 19 karede resmin 0.8'inden büyük. Makine maskesinin ortanca 0.48'i etiketli makinenin dışında (toprak, koyu pantolon, gökyüzü). Bu yüzden yelek bulunan 20 karenin hepsi "tehlike" çıkıyor, "uzak" etiketliler de dahil. IoU ≥ 0.3 ölçütü bunu gizliyor; makine F1 0.85 bu notla birlikte verilmeli.

### Düzeltme: makine tonu sarıyla sınırlandı (2026-12-16)

**Neden:** renk modeli eğitilirken etiket kutusunun içindeki her piksel makine sayıldı; toprak, koyu ve gri tonlar da öğrenildi. Etiket dışına taşan piksellerin 0.55'i soluk (S < 80), 0.58'i sarı dışı tondaydı (ayar seti, 100 kare; gruplar örtüşür).
**Çözüm:** `Ayar.makine_renk`: ton 8-35, doygunluk en az 40. Ayar setinde seçildi, ölçümden önce commit'lendi.

| Ayrılan set (107 kare, 115 makine) | Önce | Sonra |
|---|---|---|
| F1, IoU ≥ 0.3 | 0.85 | 0.86 |
| F1, IoU ≥ 0.5 | 0.71 | 0.73 |
| Kutu alanı / gerçek (ortanca) | 1.59 | 1.02 |
| Makinesiz CrowdTrack karesinde makine bulma (0024, 0029) | 20/20 | 0/20 |

Yelek sonuçları değişmedi. 24 karede uyarı: 19 tehlike, 1 dikkat, 4 belirsiz. Uyarı uyuşması yine 17/24; "uzak" etiketli 5 karenin hiçbiri doğru çıkmıyor.

Kalan sınırlar: sarımsı toprak, sarı baret ve bazen ten makine sayılabiliyor; resimdeki uzaklık derinliği bilmiyor (arkadaki makine yakın görünüyor). Daha sıkı doygunluk, küçük parçaları atma ve daha yüksek eşik ayar setinde F1'i düşürdü.

## Etiketleme ve makinenin elle çizilmesi (2026-12-17)

**Etiket sonucu değiştiriyor mu?** Yalnız train bölümünde denendi (yarısı öğrenme, 300 kare ölçüm). Yelek F1 (IoU 0.3): 24 kare 0.36, 494 kare 0.43, GrabCut ile taklit edilen piksel boyama 0.43, ölçüm kareleri de öğretilince 0.44. Makine F1 (IoU 0.5): 21 kare 0.37, 430 kare 0.40, boyama 0.28 (makinede taklit boyama kaba).

**Makine başarısı boyuta bağlı** (F1, IoU 0.5):

| Makinenin kapladığı alan | Ayrılan set, en büyük makine (107 kare) | Train, ortanca makine (300 kare) |
|---|---|---|
| %25'ten küçük | 0.12 | 0.14 |
| %25-50 | 0.68 | 0.43 |
| %50'den büyük | 0.92 | 0.78 |
| Toplam | 0.73 | 0.42 |

Ayrılan setteki makineler daha büyük olduğu için 0.73 tek başına iyimserdir.

**Elle çizim:** `alan_ciz.py` ile çizilen alan makine maskesinin yerine geçer (`isle(goruntu, ayar, alanlar)`). 24 karede çizim yerine onaylı makine kutuları verildiğinde uyarı uyuşması değişmedi: 17/24, uzak kareler 0/5. Dört taslak çizimde iki uzak kare (1331, 2028) "tehlike"den "dikkat"e indi; ikisi de hâlâ "güvenli" değil. Kalan nedenler: derinlik bilgisi yok, yelek sanılan turuncu araç ve bariyerler, bulunamayan yelekler. Gerçek çizimlerle ölçüm Ayberk'in çizimini bekliyor.

## Makine üstü kamera (2026-12-17)

Ana kullanım değişti (Ayberk'in kararı): kamera ekskavatörün üstünde, makine aranmıyor. Uyarı, yelek boyundan hesaplanan kameraya uzaklığa göre veriliyor: `uzaklık = odak * 0.6 * görüntü yüksekliği / yelek yüksekliği`, tehlike 3 m, dikkat 6 m. `odak = 1` yaklaşık 53 derece dikey görüş açısı demektir; kalibrasyon yapılmadı, metreler yaklaşıktır. En büyük yelek sınırı 0.2'den 0.35'e çıktı (yakın işçi eleniyordu; ayar setinde tehlike yakalama 341 → 348/427).

Gerçek seviye, etiketli yelek boyundan aynı formülle çıkarıldı; yani ölçülen şey gerçek metre değil, yeleği bulma ve boyunu doğru alma başarısıdır. Ayrılan set, 207 fotoğraf:

| Gerçek | tehlike | dikkat | güvenli | işçi yok |
|---|---|---|---|---|
| tehlike (121) | 96 | 12 | 3 | 10 |
| dikkat (7) | 2 | 2 | 3 | 0 |
| güvenli (2) | 0 | 1 | 0 | 1 |

- Yakın işçi olan 121 fotoğrafın 108'inde uyarı (tehlike ya da dikkat) çıktı (0.89).
- İnsan etiketi olmayan yerde uyarı: 17/207 fotoğraf.
- Yelekli karelerin 121/130'u "tehlike" olduğu için genel doğruluk (98/130 = 0.75) yanıltıcıdır: her kareye "tehlike" demek 0.93 verirdi. Uzak işçi için veri yetersiz.
- Yelek etiketi olmayan karelerdeki uyarıların çoğu etiketlenmemiş yelek, turuncu giysi ya da barettir; bu yüzden "boş yerde uyarı" insan kutusuna göre sayılıyor.
- Sınırlar: yeleksiz kişi bulunmaz; eğilen, yarısı görünen ya da yeleği parçalanan işçi olduğundan uzak görünür; 360 derece görüntünün bükülmesi hesaba katılmıyor.

Elle çizilen makine alanlarıyla (Ayberk, 23 kare; 1 karede kutu) uyarı uyuşması 17/24, otomatikle aynı.

## Kabin videosu denemesi (2026-12-17)

Ekskavatör kabininden çekilmiş 80 saniyelik bir YouTube videosu (Supercar Blondie, V7kI11Qv1_E) `demo.py` ile işlendi. Etiket yok, sonuçlara gözle bakıldı; başarı oranı değildir. Lisansı belirtilmediği için video depoya konmadı (`veri/ham/kabin/`).

- 4-7 m civarındaki fosforlu kıyafetli işçilerin çoğu bulunuyor, çoğunlukla "dikkat" çıkıyor. Kadraj kenarındaki ve kolun arkasındaki işçi bazen kaçıyor.
- 2,5 saniyede bir bakılan 33 karede 5 "tehlike" çıktı, hepsi yanlış: 4'ü çimen, 1'i ekskavatörün kolu. Sarı-turuncu römorkta da küçük yanlış kutular var.
- Kıyafet pantolonla birlikte fosforlu olduğunda kutu büyüyebiliyor ve işçi olduğundan yakın görünüyor.
- Ayar bu videoya göre değiştirilmedi.

### Uzaklık yumuşatma

Videoda her işçinin uzaklığı son yarım saniyenin ortancasıdır; son 5 karenin ortancası daha yakınsa o kullanılır (yaklaşmaya çabuk, uzaklaşmaya yavaş tepki). Kabin videosu, 30 kare/sn:

| | Kareler arası ortalama fark | 0,5 m üstü sıçrama | Seviye değişimi |
|---|---|---|---|
| Net parça, önce | 0,25 m | %14,3 | 4 |
| Net parça, sonra | 0,06 m | %2,7 | 4 |
| Tam video, önce | 0,30 m | %12,2 | 190 |
| Tam video, sonra | 0,14 m | %5,9 | 150 |

Bu yalnız titremeyi ölçer; gerçek uzaklık bilinmediği için doğruluk ölçülmedi. Yanlış "tehlike" kareleri azalmadı (217 → 228). Fotoğraf sonuçları değişmedi.

Gazebo için aday yöntem: kamera yüksekliği ve eğiminden yer düzlemiyle uzaklık, yelek boyu yöntemiyle gerçek uzaklığa karşı karşılaştırılacak.

### Çimen ve makine kolu süzgeci

`yelek_disi` yalnız kamera modunda çalışır:

- **Çimen:** yan kenara değen, en/boy > 0,9, ton ≥ 36, parlaklık < 215 ve içinde yelek rengi (ton < 30 ya da parlaklık ≥ 235) %5'ten az. Loş fotoğrafta (ön işleme uygulanınca) kapalıdır.
- **Kol:** en/boy < 0,3, ton < 24, parlaklık sapması < 9.

| | Önce | Sonra |
|---|---|---|
| Kabin videosu, tehlike karesi (2403 karede) | 228 | 64 |
| Ayar, yakın işçide uyarı | 392/427 | 391/427 |
| Ayar, boş yerde uyarı | 86 | 82 |
| Test, yakın işçide uyarı | 108/121 | 108/121 |
| Test, boş yerde uyarı | 17 | 17 |

- Sınırlar bu videoya bakılarak seçildi; videodaki düşüş bağımsız bir sonuç değildir.
- %5 şartı, test setindeki bir hata görülünce eklendi: ilk sürüm ağaçla birleşen üç yakın işçiyi siliyordu. Test seti bu süzgeç için tamamen bağımsız sayılmaz.
- Fotoğraflarda belirgin kazanç yok. Videoda kalan tehlike kareleri çoğunlukla üst üste görünen iki işçi ve işçiyle birleşen kol.

## Gazebo: uzaklık hatası (2026-12-17)

`gazebo/olc.py`: 4 kamera, 9 uzaklık (1,5-8 m), 5 açı, iki duruş; toplam 360 konum, tek kare, yumuşatmasız.

| | Bulunan | Yöntem | Ort. hata | Seviye doğru | Olduğundan güvenli |
|---|---|---|---|---|---|
| Ayakta | 171/180 | yelek boyu | 0,94 m | %78 | %2 |
| | | yerden | 0,19 m | %99 | %1 |
| Eğilen | 167/180 | yelek boyu | 0,72 m | %73 | %22 |
| | | yerden | 0,98 m | %89 | %0 |

- Eğilen işçide yerden yöntemi yaklaşık 1 m yakın gösteriyor; hata güvenli yönde.
- Oranlar yalnız yeleğin bulunduğu konumlardandır.
- Bulunamayan 22 konumun hepsi ön kamerada. 21'inde işçi ekskavatörün kolunun arkasında tamamen ya da büyük ölçüde gizli, 1'inde (eğilen, 2,5 m) yelek kısmen kovanın arkasında. Hiçbirini başka kamera da görmüyor: kolun arkası kör nokta.
- Koşullar elverişli: zemin düz, kamera yüksekliği ve eğimi tam biliniyor, yelek altı sahnede de formülde de 0,9 m, yelek malzemesi hafif ışıyor. Gerçek sahada hata daha büyük olur.

### Görselleştirilmiş sahne (2026-12-17)

Yukarıdaki tablo eski, düz renkli sahnenindir. Doku, gökyüzü, ayrıntılı ekskavatör ve işçi modelleri eklendikten sonra aynı 360 konum yeniden ölçüldü; işçi bulma kodu ve eşikler aynı.

| | Bulunan (eski → yeni) | Yöntem | Ort. hata | Seviye doğru | Olduğundan güvenli |
|---|---|---|---|---|---|
| Ayakta | 171 → 171/180 | yelek boyu | 0,94 → 0,90 m | %78 → %82 | %2 → %2 |
| | | yerden | 0,19 → 0,19 m | %99 → %99 | %1 → %1 |
| Eğilen | 167 → 168/180 | yelek boyu | 0,72 → 0,74 m | %73 → %69 | %22 → %29 |
| | | yerden | 0,98 → 0,97 m | %89 → %89 | %0 → %0 |

- Eski eğilen işçi modelinin kolu yoktu. Yeni modelde kollar yeleğin bir kısmını örtüyor, yelek boyu yöntemi bu yüzden işçiyi daha uzak sanıyor.
- İlk yeni model yuvarlak yelekliydi ve iki ayakta konumu kaybettirdi; yelek eski ölçüsüne yakınlaştırılınca ikisi de bulundu. Sahne bu ölçüme bakılarak düzeltildi, bağımsız bir sınama değildir.
- İşçisiz sahnede 10 denemede dört kamerada da yanlış bulma yok.
