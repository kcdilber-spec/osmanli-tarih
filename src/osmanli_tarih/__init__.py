"""osmanli-tarih: Osmanlı dönemi Hicrî ve Rumî (Malî) tarihlerini Miladî'ye çevirir."""
from .cevir import (GUN_ADLARI, Tarih, gun_adi, hafta_gunuyle_esle, hicri_to_miladi,
                    mali_to_miladi, miladi_to_mali,
                    hicri_to_rumi, metinden_cevir, miladi_to_hicri, miladi_to_rumi,
                    olasi_aralik, rumi_to_hicri, rumi_to_julyen, rumi_to_miladi)
from .bul import Bulgu, tarihleri_bul
from .hatalar import GecersizTarih
from .tablo import muharrem_tablosu
from .toplu import csv_cevir

__version__ = "0.4.0"
__all__ = [
    "Bulgu", "GUN_ADLARI", "GecersizTarih", "csv_cevir", "muharrem_tablosu", "tarihleri_bul", "Tarih", "gun_adi", "hafta_gunuyle_esle",
    "hicri_to_miladi", "mali_to_miladi", "miladi_to_mali", "hicri_to_rumi", "metinden_cevir", "miladi_to_hicri",
    "miladi_to_rumi", "olasi_aralik", "rumi_to_hicri", "rumi_to_julyen", "rumi_to_miladi",
]
