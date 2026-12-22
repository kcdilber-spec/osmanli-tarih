"""osmanli-tarih: Osmanlı dönemi Hicrî, Rumî ve Malî tarihlerini Miladî'ye çevirir.

Önerilen giriş noktası ``cevir_sonuc`` / ``metinden_sonuc``: tek tip ``Sonuc``
döndürür (Miladî tarih, Jülyen karşılık, durum, model kimliği, adaylar,
uyarılar, kaynak). ``*_to_miladi`` işlevleri tek modelin sonucunu döndürür.
"""
from .cevir import (GUN_ADLARI, Tarih, donustur, gun_adi, hafta_gunuyle_esle, hicri_to_miladi,
                    hicri_to_rumi, mali_to_miladi, metinden_cevir, miladi_to_hicri,
                    miladi_to_mali, miladi_to_mali_adaylari, miladi_to_rumi, olasi_aralik,
                    rumi_to_hicri, rumi_to_julyen, rumi_to_miladi)
from .bul import Bulgu, tarihleri_bul
from .dosya import DosyaOzet, csv_metni_cevir, dosya_cevir, hucre_cevir, otomatik_sonuc
from .hatalar import GecersizTarih
from ._surum import SURUM
from .sonuc import Aday, Sonuc, cevir_sonuc, metinden_sonuc, miladi_sonuc
from .tablo import muharrem_tablosu
from .toplu import TopluOzet, csv_cevir

__version__ = SURUM

__all__ = [
    "Aday", "Bulgu", "DosyaOzet", "GUN_ADLARI", "GecersizTarih", "Sonuc", "Tarih", "TopluOzet",
    "cevir_sonuc", "csv_cevir", "csv_metni_cevir", "dosya_cevir", "donustur", "gun_adi", "hafta_gunuyle_esle", "hicri_to_miladi",
    "hicri_to_rumi", "hucre_cevir", "mali_to_miladi", "metinden_cevir", "metinden_sonuc", "miladi_sonuc",
    "miladi_to_hicri",
    "miladi_to_mali", "miladi_to_mali_adaylari", "miladi_to_rumi", "muharrem_tablosu",
    "olasi_aralik", "otomatik_sonuc", "rumi_to_hicri", "rumi_to_julyen", "rumi_to_miladi", "tarihleri_bul",
]
