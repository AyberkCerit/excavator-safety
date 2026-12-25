# Gazebo sahnesinin görsel iyileştirmesi

**Amaç:** Sunumda görünen dört kameralı ekran gerçek bir şantiyeye benzesin; ölçülen sonuçlar geçerli kalsın.

**Yaklaşımlar:** (A) kameralar da yeni sahneyi görür, ölçüm tekrarlanır; (B) yalnız dış görünüm değişir, kamera görüntüsü aynı kalır. Ayberk A'yı seçti.

**Değişir:** zemin ve malzeme dokuları, gökyüzü, ışık, ekskavatör ve işçi modelleri, çevredeki şantiye malzemesi.

**Sabit kalır:** kameraların yeri, eğimi, görüş açısı ve çözünürlüğü; yeleğin dış ölçüsü, yüksekliği ve rengi; işçi yolları; düz zemin; kolun yeri ve kalınlığı; işçi bulma kodu ve eşikleri.

**Kabul:** `olc.py` eski ve yeni sahnede aynı 360 konumda çalışır. Belirgin bozulma olursa algoritma değil, bozan görsel öğe değişir. Yeni sayılar belgeye yazılır.

**Üretim:** `gorsel_yap.py` doku ve modelleri `gazebo/gorsel/` altına üretir, `sahne_yap.py` SDF'yi kurar. İnternetten model indirilmez.
