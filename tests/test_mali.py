import io
import unittest
from contextlib import redirect_stdout
from datetime import date

import osmanli_tarih as ot
from osmanli_tarih import mali
from osmanli_tarih.__main__ import main
from osmanli_tarih.hatalar import GecersizTarih
from osmanli_tarih.hicri import jdn_to_hicri
from osmanli_tarih._jdn import julian_to_jdn


class MaliTakvim(unittest.TestCase):
    def test_baslangic_1677(self):
        # 1 Mart 1088 = Jülyen 1 Mart 1677 = Miladî 11 Mart 1677
        self.assertEqual(ot.mali_to_miladi(1088, "Mart", 1), date(1677, 3, 11))
        with self.assertRaises(GecersizTarih):
            ot.mali_to_miladi(1087, "Mart", 1)

    def test_1840_rumi_ile_ayni(self):
        self.assertEqual(ot.mali_to_miladi(1256, "Mart", 1), date(1840, 3, 13))
        self.assertEqual(ot.mali_to_miladi(1300, 1, 1), ot.rumi_to_miladi(1300, 1, 1))

    def test_1287_ve_1288(self):
        # Akgür: 1 Mart 1287 = 20 Zilhicce 1287; 1 Mart 1288 = 3 Muharrem 1289
        self.assertEqual(jdn_to_hicri(mali.mali_to_jdn(1287, 3, 1)), (1287, 12, 20))
        self.assertEqual(jdn_to_hicri(mali.mali_to_jdn(1288, 3, 1)), (1289, 1, 3))

    def test_sivis_yillari(self):
        self.assertEqual(mali.kurala_gore_sivis(), (1121, 1154, 1188, 1221, 1255))
        for yil in mali.kurala_gore_sivis():
            with self.assertRaises(GecersizTarih):
                ot.mali_to_miladi(yil, "Mart", 1)

    def test_kural_her_yil_tutuyor(self):
        for jyil in range(1677, 1840):
            yil = mali.jdn_to_mali(julian_to_jdn(jyil, 3, 1))[0]
            self.assertEqual(yil, jdn_to_hicri(julian_to_jdn(jyil, 3, 1))[0])

    def test_yil_subat_ile_biter(self):
        # Şubat 1200, yılbaşından sonraki Jülyen yıla düşer
        mart = mali.mali_to_jdn(1200, 3, 1)
        subat = mali.mali_to_jdn(1200, 2, 28)
        self.assertGreater(subat, mart)
        self.assertEqual(mali.jdn_to_mali(subat), (1200, 2, 28))

    def test_gidis_donus(self):
        bas = julian_to_jdn(1677, 3, 1)
        for jdn in range(bas, julian_to_jdn(1845, 1, 1), 17):
            y, a, g = mali.jdn_to_mali(jdn)
            self.assertEqual(mali.mali_to_jdn(y, a, g), jdn)

    def test_tutarsiz_liste(self):
        with self.assertRaises(ValueError):
            mali.mali_to_jdn(1200, 3, 1, sivis=(1121, 1155, 1189))

    def test_sahillioglu_listesi(self):
        alt = mali.SAHILLIOGLU_SIVIS[:-1]
        farkli = []
        for jyil in range(1677, 1840):
            jdn = julian_to_jdn(jyil, 3, 1)
            if mali.jdn_to_mali(jdn)[0] != mali.jdn_to_mali(jdn, sivis=alt)[0]:
                farkli.append(jyil)
        self.assertEqual(farkli, [1742, 1775, 1807])
        self.assertEqual(ot.mali_to_miladi(1154, 3, 1, sivis=alt), date(1742, 3, 12))

    def test_uyari(self):
        self.assertIsNotNone(mali.uyari(1155))
        self.assertIsNotNone(mali.uyari(1222))
        self.assertIsNone(mali.uyari(1200))
        self.assertIsNone(mali.uyari(1300))

    def test_metinden_ve_bul(self):
        self.assertEqual(ot.metinden_cevir("1 Mart 1200", "mali"), ot.mali_to_miladi(1200, 3, 1))
        b = ot.tarihleri_bul("fî 15 Teşrîn-i Evvel sene 1210 tarihli")
        self.assertEqual(b[0].takvim, "mali")
        self.assertEqual(b[0].miladi, ot.mali_to_miladi(1210, 10, 15))

    def test_cli(self):
        f = io.StringIO()
        with redirect_stdout(f):
            self.assertEqual(main(["mali", "1 Mart 1155"]), 0)
        self.assertIn("Uyarı", f.getvalue())
        # 0.5.0: 1154 reddedilmez; varsayılan modelde yok, başka modelde aday var
        f = io.StringIO()
        with redirect_stdout(f):
            self.assertEqual(main(["mali", "1 Mart 1154"]), 0)
        self.assertIn("profil-disi", f.getvalue())
        self.assertIn("1742-03-12", f.getvalue())


if __name__ == "__main__":
    unittest.main()
