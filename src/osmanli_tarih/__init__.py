"""osmanli-tarih: Osmanlı dönemi Hicrî ve Rumî (Malî) tarihlerini Miladî'ye çevirir."""
from .cevir import (GUN_ADLARI, Tarih, gun_adi, hafta_gunuyle_esle, hicri_to_miladi,
                    hicri_to_rumi, metinden_cevir, miladi_to_hicri, miladi_to_rumi,
                    olasi_aralik, rumi_to_hicri, rumi_to_julyen, rumi_to_miladi)
from .hatalar import GecersizTarih

__version__ = "0.1.0"
__all__ = [
    "GUN_ADLARI", "GecersizTarih", "Tarih", "gun_adi", "hafta_gunuyle_esle",
    "hicri_to_miladi", "hicri_to_rumi", "metinden_cevir", "miladi_to_hicri",
    "miladi_to_rumi", "olasi_aralik", "rumi_to_hicri", "rumi_to_julyen", "rumi_to_miladi",
]
