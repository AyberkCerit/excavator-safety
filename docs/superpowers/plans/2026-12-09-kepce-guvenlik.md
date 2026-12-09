# Kepçe Çevresinde Çalışan Güvenliği: Uygulama Planı

> **Ajan için:** Uygularken superpowers:executing-plans (önerilen, aşağıda gerekçe) ya da superpowers:subagent-driven-development kullan. Adımlar `- [ ]` kutularıyla takip edilir.

**Bağlam:** YZMSEC301 dönem projesi (50 puan, bireysel, hoca konuyu onayladı). Tasarım 2026-12-09'da onaylandı. Bu plan tasarımı görevlere böler. Onaydan sonra bu dosya `Proje/docs/superpowers/plans/2026-12-09-kepce-guvenlik.md` olarak depoya da kopyalanır.

**Hedef:** Şantiye fotoğraflarında yelekli çalışanı ve sarı/turuncu kepçeyi klasik yöntemlerle ayırıp aralarındaki mesafeye göre uyarı veren, ölçülmüş ve rapora hazır bir akış.

**Mimari:** Akışın her adımı `pipeline.py` içinde ayrı bir fonksiyon. `isle()` hepsini sırayla çağırır. Notebook (analiz), `demo.py` (canlı gösterim) ve ileride Gazebo aynı `isle()`'yi kullanır. Veri `veri.py`, ölçüm `olcum.py` içinde.

**Araçlar:** miniconda `python3`, OpenCV 5.0.0, NumPy 2.5, matplotlib, Jupyter/nbclient; yeni kurulacaklar: `pandas`, `pyarrow`, `pytest`.

**Tasarım:** `/home/ayberk/Okul/3-1/Görüntüİşleme/Proje/docs/superpowers/specs/2026-12-09-kepce-guvenlik-design.md`

## Genel Kısıtlar

- Proje kökü: `/home/ayberk/Okul/3-1/Görüntüİşleme/Proje/`, yerel git deposu. GitHub'a gönderim yok (Ayberk istemedikçe).
- Commit mesajları İngilizce, Conventional Commits (`feat:`, `test:`, `docs:`, `chore:`).
- Kodda yorum yok ya da en fazla 2-3 kelime (`# Giriş`, `# Maske`); docstring yok. Fonksiyon ve değişken adları Türkçe (ASCII: `yelek`, `makine`, `esik`).
- Görüntüler fonksiyonlar arasında **BGR `uint8`**, maskeler **`uint8` 0/255**, kutular **`(x, y, w, h)` int** olarak dolaşır.
- OpenCV HSV ölçeği: H 0-179, S ve V 0-255.
- Derin öğrenme yok. Formdaki asgari unsurların her biri en az bir fonksiyonla karşılanır.
- Ayberk kodu okuyup açıklayabilmeli. Her görev bitince o görevin fonksiyonları sohbette kısaca anlatılır. Ayberk yazmak istediği fonksiyonu söylerse o fonksiyon iskelet + test olarak bırakılır, gövdeyi o yazar.
- Rapordaki yorumlar ve sonuçlar Ayberk'in kendi cümleleri (form şartı). Claude taslak yapı, tablo ve figür hazırlar.

## Dikkat Edilecekler (testlerle sabitlendi)

1. **Boş sahne:** makine ya da yelek bulunamazsa `isle()` çökmez, `genel_seviye == "belirsiz"` döner, çizimde "makine/yelek bulunamadı" yazar. (Görev 7)
2. **Gri, tek kanallı ya da alfa kanallı girdi:** `demo.py` ve `isle()` girişte BGR'ye çevirir. (Görev 7)
3. **Çözünürlük:** çekirdek boyutu ve alan eşikleri görüntü boyutuna oranlıdır. Aynı sahnenin 640 ve 1280 pikselli hali aynı uyarı seviyesini verir. (Görev 7)
4. **Kabindeki operatör:** makine bileşeniyle büyük ölçüde çakışan yelek, yelek sayılmaz ve uyarı tetiklemez. (Görev 4)
5. **Okunamayan dosya:** `demo.py` klasördeki bozuk dosyayı atlar, uyarı yazar, devam eder. (Görev 7)

---

### Task 1 (Görev 1): Kurulum ve veri indirme (`veri.py`)

**Dosyalar:** oluştur `Proje/.gitignore` (`veri/ham/`, `cikti/`, `__pycache__/`, `.ipynb_checkpoints/`), `Proje/veri.py`, `Proje/tests/test_veri.py`, `Proje/tests/conftest.py` (proje kökünü `sys.path`'e ekler).

**Arayüz (üretir):**
- `SINIF_ESLE: dict[str, str]`: `"excavators"` ve `"EXCAVATORS"` → `"makine"`, `"dump truck"` → `"kamyon"`, `"wheel loader"` → `"yukleyici"`, `"vest"` → `"yelek"`, `"person"` → `"insan"`, `"helmet"` → `"baret"`; diğerleri atlanır.
- `@dataclass Kayit: kaynak: str, split: str, image_id: int, goruntu: np.ndarray (BGR), kutular: list[tuple[str, tuple[int,int,int,int]]]`
- `parquet_indir(repo: str, split: str, hedef: Path) -> Path`: `https://huggingface.co/datasets/{repo}/resolve/refs%2Fconvert%2Fparquet/default/{split}/0000.parquet` adresini `veri/ham/{repo_kisa}_{split}.parquet` olarak indirir, dosya varsa yeniden indirmez.
- `kayitlari_oku(parquet: Path, kaynak: str, split: str) -> Iterator[Kayit]`: görüntü baytını `cv2.imdecode` ile çözer, sınıf indekslerini parquet şemasındaki adlarla `SINIF_ESLE`'ye çevirir.

- [ ] `git init`, `.gitignore`, `conftest.py`; `pip install pandas pyarrow pytest` (miniconda).
- [ ] Test yaz: `test_kayitlari_oku` — test içinde 2 satırlık küçük bir parquet üretilir (10x10 PNG baytı, `objects.category=[1]`, şemada adlar `["excavators","EXCAVATORS"]`); okunan kaydın `goruntu.shape == (10,10,3)` ve `kutular[0][0] == "makine"` olduğu doğrulanır. `test_parquet_indir_varsa_atlar` — hedef dosya önceden varsa ağ çağrısı yapılmaz (`urllib.request.urlretrieve` monkeypatch ile hata fırlatır).
- [ ] `pytest tests/test_veri.py -v` → FAIL.
- [ ] `veri.py`'yi yaz, tekrar çalıştır → PASS.
- [ ] Gerçek indirme: iki repo × üç split (yaklaşık 260 MB) `veri/ham/`'a; construction-safety toplamı 1.206 satır (119 + 997 + 90), excavators toplamı yaklaşık 2,6 bin (test 267, validation 144).
- [ ] Commit: `chore: set up project and dataset loader`

### Task 2 (Görev 2): Kare seçme ve etiket araçları (`veri.py` devamı)

**Arayüz (üretir):**
- `kontak_sayfasi(kayitlar: list[Kayit], cikti: Path, sutun: int = 8) -> None`: küçük resimler üstüne `kaynak:split:image_id` yazılı ızgara PNG.
- `secilenleri_kaydet(secim: Path, hedef: Path) -> None`: `veri/secim.json` (`[{"kaynak","split","image_id","isik"}]`) listesindeki kareleri `veri/secilen/{kaynak}_{image_id}.png` olarak yazar; `veri/etiketler.json`'a mevcut kutuları ekler (varsa üzerine yazmaz, birleştirir).
- `etiket_ekle(dosya: str, sinif: str, renk: str | None) -> None`: `cv2.selectROIs` ile elle kutu çizdirir, `etiketler.json`'a ekler.
- `bolumle(etiketler: dict) -> dict`: her kareye `"bolum": "ayar" | "olcum"` atar; makine rengine göre gruplayıp dosya adına göre sıralı, dönüşümlü dağıtır (tekrar üretilebilir).
- `etiketler.json` şeması: `{"<dosya>.png": {"kaynak", "isik": "aydinlik|golgeli|los", "durum": "yakin|uzak", "bolum", "kutular": [{"sinif": "yelek|insan|makine", "renk": "sari|turuncu|null", "kutu": [x,y,w,h]}]}}`

- [ ] Test yaz: `test_secilenleri_kaydet_birlestirir` (önceden elle eklenmiş kutu korunur), `test_bolumle_dengeli` (4 sarı + 4 turuncu kare → her bölümde 2+2), `test_kontak_sayfasi_boyut` (16 kayıt, `sutun=8` → çıktı 2 satır).
- [ ] FAIL → uygula → PASS.
- [ ] Commit: `feat: add frame selection and labeling tools`

### Task 3 (Görev 3): İnceleme, ön işleme, yumuşatma (`pipeline.py`)

**Arayüz (üretir):**
- `incele(bgr) -> dict`: `{"boyut": (h, w), "v_ort": float, "v_std": float, "v_hist": np.ndarray(256)}`
- `on_isle(bgr, los_esik: float = 80.0, std_esik: float = 40.0, gama: float = 0.6) -> tuple[np.ndarray, list[str]]`: `v_ort < los_esik` ise V kanalına gama (LUT), `v_std < std_esik` ise V kanalına `cv2.equalizeHist`; uygulananları `["gama", "esitleme"]` olarak döner. H ve S kanalına dokunmaz. Eşikler başlangıç değeri, Görev 9'da ayarlanır.
- `yumusat(bgr, k: int | None = None) -> np.ndarray`: Gaussian; `k` verilmezse `cekirdek_boyu(bgr)`.
- `cekirdek_boyu(bgr, bolen: int = 128) -> int`: `max(3, min(h, w) // bolen)`, tek sayıya yuvarlanmış. 640 → 5.

- [ ] Test yaz: `test_on_isle_los_goruntu` (V=40 düzgün sarı görüntü → `"gama"` uygulanır, V ortalaması artar, H kanalı değişmez), `test_on_isle_iyi_goruntu` (V ort 130, std 60 → `[]`, görüntü aynı), `test_yumusat_gurultu_azaltir` (Gauss gürültülü düz görüntüde std düşer), `test_cekirdek_boyu` (640 → 5, 1280 → 11, 200 → 3).
- [ ] FAIL → uygula → PASS.
- [ ] Commit: `feat: add inspection, V-channel enhancement and smoothing`

### Task 4 (Görev 4): Renk profilleri, maske, morfoloji, ayırma (`pipeline.py`)

**Arayüz (üretir):**
- `@dataclass RenkProfili: ad: str, alt: tuple[int,int,int], ust: tuple[int,int,int]`
- `profil_cikar(ornekler: list[tuple[np.ndarray, tuple]], ad: str, s_min: int = 100, v_min: int = 100, yuzdelik: tuple = (5, 95)) -> RenkProfili`: kutuların içinde `S >= s_min` ve `V >= v_min` olan piksellerin H yüzdelikleri ile S ve V'nin 5. yüzdeliği; üst S ve V 255.
- `profilleri_kaydet(profiller: dict[str, list[RenkProfili]], yol: Path)`, `profilleri_yukle(yol: Path) -> dict[str, list[RenkProfili]]`: anahtarlar `"yelek"` ve `"makine"`, dosya `Proje/profiller.json`.
- `hsv_maske(bgr, profiller: list[RenkProfili]) -> np.ndarray`: profillerin `cv2.inRange` birleşimi.
- `temizle(maske, k: int | None = None) -> np.ndarray`: opening, sonra closing; elips çekirdek.
- `@dataclass Bilesen: maske: np.ndarray, kutu: tuple[int,int,int,int], alan: int`
- `bilesenler(maske, min_alan: int) -> list[Bilesen]`: `cv2.connectedComponentsWithStats`.
- `@dataclass SekilEsikleri: makine_min_oran: float = 0.02, yelek_min_oran: float = 0.0002, yelek_max_oran: float = 0.02, yelek_min_dikeylik: float = 0.8, cakisma_max: float = 0.5` (oranlar görüntü alanına göre; dikeylik `h / w`).
- `ayir(yelek_maske, makine_maske, sekil: SekilEsikleri) -> tuple[list[Bilesen], list[Bilesen]]`: makine = makine maskesinde alanı `makine_min_oran` üstü bileşenler; yelek = yelek maskesinde alan ve dikeylik şartını sağlayan, herhangi bir makine bileşeniyle çakışması (yelek alanına oranla) `cakisma_max`'ı aşmayan bileşenler. Sıra: `(yelekler, makineler)`.

- [ ] Test yaz: `test_hsv_maske_kare` (gri zemin üstünde H=25 S=220 V=220 50x50 kare → maske alanı 2500), `test_hsv_maske_iki_profil_birlesim`, `test_profil_cikar_aralik` (H=25 dolu kutu → `alt[0] <= 25 <= ust[0]`), `test_temizle_kucuk_lekeyi_siler` (2x2 leke silinir, 40x40 kare kalır), `test_ayir_makine_ve_yelek` (640x640: 200x150 sarı dikdörtgen + 20x30 sarı-yeşil dikdörtgen → 1 makine, 1 yelek), `test_ayir_kabindeki_operator` (yelek dikdörtgeni makine dikdörtgeninin içinde → 0 yelek).
- [ ] FAIL → uygula → PASS.
- [ ] Commit: `feat: add color profiles, morphology and shape-based separation`

### Task 5 (Görev 5): Watershed ile yelek ayırma (`pipeline.py`)

**Arayüz (üretir):**
- `yelekleri_bol(yelek: Bilesen, tepe_orani: float = 0.5) -> list[Bilesen]`: bileşen maskesinin distance transform'u, `tepe_orani * max` üstü bölgeler işaretleyici, `cv2.watershed`; tek işaretleyici çıkarsa bileşeni olduğu gibi döner.

- [ ] Test yaz: `test_watershed_iki_daire` (yarıçap 20, merkezleri 35 px aralıklı birbirine değen iki daire → 2 bileşen), `test_watershed_tek_daire` (→ 1 bileşen).
- [ ] FAIL → uygula → PASS.
- [ ] Commit: `feat: split touching vests with watershed`

### Task 6 (Görev 6): Mesafe, uyarı ve makine üstü çokgen modu (`pipeline.py`)

**Arayüz (üretir):**
- `en_yakin(yelek: Bilesen, makine_maske) -> tuple[float, tuple[int,int], tuple[int,int]]`: `cv2.distanceTransformWithLabels(255 - makine_maske, DIST_L2, 5, DIST_LABEL_PIXEL)` ile yelek piksellerindeki en küçük mesafe, o yelek pikseli ve en yakın makine pikseli.
- `seviye(norm: float, dikkat: float = 3.0, tehlike: float = 1.5) -> str`: `norm <= tehlike` → `"tehlike"`, `<= dikkat` → `"dikkat"`, değilse `"guvenli"`. `norm = mesafe / yelek.kutu[3]` (yelek yüksekliği). Eşikler Görev 9'da ayarlanır.
- `cokgen_seviyesi(yelek: Bilesen, dikkat: np.ndarray, tehlike: np.ndarray) -> str`: yelek kutusunun alt orta noktası `cv2.pointPolygonTest` ile; önce tehlike çokgeni.

- [ ] Test yaz: `test_en_yakin_bilinen_mesafe` (aralarında 50 px yatay boşluk olan iki kare → mesafe 50 ± 1), `test_seviye_esikleri` (1.0 → tehlike, 2.0 → dikkat, 5.0 → guvenli), `test_cokgen_seviyesi` (içte/dışta nokta).
- [ ] FAIL → uygula → PASS.
- [ ] Commit: `feat: add distance-based and polygon-based warnings`

### Task 7 (Görev 7): `isle()`, çizim ve `demo.py`

**Arayüz (üretir):**
- `@dataclass Ayar: profiller: dict[str, list[RenkProfili]], sekil: SekilEsikleri = SekilEsikleri(), dikkat: float = 3.0, tehlike: float = 1.5, on_isleme: bool = True, watershed: bool = True, mod: str = "dis" (veya "makine_ustu"), cokgenler: dict[str, np.ndarray] | None = None`
- `@dataclass Sonuc: ara: dict[str, np.ndarray]` (anahtarlar: `"orijinal"`, `"on_islenmis"`, `"yelek_maske"`, `"makine_maske"`, `"temiz_yelek"`, `"temiz_makine"`, `"sonuc"`), `yelekler: list[Bilesen]`, `makineler: list[Bilesen]`, `uyarilar: list[tuple[str, float, tuple, tuple]]`, `genel_seviye: str` (`"tehlike" | "dikkat" | "guvenli" | "belirsiz"`), `uygulanan: list[str]`
- `bgr_yap(goruntu) -> np.ndarray`: gri → BGR, BGRA → BGR.
- `isle(goruntu, ayar: Ayar) -> Sonuc`: `bgr_yap` → (isteğe bağlı) `on_isle` → `yumusat` → `hsv_maske` ×2 → `temizle` → `ayir` → (isteğe bağlı) `yelekleri_bol` → `en_yakin`/`seviye` ya da `cokgen_seviyesi` → `ciz`. Min alan ve çekirdek görüntü boyutuna oranlı. Makine ya da yelek yoksa `"belirsiz"`.
- `ciz(bgr, sonuc: Sonuc) -> np.ndarray`: makine mavi, yelek yeşil kutu; en yakın noktalar arası çizgi; seviye renkli yazı (tehlike kırmızı, dikkat turuncu, güvenli yeşil); boş sahnede "makine/yelek bulunamadı".
- `demo.py`: `python demo.py GIRDI [--cikti cikti/demo] [--goster] [--mod dis|makine_ustu] [--cokgen cokgen.json] [--profil profiller.json]`. GIRDI dosya ya da klasör. Okunamayan dosyayı atlar, stderr'e yazar. Her girdi için `{ad}_sonuc.png`.

- [ ] Test yaz (`tests/test_isle.py`, sentetik sahne, profiller testte elle verilir): `test_isle_yakin_tehlike`, `test_isle_uzak_guvenli`, `test_isle_bos_sahne_belirsiz`, `test_isle_gri_ve_alfa_girdi`, `test_isle_cozunurlukten_bagimsiz` (aynı sahne 640 ve 1280 → aynı `genel_seviye`), `test_isle_makine_ustu_modu` (makine maskesi kullanılmaz, çokgendeki yelek → tehlike), `test_demo_bozuk_dosyayi_atlar` (klasörde 1 geçerli PNG + 1 bozuk dosya → 1 çıktı, çıkış kodu 0).
- [ ] FAIL → uygula → PASS; `pytest -v` tüm takım yeşil.
- [ ] Commit: `feat: add end-to-end pipeline, drawing and demo CLI`

### Task 8 (Görev 8): Kare seçimi ve etiketleme (Ayberk ile birlikte, elle)

**Kullanır:** Görev 1-2 araçları.

- [ ] `excavators` setinden insan görünen, `construction-safety` setinden makine görünen kareleri bulmak için kontak sayfaları üret (`cikti/kontak/`). Claude adayları işaretler, Ayberk son seçimi yapar.
- [ ] `veri/secim.json`: **en az 15, hedef 30 kare**; sarı ve turuncu makinenin her birinden en az 6; ışık etiketi (aydınlık/gölgeli/loş) her sınıftan en az 3. İsteğe bağlı Ayberk'in kendi fotoğrafları `veri/secilen/`'e elle eklenir.
- [ ] `secilenleri_kaydet` → eksik sınıflar `etiket_ekle` ile; her kareye `durum` (yakın/uzak) Ayberk'in gözüyle; `bolumle`.
- [ ] Doğrulama: `python -c` ile `etiketler.json`'da her karede en az 1 yelek ve 1 makine kutusu, iki bölüm de dolu.
- [ ] Lisans: iki dataset kartındaki tam lisans metni okunur, `veri/KAYNAK.md`'ye yazılır.
- [ ] Commit: `data: add selected frames and labels` (görüntüler küçük, depoya girer)

### Task 9 (Görev 9): Ölçüm ve eşik ayarı (`olcum.py`)

**Arayüz (üretir):**
- `iou(a: tuple, b: tuple) -> float`
- `eslestir(tahmin: list[tuple], gercek: list[tuple], esik: float = 0.3) -> tuple[int, int, int]` (tp, fp, fn; açgözlü, en yüksek IoU önce)
- `degerlendir(etiketler: dict, klasor: Path, ayar: Ayar, bolum: str = "olcum") -> dict`: sınıf başına isabet/kesinlik, makine rengine göre ayrı, `durum` ile uyarı uyuşma oranı (yakın ↔ tehlike/dikkat, uzak ↔ güvenli).
- `ablasyon(etiketler, klasor, ayar) -> list[dict]`: `on_isleme` × `watershed` dört kombinasyon için `degerlendir`.

- [ ] Test yaz: `test_iou` (aynı kutu 1.0, ayrık 0.0, yarı çakışan bilinen değer), `test_eslestir_sayilar` (2 tahmin, 3 gerçek, 1 eşleşme → (1, 1, 2)).
- [ ] FAIL → uygula → PASS.
- [ ] Ayar bölümünden `profil_cikar` ile `profiller.json` üret (yelek: sarı-yeşil ve turuncu ayrı profil; makine: sarı ve turuncu).
- [ ] Ayar bölümünde `dikkat`, `tehlike`, `los_esik`, `std_esik` ve `SekilEsikleri` değerlerini uyarı uyuşmasını ve isabeti en iyileyecek şekilde elle ayarla; seçilen değerleri `Ayar` varsayılanlarına yaz. Ölçüm bölümüne yalnız en sonda bakılır.
- [ ] Commit: `feat: add evaluation and tune thresholds`

### Task 10 (Görev 10): Analiz notebook'u (`analiz.ipynb`)

**Kullanır:** `incele`, `isle`, `degerlendir`, `ablasyon`.

- [ ] Bölümler: veri özeti (kare sayısı, renk ve ışık dağılımı) → 3 örneğin V histogramı (önce/sonra) → her ölçüm karesi için panel (orijinal, ön işlenmiş, iki maske, temiz maskeler, sonuç) → ölçüm tablosu (sınıf × renk) → ablasyon tablosu → başarısız örnekler.
- [ ] Figürler `cikti/rapor/` altına PNG olarak.
- [ ] Doğrulama: notebook `nbclient` ile baştan sona hatasız çalışır (`python -m nbclient`/küçük betik), `cikti/rapor/` dolar.
- [ ] Commit: `docs: add analysis notebook and figures`

### Task 11 (Görev 11): Rapor ve slaytlar

- [ ] `rapor/rapor.docx` (python-docx, 2-3 sayfa): problem ve veri (lisans dahil), akış tablosu ve her adımın gerekçesi, ölçüm ve ablasyon tabloları, karşılaştırma paneli, sınırlılıklar. **Bulgular ve sonuç bölümü Ayberk'in kendi cümleleri:** Claude yalnız başlıkları ve sayıları koyar.
- [ ] `rapor/sunum.pptx`, en fazla 3 slayt: problem, akış, sonuçlar. Canlı demo komutu slayt notunda.
- [ ] Doğrulama: rapor 3 sayfayı aşmıyor (ONLYOFFICE x2t ya da LibreOffice ile PDF'e çevirip sayfa sayısı), demo komutu temiz bir terminalde çalışıyor.
- [ ] Commit: `docs: add report and slides`

### Sonra: Gazebo (ayrı plan)

Gazebo bağımsız bir alt sistem (kurulum, sahne, kamera köprüsü). Görev 11 bittikten sonra kendi araştırması ve planıyla ele alınır. Bu plan onun için `demo.py`'nin `--mod makine_ustu --cokgen` desteğini ve `isle()` arayüzünü hazır bırakır. Yedek: kayıtlı sim videosu, o da olmazsa gerçek görüntülerde canlı demo.

---

## Doğrulama (uçtan uca)

1. `cd Proje && pytest -v` → tüm testler yeşil.
2. `python demo.py veri/secilen --cikti cikti/demo` → her kare için sonuç PNG'si, bozuk dosyada çökme yok.
3. `python demo.py veri/secilen/<bir_kare>.png --mod makine_ustu --cokgen <ornek>.json` → çokgen modu çalışıyor.
4. `analiz.ipynb` nbclient ile hatasız; ölçüm ve ablasyon tabloları dolu.
5. Formdaki asgari unsurlar kontrol listesi: ≥3 görüntü ✓ (Görev 8), histogram/yoğunluk ✓ (3), yumuşatma ✓ (3), morfoloji ✓ (4), segmentasyon ✓ (4-5), karşılaştırma ✓ (10), gerekçe ve ≥3 yorum ✓ (11), tekrar üretilebilir kod ✓ (1-7).

## Uygulama yöntemi

Önerim **native (executing-plans)**: görevler birbirinin arayüzüne sıkı bağlı ve sırayla ilerliyor, Görev 8 ile 11 zaten Ayberk'le birlikte elle yapılıyor, Ayberk her görevden sonra kodu okuyup soru soracak. Her görev için ayrı ajan açmak hem pahalı hem de bu okuma döngüsünü bozar. Sonda tek bir bağımsız inceleme yapılır.
