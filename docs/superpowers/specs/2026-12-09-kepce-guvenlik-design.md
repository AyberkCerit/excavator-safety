# Kepçe Çevresinde Çalışan Güvenliği: Renk Tabanlı Segmentasyon (Tasarım)

**Tarih:** 2026-12-09 · **Ders:** YZMSEC301 Görüntü İşleme, dönem projesi (50 puan) · **Öğrenci:** Ayberk Cerit (bireysel) · **Durum:** taslak, onay bekliyor

## 1. Amaç ve neden

Şantiye görüntülerinde reflektif yelekli çalışanları ve kepçeyi (sarı ya da turuncu gövdeli) arka plandan ayırmak, ikisi birbirine yaklaştığında görüntü üzerinde uyarı vermek. Bunu yalnız dersin klasik yöntemleriyle yapmak.

Neden: dersin dönem projesi (hoca konuyu mail üzerinden onayladı). Ayrıca TÜBİTAK 2209-B otonom kepçe başvurusunun algı tarafına ilk adım. Ayberk bu sistemin gerçek bir makineye takılabilir olduğunu göstermek istiyor. Sunumu bu yüzden en sonda Gazebo sahnesiyle bitirmek hedefleniyor.

## 2. Hedefler, kapsam dışı, başarısızlık

**Hedefler**
- Değerlendirme formundaki asgari unsurların hepsini karşılayan, tekrar üretilebilir bir işlem akışı.
- Etiketli bir alt kümede yelek ve makine tespitinin sayıyla ölçülmesi, ön işlemenin etkisinin karşılaştırılması.
- Sunumda canlı çalışan demo (önce gerçek görüntüler, en son Gazebo).

**Kapsam dışı:** derin öğrenme (YOLO vb.), video üzerinde nesne takibi, gerçek metre cinsinden mesafe, kepçe kolunun hareketine göre değişen tehlike bölgesi.

**Başarısızlık sayılacaklar (çalışsa bile)**
- Ayberk'in sunumda açıklayamayacağı kod ya da yöntem (formda puan kaybı olarak yazıyor).
- Gazebo yüzünden ana akışın, raporun ya da karşılaştırmaların yetişmemesi.
- Formdaki zorunlu bileşenlerden birinin eksik kalması.

## 3. Kısıtlar

- **Form, asgari unsurlar:** en az 3 farklı görüntü ya da küçük bir set; en az bir yoğunluk/histogram işlemi; en az bir yumuşatma/keskinleştirme filtresi; en az bir kenar ya da morfoloji işlemi; en az bir segmentasyon yöntemi; orijinal/işlenmiş karşılaştırması; yöntem gerekçesi; en az 3 yorum; çalışır ve tekrar üretilebilir kod.
- **Teslim:** kaynak kod ya da notebook, kullanılan görüntüler, en fazla 2-3 sayfa rapor. Sunum 14. veya 15. hafta, yaklaşık 4 dk anlatım/canlı gösterim + 2 dk soru, en fazla 3 slayt. **Kesin tarih Ayberk tarafından teyit edilecek.**
- **Mailde verilen söz:** akış sırası (aşağıdaki 5. bölüm), Python + OpenCV, en az 3 görüntü, karşılaştırmalı sunum, Gazebo'da kepçeli sahnede gösterim.
- **Ortam:** Ubuntu, miniconda `python3`, OpenCV 5.0.0, NumPy 2.5, matplotlib, Jupyter. `pandas`/`pyarrow`/`pytest` kurulu değil. Gazebo kurulu değil.
- **Kod üslubu (Ayberk'in tercihi):** yorum satırı yok ya da en fazla 2-3 kelime, docstring yok. Fonksiyon ve değişken adları Türkçe olabilir. Kodu kimin yazacağı süreç içinde Ayberk'in isteğine göre belirlenecek. Ayberk'in okuyup açıklayabilmesi her durumda şart.

## 4. Yaklaşımlar

| | Yapı | Artı | Eksi |
|---|---|---|---|
| A | Tek notebook | Alışık olunan yapı, rapor görselleri kolay | Demo ve Gazebo için kod kopyalanır, notebook çok uzar |
| **B (seçildi)** | Ortak modül (`pipeline.py`) + analiz notebook'u + `demo.py` | Aynı fonksiyonlar notebook, demo ve Gazebo'da kullanılır; her adım tek başına okunur ve anlatılır | Birkaç dosyalık yapıyı tanımak gerekir |
| C | HSV kaydırıcılı canlı arayüz | Sunumda göze hoş gelir | Tek başına tekrar üretilebilir akış değil; B'ye ek olarak sonradan konabilir |

Ayberk B'yi seçti (2026-12-09).

**Makine rengi için** (2026-12-09): yalnız sarı (dar, mailde yazan), birden fazla renk profili, makine üstü kamera ve arka plan çıkarma (MOG2; sabit kameralı video ister, kapsam dışı) düşünüldü. Ayberk profil listesi (sarı + turuncu) ile Gazebo'da makine üstü kamera modunun birleşimini seçti.

## 5. İşlem akışı

Her adım `pipeline.py` içinde ayrı bir fonksiyon. Girdi BGR görüntü, çıktı bir sonraki adımın girdisi. Sağdaki sütun, adımın formda hangi unsuru karşıladığını gösterir.

| # | Adım | Ne yapar | Form unsuru |
|---|---|---|---|
| 1 | İnceleme | Boyut, kanal, V kanalının histogramı, ortalama parlaklık ve standart sapma | Görüntünün incelenmesi, histogram analizi |
| 2 | Ön işleme | Loşsa gama (γ<1), kontrastı düşükse histogram eşitleme. **Yalnız HSV'nin V kanalına** uygulanır, böylece renk tonu bozulmaz. Karar 1. adımın ölçülerine göre otomatik verilir. | Yoğunluk/histogram işlemi |
| 3 | Gaussian filtre | Gürültü azaltma (başlangıç 5x5) | Yumuşatma filtresi |
| 4 | HSV eşikleme | İki maske: yelek (fosforlu sarı-yeşil ve turuncu) ve makine. Makine rengi sabit değil, bir **renk profili listesi**: başlangıçta sarı ve turuncu. Her profilin maskesi ayrı çıkarılıp birleştirilir. Eşikler etiketli kutuların içindeki piksellerin ton histogramından çıkarılır, tahminle değil. | Segmentasyon (eşikleme) |
| 5 | Morfoloji | Opening küçük lekeleri siler, closing delikleri kapatır. Çekirdek boyutu görüntü boyutuna göre. | Morfolojik işlem |
| 6 | Bileşen ve şekil filtresi | Bağlantılı bileşenler; alan ve en-boy oranıyla yelek ile makine ayrılır (makine büyük leke, yelek küçük ve dikey). Sarı makine ile sarı-yeşil yeleğin, turuncu makine ile turuncu yeleğin HSV'de çakışmasına çözüm. | Segmentasyon (bölge) |
| 7 | Watershed | Yan yana duran ve tek leke olmuş yelekleri ayırır (distance transform ile işaretleyiciler) | Segmentasyon (watershed) |
| 8 | Mesafe ve uyarı | Makine maskesinin tersine distance transform uygulanır; her yelek bileşenindeki en küçük değer, makineye en kısa piksel mesafesidir. Mesafe yelek kutusunun yüksekliğine bölünür ve ölçekten bağımsız hale gelir. İki eşik: "dikkat" ve "tehlike". | Probleme özgü çıktı |
| 9 | Çizim | Kutular, en yakın noktalar arası çizgi, renkli uyarı yazısı | Karşılaştırmalı gösterim |

Ölçek normalizasyonu ve eşiklerin sayısal değerleri veriyle ayarlanır (kurucunun kararı, 9. bölüm).

## 6. Veri

- **Kaynak:** Hugging Face `Francesco/construction-safety-gsnvb` (1,2 bin görüntü; person, vest, helmet, no-vest, no-helmet etiketleri) ve `Francesco/excavators-czvg9` (2,7 bin görüntü; excavators, dump truck, wheel loader etiketleri). İkisi de Roboflow 100'den, 640x640, COCO kutuları, parquet olarak indirilebilir. Lisans etiketi "cc"; tam lisans dataset kartından doğrulanıp rapora yazılacak.
- **Sorun:** Hiçbir sette insan ve makine birlikte etiketli değil.
- **Çözüm:** İki setten insan ve makinenin aynı karede göründüğü **15-30 kare** elle seçilir. Seçimde ışık çeşitliliği gözetilir: aydınlık, gölgeli, loş. Sarı ve turuncu gövdeli makineler alınır, her iki renkten yeterli örnek olacak şekilde. Beyaz, mavi ya da kirden rengi seçilmeyen makineler kapsam dışında kalır ve rapora sınırlılık olarak yazılır. Etiket notu: excavators setinde aynı sınıf "excavators" ve "EXCAVATORS" diye iki kez geçiyor, ikisi tek sınıf sayılır. Seçilen karelerde eksik sınıfın kutuları elle eklenir (küçük bir JSON dosyası). İsteğe bağlı olarak Ayberk'in kendi fotoğrafları eklenir.
- **Eşik ayarı ile ölçüm ayrı tutulur:** seçilen kareler ikiye bölünür. HSV eşikleri bir yarıdan çıkarılır, başarı diğer yarıda ölçülür.
- MOCS (ikisi de etiketli) erişim talebi gerektirdiği için plana dahil değil.

## 7. Ölçüm ve karşılaştırma

- **Renk profili:** Sarı ve turuncu makineler için sonuçlar ayrı raporlanır (turuncu makine-turuncu yelek çakışmasının etkisi görünsün diye).
- **Tespit:** Her yelek/makine bileşeninin kutusu etiket kutusuyla eşleştirilir (IoU ≥ 0,3). Sınıf başına isabet (recall) ve kesinlik (precision) hesaplanır.
- **Uyarı:** Elle işaretlenen "yakın/uzak" durumu ile sistemin verdiği uyarının uyuşması.
- **Ablasyon:** Ön işleme açık/kapalı ve watershed açık/kapalı iken aynı ölçümler tekrarlanır. Rapordaki "en az üç bulgu" buradan çıkar.
- **Görsel:** Her örnek için orijinal, maskeler, temizlenmiş maskeler ve sonuç yan yana panel halinde.

## 8. Kod yapısı ve araçlar

```
Proje/
  pipeline.py        # akış fonksiyonları
  veri.py            # parquet indirme, kare seçme, etiket okuma
  olcum.py           # IoU, isabet/kesinlik, ablasyon
  demo.py            # görüntü/klasör (sonra Gazebo kamerası) üzerinde çalıştırma
  analiz.ipynb       # inceleme, karşılaştırma görselleri, rapor figürleri
  tests/             # sentetik görüntülerle pytest
  veri/              # seçilen kareler + elle eklenen etiketler (json)
  cikti/             # üretilen görseller
  rapor/             # 2-3 sayfa rapor + 3 slayt
  docs/superpowers/  # tasarım ve plan
```

- `Proje/` yerel bir git deposu olur (superpowers'ın plan ve dal akışı için). GitHub'a gönderim yalnız Ayberk isterse.
- Kurulacaklar: `pandas`, `pyarrow` (parquet), `pytest`.
- **Testler** sentetik görüntülerle yazılır: bilinen renkte kare çizilip maskenin doğru alanı verdiği, iki kare arasındaki mesafenin bilinen değere eşit çıktığı, dokunan iki dairenin watershed ile ayrıldığı gibi. Gerçek görüntülerin başarısı testle değil 7. bölümdeki ölçümle izlenir.

## 9. Gazebo gösterimi (en son, isteğe bağlı)

- Ana akış, ölçümler ve rapor bittikten sonra başlanır.
- Basit sahne: sarı kepçe (hazır model ya da basit şekillerden) ve yelekli insan figürü. Kamera görüntüsü `demo.py`'deki akışa verilir. İnsan kepçeye yaklaştırılınca uyarının değiştiği gösterilir.
- İki gösterim modu:
  - **Dış kamera modu:** sahneye sabit bir kamera bakar, ana akış olduğu gibi çalışır (makine renk profiliyle bulunur).
  - **Makine üstü kamera modu:** kamera kepçenin üstüne takılıdır. Makinenin görüntüdeki yeri sabit olduğu için renkle aranmaz. Tehlike bölgesi görüntüde sabit bir çokgendir (dikkat ve tehlike için iki çokgen). Yalnız yelek tespiti çalışır, yelek çokgene girince uyarı verilir. Renk sınırlılığını ortadan kaldırır ve "gerçek makineye takılınca böyle çalışır" fikrini gösterir. `pipeline.py`'de küçük bir ek fonksiyon (çokgen içi kontrol).
- Makine üstü mod veri setlerindeki dışarıdan çekilmiş fotoğraflara uymadığı için yalnız Gazebo'da kullanılır; ölçüm tablosuna girmez.
- Sim ışığında HSV eşikleri farklı olabilir; gerekirse sim için ayrı eşik profili.
- **Yedek:** yetişmezse ya da sınıfta çalışmazsa kayıtlı sim videosu, o da yoksa gerçek görüntülerde canlı demo.
- Gazebo sürümü, ROS gerekip gerekmediği ve model kaynağı bu aşamada araştırılacak; şimdiden karar yok.

## 10. Rapor ve sunum

- **Rapor (2-3 sayfa):** problem ve veri, akış ve her adımın gerekçesi, ölçüm tablosu, karşılaştırma paneli, en az 3 bulgu, sınırlılıklar (makine renk profiline bağlı: sarı ve turuncu dışındakiler görülmez; gerçek mesafe değil piksel mesafesi; yeleksiz çalışan görülmez). Makine üstü kamera modu, renk sınırlılığının bir çözümü olarak anlatılır.
- **Sunum (4+2 dk, ≤3 slayt):** problem → akış → canlı demo → Gazebo (önce dış kamera, sonra makine üstü kamera modu).

## 11. Kurucuya bırakılanlar (veriyle ayarlanacak)

- HSV aralıklarının sayısal değerleri, morfoloji çekirdek boyutları, şekil filtresi eşikleri.
- Gama/eşitleme karar eşikleri (ortalama parlaklık ve standart sapma sınırları).
- Makine üstü modda çokgenlerin şekli ve boyutu (sahneye göre elle).
- Mesafe normalizasyonu için yelek yüksekliğinin yeterli olup olmadığı, "dikkat" ve "tehlike" eşikleri.
- Kare seçiminde ışık çeşitliliğinin nasıl dengeleneceği.

## 12. Açık sorular

- Sunumun kesin tarihi (14. mü 15. hafta mı). Plan bu tarihe göre geriye doğru dağıtılacak.

## Değişiklik (2026-12-09): ayar ve ölçüm büyük setlere taşındı

İlk ölçümde yelek isabeti %15 çıktı. Teşhis: 12 karelik ayar bölümü eşikleri ezberliyordu, ayrıca reflektör şeritler yelekleri parçalıyordu. Ayberk'in onayıyla:

- **Yelek tespiti** construction-safety setinde ayarlanır (train, 988 kare) ve ölçülür (valid + test, 207 kare, 268 yelek).
- **Makine tespiti** excavators setinde ayarlanır (train) ve ölçülür (valid + test). Yalnızca sarı gövdeli makinesi olan, kamyonsuz kareler (861 / 107).
- Seçilen 24 kare iki büyük setten de çıkarılır ve yalnızca **uyarı** (mesafe) ölçümüne kalır.
- Ayar setinin yarısından renk modeli (histogram geri izdüşümü) kurulur, diğer yarısından 300 karede parametreler taranır. Son model, ayar setinin tamamından kurulur.
- Yeni adımlar: parça birleştirme (boyut süzgecinden önce), histogram geri izdüşümü.
- Yeni ölçüt: **çalışan bulundu** (tespit ile gerçek yelek kutusunun merkezlerinden biri ötekinin içinde). Kutu örtüşmesi ölçütüyle (IoU ≥ 0.3) birlikte raporlanır.
- Seçilen 24 kareye eşik ayarı sırasında iki kez bakıldı; raporda belirtilir.

## Değişiklik (2026-12-16): sabit kamera videosu için hareket + renk

Ayberk'in kararı: notebook bekler, önce video. Fotoğraf yöntemi CrowdTrack videolarında insanların 0.01'ini buldu. Ayberk'in onayladığı tasarım:

1. **Hareket:** MOG2 arka plan çıkarma, gölgeler atılır. İlk kareler ısınma, çıktı verilmez.
2. **Renk kontrolü:** hareketli lekede yelek modeline gevşek eşikle uyan yeterli piksel varsa işçi adayı.
3. **Kısa hafıza:** hareketi biten aday, bulunduğu yerin görüntüsü değişmediği sürece sınırlı sayıda kare tutulur.
4. **Makine alanı:** her sabit sahnede bir kez elle çizilen çokgen. Makine renk maskesi videoda kullanılmaz (makinesiz 372 karenin hepsinde makine buldu).
5. **Uyarı:** işçi ile makine alanı arasındaki uzaklık, kişi yüksekliğine bölünür.
6. **Ölçüm:** ayar 0024, 0027, 0029; son ölçüm 0026, 0028, 0030, bir kez. 0026 ile 0027 ve 0029 ile 0030 aynı yerden; tamamen yeni sahne yalnız 0028.

Değerlendirilen öteki yollar: renk modelini kameralara göre yeniden eğitmek (yelek etiketi yok, her kamerada tekrar gerekir); yalnız renk eşiğini gevşetmek (kare başına 17-43 yanlış alarm).

Sınırlar: yalnız sabit kamera; uzun süre kıpırdamayan işçi kaybolur; yan yana işçiler tek leke olabilir.

**Ek (2026-12-16, Ayberk "duran işçileri çöz" dedi):** 3. maddedeki hafızanın yerini *kıpırtı birikimi* aldı. Küçük hareketler 50 kare boyunca biriktirilir; hareket kanıtı zayıf olduğu için daha güçlü yelek rengi (0.05 yerine 0.15) istenir. Hafıza kodu duruyor, varsayılan kapalı.

## Değişiklik (2026-12-17, Ayberk'in kararı)

Ana kullanım makine üstü kameradır. Makine bulunmaz, kamera makine kabul edilir. Uyarı, yelek boyundan hesaplanan kameraya uzaklıkla verilir (`mod="kamera"`, `demo.py` varsayılanı). Dışarıdan bakan kamera (`mod="dis"`) ve elle çizilen makine alanı karşılaştırma için durur.

## Gazebo tasarımı (2026-12-17, Ayberk onayladı)

- Gazebo Jetty (gz sim 10), ROS yok; görüntü `gz.transport` ile Python'a gelir.
- Basit şekillerden sarı ekskavatör; üstünde dört yöne bakan dört kamera (360 derece), ekranda 2x2 görüntü ve tek genel uyarı.
- 2-3 yelekli işçi; biri makineye yürür, uyarı güvenli → dikkat → tehlike değişir.
- Uzaklık: kamera yüksekliği ve eğimi bilindiği için yelek altının yere göre yeri (`yerden_uzaklik`); yelek boyu yöntemi karşılaştırma için kalır. Gerçek uzaklığa karşı hata, ayakta ve eğilen işçiyle ölçülür.
- Elenen seçenek: tek kamera (sade, ama yan ve arka kör kalır).
- Yedek: gösterimin kaydedilmiş videosu.
- Yelek malzemesi hafif ışır; gerçek fosforlu kumaşı taklit eder, raporda belirtilir.
