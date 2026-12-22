"""Deneme sayfasının (index.html) Pyodide içinde çalıştırdığı yapıştırıcı kod.

Bütün hesap osmanli-tarih paketinin kendisinde yapılır; bu dosya yalnız
sonuçları JSON metnine çevirir. Sayfa bu dosyayı ``osmanli_tarih`` yüklendikten
sonra çalıştırır.
"""
import json

import osmanli_tarih as ot
from osmanli_tarih import dosya, mali

DURUMLAR = dict(dosya.DURUM_ACIKLAMALARI)


def surum():
    return ot.__version__


def profiller():
    return json.dumps(sorted(mali.PROFILLER), ensure_ascii=False)


def tek(metin, takvim="otomatik", profil=""):
    s = ot.hucre_cevir(metin, takvim, profil or None)
    j = s.json_sozluk()
    j["gosterim"] = s.gosterim
    j["durum_aciklamasi"] = DURUMLAR.get(s.durum, "")
    return json.dumps(j, ensure_ascii=False)


def metin_bul(metin, profil=""):
    sonuc = []
    for b in ot.tarihleri_bul(metin, profil=profil or None):
        j = b.sonuc.json_sozluk()
        j["metin"] = b.metin
        j["gosterim"] = b.sonuc.gosterim
        sonuc.append(j)
    return json.dumps(sonuc, ensure_ascii=False)


def csv_cevir(metin, sutun="", takvim="otomatik", profil="", tum_sutunlar=False):
    cikti, o = ot.csv_metni_cevir(metin, sutun or None, takvim, profil=profil or None,
                                  tum_sutunlar=bool(tum_sutunlar))
    return json.dumps({"csv": cikti, "sutun": o.sutun, "toplam": o.toplam,
                       "cevrilen": o.cevrilen, "belirsiz": o.belirsiz, "hatali": o.hatali,
                       "takvimler": o.takvimler}, ensure_ascii=False)
