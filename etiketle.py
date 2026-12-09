import sys
from pathlib import Path

import veri

klasor = Path(sys.argv[1] if len(sys.argv) > 1 else "veri")
etiketler = veri._json_oku(klasor / "etiketler.json")
eksikler = [(ad, s) for ad, e in sorted(etiketler.items()) for s in veri.eksik_siniflar(e)]
print(f"{len(eksikler)} eksik etiket")
for i, (ad, sinif) in enumerate(eksikler, 1):
    print(f"[{i}/{len(eksikler)}] {ad}: {sinif}")
    renk = etiketler[ad].get("makine_renk") if sinif == "makine" else None
    veri.etiket_ekle(klasor, ad, sinif, renk)
