"""Kaynaklı tarihlerle doğrulama (veri/dogrulama.csv).

Rumî ve Malî tarihler tam tutmalıdır. Hicrî tarihler aritmetik takvimle
hesaplandığı için belgedeki gerçek tarih ±2 gün sapabilir; bu yüzden kaynaktaki
Miladî tarihin ``olasi_aralik`` içinde kalması beklenir.
"""
import csv
import unittest
from datetime import date
from pathlib import Path

import osmanli_tarih as ot

YOL = Path(__file__).resolve().parent.parent / "veri" / "dogrulama.csv"
CEVIR = {"hicri": ot.hicri_to_miladi, "rumi": ot.rumi_to_miladi, "mali": ot.mali_to_miladi}


class KaynakliTarihler(unittest.TestCase):
    def test_tablo(self):
        with YOL.open(encoding="utf-8") as f:
            satirlar = list(csv.DictReader(f))
        self.assertGreaterEqual(len(satirlar), 10)
        for s in satirlar:
            with self.subTest(olay=s["olay"]):
                self.assertTrue(s["eser"].strip() and s["tarih_rejimi"].strip()
                                and s["kaynak_turu"].strip())
                yil, ay, gun = int(s["yil"]), s["ay"], int(s["gun"])
                beklenen = date.fromisoformat(s["beklenen_miladi"])
                if s["takvim"] == "hicri":
                    bas, son = ot.olasi_aralik(yil, ay, gun)
                    self.assertTrue(bas <= beklenen <= son, f"{beklenen} {bas}-{son} dışında")
                else:
                    self.assertEqual(CEVIR[s["takvim"]](yil, ay, gun), beklenen)


if __name__ == "__main__":
    unittest.main()
