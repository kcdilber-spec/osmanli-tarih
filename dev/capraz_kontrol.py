"""Bağımsız kütüphaneyle (convertdate) çapraz denetim. Yalnız geliştirme içindir.

Kullanım: pip install convertdate && PYTHONPATH=src python dev/capraz_kontrol.py
"""
import sys
import types

try:
    import pymeeus  # noqa: F401
except ImportError:  # convertdate'in ilgisiz modülleri için yer tutucu
    for n in ["pymeeus", "pymeeus.Angle", "pymeeus.Epoch", "pymeeus.Sun", "pymeeus.Earth"]:
        m = types.ModuleType(n)
        for a in ["Angle", "Epoch", "Sun", "Earth", "JUL_UTC"]:
            setattr(m, a, object)
        sys.modules[n] = m

from datetime import date, timedelta
from convertdate import islamic, julian

import osmanli_tarih as ot

gun = date(1700, 1, 1)
hata = 0
sayi = 0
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
sys.exit(1 if hata else 0)
