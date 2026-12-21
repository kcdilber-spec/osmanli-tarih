"""Bağımsız kütüphaneyle (convertdate) çapraz denetim. Yalnız geliştirme içindir.

Kullanım:
    pip install -r requirements-dev.txt
    PYTHONPATH=src python dev/capraz_kontrol.py

Ne sınanır, ne sınanmaz:
- Hicrî: paketin tablo takvimi (Tip II, sivil başlangıç) convertdate'in
  ``islamic`` modülüyle her gün için iki yönde karşılaştırılır. Bu, aritmetik
  modelin uygulanışını doğrular; tarihî gözlem takvimini doğrulamaz.
- Rumî: Jülyen gün karşılığı convertdate'in ``julian`` modülüyle karşılaştırılır.
  Rumî **yıl etiketi** (Jülyen yıl - 584/585) bağımsız bir kütüphaneyle
  sınanamaz; o kural ``veri/dogrulama.csv``'deki kaynaklı tarihlerle sınanır.
- Malî (1677-1840): bağımsız bir kütüphane yok; dış kaynaklı altın veri seti
  henüz oluşturulmadı (README, "Bilinen belirsizlikler").
"""
import sys
from datetime import date, timedelta

from convertdate import islamic, julian

import osmanli_tarih as ot


def main() -> int:
    gun = date(1700, 1, 1)
    hata = sayi = 0
    while gun <= date(1950, 12, 31):
        y, m, d = islamic.from_gregorian(gun.year, gun.month, gun.day)
        if ot.hicri_to_miladi(y, m, d) != gun:
            hata += 1
        h = ot.miladi_to_hicri(gun)
        if (h.yil, h.ay, h.gun) != (y, m, d):
            hata += 1
        if date(1840, 3, 13) <= gun <= date(1917, 2, 28):
            jy, jm, jd = julian.from_gregorian(gun.year, gun.month, gun.day)
            r = ot.miladi_to_rumi(gun)
            if ot.rumi_to_julyen(r.yil, r.ay, r.gun) != (jy, jm, jd):
                hata += 1
        sayi += 1
        gun += timedelta(days=1)
    print(f"{sayi} gün denetlendi, uyuşmazlık: {hata}")
    return 1 if hata else 0


if __name__ == "__main__":
    sys.exit(main())
