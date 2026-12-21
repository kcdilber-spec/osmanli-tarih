"""Kaynaklı Malî yıl etiketleri (veri/mali_yil_etiketleri.csv).

Her satır bir Malî yıl numarasının hangi Jülyen yılında başladığını ya da hiç
kullanılmadığını (yok: sıvış) bir kaynakla verir. Satırlar yapay zekâ aracıyla
derlenmiş bir karşılaştırma formundan alındı ve her kaynak ayrıca açılıp
denetlendi (``dogrulama`` sütunu). Bu bir tarihçi denetimi değildir.

``dogrulandi`` ve ``kismen`` satırlar varsayılan modelle (mali-akgur-kural)
uyuşmalıdır. ``celiskili`` ve ``dogrulanamadi`` satırlar sınanmaz; kaynaklar
arasındaki çelişkinin kaydıdır.
"""
import csv
import unittest
from pathlib import Path

import osmanli_tarih as ot
from osmanli_tarih import mali
from osmanli_tarih._jdn import jdn_to_julian

YOL = Path(__file__).resolve().parent.parent / "veri" / "mali_yil_etiketleri.csv"


class KaynakliMaliYillar(unittest.TestCase):
    def test_varsayilan_model(self):
        with YOL.open(encoding="utf-8") as f:
            satirlar = list(csv.DictReader(f))
        self.assertGreaterEqual(len(satirlar), 13)
        sinanan = [s for s in satirlar if s["dogrulama"] in ("dogrulandi", "kismen")]
        self.assertGreaterEqual(len(sinanan), 8)
        for s in sinanan:
            yil = int(s["mali_yil"])
            with self.subTest(yil=yil):
                self.assertTrue(s["eser"].strip() and s["kaynak_turu"].strip()
                                and "yapay zekâ" in s["derleme"])
                if s["yilbasi_julyen_yili"] == "yok":
                    with self.assertRaises(ot.GecersizTarih):
                        mali.mali_to_jdn(yil, 3, 1)
                    self.assertIn(ot.cevir_sonuc("mali", yil, 3, 1).durum,
                                  ("profil-disi", "cozulemedi"))
                else:
                    jyil = jdn_to_julian(mali.mali_to_jdn(yil, 3, 1))[0]
                    self.assertEqual(jyil, int(s["yilbasi_julyen_yili"]))

    def test_celiskili_satirlar_belirsiz_isaretli(self):
        with YOL.open(encoding="utf-8") as f:
            satirlar = [s for s in csv.DictReader(f) if s["dogrulama"] == "celiskili"]
        for s in satirlar:
            with self.subTest(yil=s["mali_yil"]):
                self.assertIn(ot.cevir_sonuc("mali", int(s["mali_yil"]), 3, 1).durum,
                              ("belirsiz", "profil-disi", "cozulemedi"))

    def test_hibrit_model_1742_etiketi(self):
        etiketler = ot.miladi_to_mali_adaylari(ot.mali_to_miladi(1155, 3, 1))
        self.assertEqual(etiketler["mali-sahillioglu-hibrit"].yil, 1154)


if __name__ == "__main__":
    unittest.main()
