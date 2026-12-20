import unittest
from datetime import date, timedelta

import osmanli_tarih as ot
from osmanli_tarih import hicri, rumi
from osmanli_tarih._jdn import gregorian_to_jdn, jdn_to_gregorian, jdn_to_julian, julian_to_jdn


class Hicri(unittest.TestCase):
    def test_bilinen_tarihler(self):
        # Aritmetik takvimin yayımlanmış karşılıkları
        self.assertEqual(ot.hicri_to_miladi(1, 1, 1), date(622, 7, 19))     # Jülyen 16 Temmuz 622
        self.assertEqual(ot.hicri_to_miladi(1400, 1, 1), date(1979, 11, 21))
        self.assertEqual(ot.hicri_to_miladi(1343, 1, 1), date(1924, 8, 2))
        self.assertEqual(ot.hicri_to_miladi(1256, "Muharrem", 1), date(1840, 3, 5))

    def test_ilk_gun_cuma(self):
        self.assertEqual(ot.gun_adi(ot.hicri_to_miladi(1, 1, 1)), "Cuma")

    def test_ay_adi_yazim_farklari(self):
        a = ot.hicri_to_miladi(1300, "Rebîülevvel", 12)
        for yazim in ("Rebiülevvel", "rebiulevvel", "REBİÜLEVVEL", 3, "3"):
            self.assertEqual(ot.hicri_to_miladi(1300, yazim, 12), a)

    def test_gecersiz(self):
        with self.assertRaises(ot.GecersizTarih):
            ot.hicri_to_miladi(1300, 2, 30)   # Safer 29 gün
        with self.assertRaises(ot.GecersizTarih):
            ot.hicri_to_miladi(1300, "Ocak", 1)

    def test_artik_yillar(self):
        artik = [y for y in range(1, 31) if hicri.artik_yil_mi(y)]
        self.assertEqual(artik, [2, 5, 7, 10, 13, 16, 18, 21, 24, 26, 29])

    def test_gidis_donus(self):
        bas = gregorian_to_jdn(600, 1, 1)
        for jdn in range(bas, bas + 600_000, 7):
            if jdn < hicri.HICRI_EPOCH_JDN:
                continue
            y, m, d = hicri.jdn_to_hicri(jdn)
            self.assertEqual(hicri.hicri_to_jdn(y, m, d), jdn)

    def test_hafta_gunu_esleme(self):
        orta = ot.hicri_to_miladi(1300, 3, 12)
        hedef = ot.gun_adi(orta + timedelta(days=1))
        adaylar = ot.hafta_gunuyle_esle(1300, 3, 12, hedef)
        self.assertEqual(adaylar, [orta + timedelta(days=1)])
        bas, son = ot.olasi_aralik(1300, 3, 12)
        self.assertEqual((son - bas).days, 4)


class Rumi(unittest.TestCase):
    def test_baslangic_ve_reform(self):
        self.assertEqual(ot.rumi_to_miladi(1256, "Mart", 1), date(1840, 3, 13))
        self.assertEqual(ot.rumi_to_miladi(1332, "Şubat", 15), date(1917, 2, 28))
        self.assertEqual(ot.rumi_to_miladi(1333, "Mart", 1), date(1917, 3, 1))
        self.assertEqual(ot.rumi_to_miladi(1334, "Kânûn-ı Sânî", 1), date(1918, 1, 1))
        self.assertEqual(ot.rumi_to_miladi(1341, "Kânûn-ı Evvel", 31), date(1925, 12, 31))

    def test_ocak_subat_ertesi_jülyen_yilinda(self):
        # 1 Kânûn-ı Sânî 1300 = Jülyen 1 Ocak 1885 = Miladî 13 Ocak 1885
        self.assertEqual(ot.rumi_to_julyen(1300, 1, 1), (1885, 1, 1))
        self.assertEqual(ot.rumi_to_miladi(1300, 1, 1), date(1885, 1, 13))

    def test_1900_jülyen_artik_gunu(self):
        # Jülyen 1900 artık yıl; 29 Şubat 1315 vardır ve fark 13 güne çıkar
        self.assertEqual(ot.rumi_to_miladi(1315, "Şubat", 29), date(1900, 3, 13))
        self.assertEqual(ot.rumi_to_miladi(1316, "Mart", 1), date(1900, 3, 14))

    def test_atlanan_ve_olmayan_gunler(self):
        for gun in (16, 28):
            with self.assertRaises(ot.GecersizTarih):
                ot.rumi_to_miladi(1332, "Şubat", gun)
        with self.assertRaises(ot.GecersizTarih):
            ot.rumi_to_miladi(1333, "Şubat", 1)
        with self.assertRaises(ot.GecersizTarih):
            ot.rumi_to_miladi(1255, "Mart", 1)
        with self.assertRaises(ot.GecersizTarih):
            ot.miladi_to_rumi(date(1926, 1, 1))

    def test_ay_adi_yazim_farklari(self):
        a = ot.rumi_to_miladi(1320, "Teşrîn-i Evvel", 5)
        for yazim in ("Teşrin-i Evvel", "tesrinievvel", "Ekim", 10):
            self.assertEqual(ot.rumi_to_miladi(1320, yazim, 5), a)

    def test_gidis_donus_tum_aralik(self):
        bas, son = gregorian_to_jdn(1840, 3, 13), gregorian_to_jdn(1925, 12, 31)
        for jdn in range(bas, son + 1):
            y, m, d = rumi.jdn_to_rumi(jdn)
            self.assertEqual(rumi.rumi_to_jdn(y, m, d), jdn)

    def test_metinden(self):
        self.assertEqual(ot.metinden_cevir("15 Şubat 1332", "rumi"), date(1917, 2, 28))
        self.assertEqual(str(ot.miladi_to_rumi(date(1917, 3, 1))), "1 Mart 1333")


class JDN(unittest.TestCase):
    def test_takvim_donusumleri(self):
        self.assertEqual(gregorian_to_jdn(2000, 1, 1), 2451545)
        self.assertEqual(julian_to_jdn(1582, 10, 4) + 1, gregorian_to_jdn(1582, 10, 15))
        for jdn in range(2_000_000, 2_500_000, 997):
            self.assertEqual(gregorian_to_jdn(*jdn_to_gregorian(jdn)), jdn)
            self.assertEqual(julian_to_jdn(*jdn_to_julian(jdn)), jdn)


if __name__ == "__main__":
    unittest.main()
