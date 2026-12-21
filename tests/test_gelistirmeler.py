import io
import unittest
from datetime import date

import osmanli_tarih as ot
from osmanli_tarih.__main__ import main


class Kisaltmalar(unittest.TestCase):
    def test_boa_bicimi(self):
        self.assertEqual(ot.metinden_cevir("29/Za/1306", "hicri"),
                         ot.hicri_to_miladi(1306, "Zilkade", 29))
        self.assertEqual(ot.hicri_to_miladi(1300, "S", 1), ot.hicri_to_miladi(1300, 2, 1))
        self.assertEqual(ot.hicri_to_miladi(1300, "Ş", 1), ot.hicri_to_miladi(1300, 8, 1))
        self.assertEqual(ot.hicri_to_miladi(1300, "Ra.", 1), ot.hicri_to_miladi(1300, 3, 1))
        self.assertEqual(ot.hicri_to_miladi(1300, "R", 1), ot.hicri_to_miladi(1300, 4, 1))

    def test_fi_ve_sene(self):
        self.assertEqual(ot.metinden_cevir("fî 12 Rebîülevvel sene 1300", "hicri"),
                         ot.hicri_to_miladi(1300, 3, 12))


class MetindenBulma(unittest.TestCase):
    METIN = ("Mezkûr irâde fî 12 Rebîülevvel sene 1300 tarihinde sâdır olmuş, "
             "evrak 29/Za/1306 tarihli tezkireye eklenmiş ve 15 Şubat 1332 "
             "tarihinde tebliğ edilmiştir. 30 Safer 1300 hatalı bir kayıttır. "
             "Sayfa 12 kitap 1300 ise tarih değildir.")

    def test_bulgular(self):
        b = ot.tarihleri_bul(self.METIN)
        self.assertEqual([x.takvim for x in b], ["hicri", "hicri", "rumi", "hicri"])
        self.assertEqual(b[0].miladi, ot.hicri_to_miladi(1300, 3, 12))
        self.assertTrue(b[0].metin.startswith("fî"))
        self.assertEqual(b[1].miladi, ot.hicri_to_miladi(1306, 11, 29))
        self.assertEqual(b[2].miladi, date(1917, 2, 28))
        self.assertIsNone(b[3].miladi)
        self.assertEqual(b[3].durum, "profil-disi")   # 0.5.0: gözlemsel 30. gün adayı
        self.assertIn("29 gün", b[3].uyarilar[0])

    def test_miladi_yil_yakalanmaz(self):
        self.assertEqual(ot.tarihleri_bul("12 Mart 1917 günü"), [])


class Toplu(unittest.TestCase):
    def test_csv(self):
        girdi = io.StringIO("belge;tarih\nA-1;29/Za/1306\nA-2;30 Safer 1300\n")
        cikti = io.StringIO()
        ozet = ot.csv_cevir(girdi, cikti, "tarih", "hicri")
        self.assertEqual((ozet.cevrilen, ozet.belirsiz, ozet.hatali), (1, 1, 0))
        satirlar = cikti.getvalue().splitlines()
        self.assertTrue(satirlar[0].startswith("belge;tarih;miladi;julyen;gun_adi"))
        self.assertIn(ot.hicri_to_miladi(1306, 11, 29).isoformat(), satirlar[1])
        self.assertIn("29 gün", satirlar[2])

    def test_eksik_sutun(self):
        with self.assertRaises(ValueError):
            ot.csv_cevir(io.StringIO("a,b\n1,2\n"), io.StringIO(), "tarih", "hicri")


class Tablo(unittest.TestCase):
    def test_muharrem(self):
        c = io.StringIO()
        self.assertEqual(ot.muharrem_tablosu(c, 1, 2), 2)
        satirlar = c.getvalue().splitlines()
        self.assertEqual(satirlar[1], "1,0622-07-19,0622-07-16,Cuma,hayır")
        self.assertTrue(satirlar[2].endswith(",evet"))


class Komut(unittest.TestCase):
    def test_hatali_girdi_kodu(self):
        self.assertEqual(main(["rumi", "20 Şubat 1332"]), 2)
        self.assertEqual(main(["hicri", "29/Za/1306"]), 0)


if __name__ == "__main__":
    unittest.main()
