"""Birinci dış kod incelemesindeki (21 Aralık 2026) karşı örneklerin regresyon testleri.

İnceleme bir yapay zekâ aracıyla (ChatGPT) yapıldı; insan hakem incelemesi değildir.

Her test, raporda bir bulgu kimliğiyle (OT-01 ... OT-13) anılan davranışı
yakalar. Testler 0.4.0'da başarısız olacak biçimde yazıldı, sonra kod düzeltildi.
"""
import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from pathlib import Path

import osmanli_tarih as ot
from osmanli_tarih import mali
from osmanli_tarih.__main__ import main


def _sessiz(argv):
    with redirect_stdout(io.StringIO()) as o, redirect_stderr(io.StringIO()) as e:
        kod = main(argv)
    return kod, o.getvalue(), e.getvalue()


class OT01_MaliProfilVeBelirsizlik(unittest.TestCase):
    def test_profiller_kimlikli_ve_kaynakli(self):
        self.assertIn(mali.VARSAYILAN_PROFIL, mali.PROFILLER)
        for p in mali.PROFILLER.values():
            self.assertTrue(p.kimlik and p.kaynak and p.aciklama)
            self.assertIn(p.tur, ("kuramsal", "model"))
        # Sahillioğlu'na dayanan liste tarihçi doğrulamalı kronoloji gibi sunulmaz
        hibrit = mali.PROFILLER["mali-sahillioglu-hibrit"]
        self.assertEqual(hibrit.tur, "model")
        self.assertIn("doğrulanmış kronoloji değildir", hibrit.aciklama)

    def test_1154_reddedilmez_aday_doner(self):
        s = ot.cevir_sonuc("mali", 1154, "Mart", 1)
        self.assertIsNone(s.miladi)
        self.assertEqual(s.durum, "profil-disi")
        self.assertIn(date(1742, 3, 12), [a.miladi for a in s.adaylar])
        self.assertTrue(s.uyarilar)

    def test_1155_belirsiz(self):
        s = ot.cevir_sonuc("mali", 1155, "Mart", 1)
        self.assertEqual(s.miladi, date(1742, 3, 12))
        self.assertEqual(s.durum, "belirsiz")
        self.assertEqual(s.model, "mali-akgur-kural")
        # hibrit modelde 1155 sıvış yılıdır: aynı gün o modelde 1154 diye etiketlenir
        self.assertTrue(any("mali-sahillioglu-hibrit" in u for u in s.uyarilar), s.uyarilar)

    def test_1839_1840_gecisi_isaretli(self):
        s = ot.cevir_sonuc("mali", 1254, "Haziran", 1)
        self.assertEqual((s.miladi, s.durum), (date(1839, 6, 13), "belirsiz"))
        self.assertTrue(any("1839" in u for u in s.uyarilar), s.uyarilar)
        s = ot.cevir_sonuc("mali", 1255, "Haziran", 1)
        # 0.5.1 (OT-R2-01): hiçbir model 1255'i kullanmıyor -> "cozulemedi"
        self.assertEqual((s.miladi, s.durum), (None, "cozulemedi"))
        self.assertTrue(any("1839" in u for u in s.uyarilar), s.uyarilar)
        self.assertEqual(ot.cevir_sonuc("mali", 1256, "Mart", 1).durum, "kural")

    def test_uzak_yil_model_durumu(self):
        s = ot.cevir_sonuc("mali", 1200, "Mart", 1)
        self.assertEqual((s.miladi, s.durum), (date(1786, 3, 12), "model"))

    def test_profil_secimi(self):
        s = ot.cevir_sonuc("mali", 1154, 3, 1, profil="mali-sahillioglu-hibrit")
        self.assertEqual(s.miladi, date(1742, 3, 12))
        self.assertEqual(s.model, "mali-sahillioglu-hibrit")
        with self.assertRaises(ValueError):
            ot.cevir_sonuc("mali", 1200, 3, 1, profil="yok-boyle-profil")


class OT02_AyniDosyaVeriKaybi(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.yol = Path(self.d.name) / "katalog.csv"
        self.icerik = "belge,tarih\nA,15 Şubat 1332\n"
        self.yol.write_text(self.icerik, encoding="utf-8")

    def tearDown(self):
        self.d.cleanup()

    def test_ayni_dosya_reddedilir_ve_korunur(self):
        kod, _, hata = _sessiz(["toplu", str(self.yol), "--sutun", "tarih", "--takvim", "rumi",
                                "-o", str(self.yol)])
        self.assertEqual(kod, 2)
        self.assertIn("aynı", hata)
        self.assertEqual(self.yol.read_text(encoding="utf-8"), self.icerik)

    def test_sembolik_ve_sert_baglanti(self):
        sembol = Path(self.d.name) / "sembol.csv"
        sert = Path(self.d.name) / "sert.csv"
        try:
            os.symlink(self.yol, sembol)
            os.link(self.yol, sert)
        except (OSError, NotImplementedError):
            self.skipTest("bağlantı oluşturulamadı")
        for cikti in (sembol, sert):
            kod, _, _ = _sessiz(["toplu", str(self.yol), "--sutun", "tarih", "--takvim", "rumi",
                                 "-o", str(cikti)])
            self.assertEqual(kod, 2)
        self.assertEqual(self.yol.read_text(encoding="utf-8"), self.icerik)

    def test_hata_olursa_eski_cikti_korunur(self):
        cikti = Path(self.d.name) / "sonuc.csv"
        cikti.write_text("eski", encoding="utf-8")
        kod, _, _ = _sessiz(["toplu", str(self.yol), "--sutun", "olmayan", "--takvim", "rumi",
                             "-o", str(cikti)])
        self.assertEqual(kod, 2)
        self.assertEqual(cikti.read_text(encoding="utf-8"), "eski")
        self.assertEqual(sorted(p.name for p in Path(self.d.name).iterdir()),
                         ["katalog.csv", "sonuc.csv"])

    def test_basarili_yazim(self):
        cikti = Path(self.d.name) / "sonuc.csv"
        kod, _, _ = _sessiz(["toplu", str(self.yol), "--sutun", "tarih", "--takvim", "rumi",
                             "-o", str(cikti)])
        self.assertEqual(kod, 0)
        self.assertIn("1917-02-28", cikti.read_text(encoding="utf-8"))


class OT04_TekSonucSemasi(unittest.TestCase):
    def test_sonuc_alanlari(self):
        for takvim, metin in (("hicri", "12 Rebîülevvel 1300"), ("rumi", "15 Şubat 1332"),
                              ("mali", "1 Mart 1155")):
            s = ot.metinden_sonuc(metin, takvim)
            for alan in ("model", "adaylar", "uyarilar", "kaynak", "tarih_turu",
                         "belgesel_dogrulama", "durum"):
                self.assertTrue(hasattr(s, alan), alan)
            self.assertTrue(s.model and s.kaynak and s.tarih_turu)

    def test_bul_belirsizligi_tasir(self):
        b = ot.tarihleri_bul("1 Mart 1155")[0]
        self.assertEqual(b.miladi, date(1742, 3, 12))
        self.assertEqual(b.durum, "belirsiz")
        self.assertEqual(b.model, "mali-akgur-kural")
        self.assertTrue(b.uyarilar)

    def test_csv_belirsizligi_tasir(self):
        c = io.StringIO()
        ozet = ot.csv_cevir(io.StringIO("tarih\n1 Mart 1155\n1 Mart 1200\n"), c, "tarih", "mali")
        satirlar = c.getvalue().splitlines()
        self.assertIn("durum", satirlar[0])
        self.assertIn("model", satirlar[0])
        self.assertIn("belirsiz", satirlar[1])
        self.assertIn("mali-sahillioglu-hibrit", satirlar[1])
        self.assertEqual((ozet.cevrilen, ozet.belirsiz, ozet.hatali), (1, 1, 0))

    def test_hicri_aritmetik_durumu(self):
        s = ot.cevir_sonuc("hicri", 1300, 3, 12)
        self.assertEqual(s.durum, "aritmetik")
        self.assertEqual(s.model, "hicri-tablo-II-sivil")
        self.assertEqual(s.aralik, ot.olasi_aralik(1300, 3, 12))

    def test_cli_bul_durumu_yazar(self):
        with tempfile.TemporaryDirectory() as d:
            y = Path(d) / "b.txt"
            y.write_text("fî 1 Mart sene 1155", encoding="utf-8")
            kod, cikti, _ = _sessiz(["bul", str(y)])
        self.assertEqual(kod, 0)
        self.assertIn("belirsiz", cikti)


class OT03_GozlemselOtuzuncuGun(unittest.TestCase):
    def test_30_safer_aday(self):
        s = ot.cevir_sonuc("hicri", 1300, "Safer", 30)
        self.assertEqual(s.durum, "profil-disi")
        self.assertIsNone(s.miladi)
        self.assertEqual(s.adaylar[0].miladi, ot.hicri_to_miladi(1300, 3, 1))
        self.assertIsNotNone(s.aralik)

    def test_31_gun_gecersiz(self):
        s = ot.cevir_sonuc("hicri", 1300, "Safer", 31)
        self.assertEqual(s.durum, "gecersiz")
        self.assertEqual(s.adaylar, ())
        self.assertTrue(s.hata)


class OT05_TopluSutunlar(unittest.TestCase):
    def test_cakisan_sutun_reddedilir(self):
        with self.assertRaises(ValueError):
            ot.csv_cevir(io.StringIO("tarih,miladi\n15 Şubat 1332,x\n"), io.StringIO(),
                         "tarih", "rumi")

    def test_onek_ile_korunur(self):
        c = io.StringIO()
        ot.csv_cevir(io.StringIO("tarih,miladi\n15 Şubat 1332,elle\n"), c, "tarih", "rumi",
                     onek="ot_")
        bas, satir = c.getvalue().splitlines()
        self.assertTrue(bas.startswith("tarih,miladi,ot_miladi"))
        self.assertTrue(satir.startswith("15 Şubat 1332,elle,1917-02-28"))

    def test_fazla_alanli_satir_isi_kesmez(self):
        c = io.StringIO()
        ozet = ot.csv_cevir(io.StringIO("tarih,not\n15 Şubat 1332,a,FAZLA\n1 Mart 1333,b\n"),
                            c, "tarih", "rumi")
        self.assertEqual((ozet.toplam, ozet.hatali, ozet.cevrilen), (2, 1, 1))
        self.assertIn("FAZLA", c.getvalue())

    def test_yinelenen_baslik_reddedilir(self):
        with self.assertRaises(ValueError):
            ot.csv_cevir(io.StringIO("tarih,a,a\n1 Mart 1333,1,2\n"), io.StringIO(), "tarih", "rumi")


class OT06_MetindenBulma(unittest.TestCase):
    def test_bilinmeyen_ikinci_sozcuk_sessiz_silinmez(self):
        b = ot.tarihleri_bul("12 Rebiülevvel yanlış 1300")
        self.assertEqual(len(b), 1)
        self.assertEqual(b[0].durum, "belirsiz")
        self.assertTrue(any("yanlış" in u for u in b[0].uyarilar))

    def test_uc_haneli_yil_ve_gecersiz_gun(self):
        b = ot.tarihleri_bul("1 Muharrem 999 ve 40 Safer 1300")
        self.assertEqual([x.yil for x in b], [999, 1300])
        self.assertEqual(b[0].miladi, ot.hicri_to_miladi(999, 1, 1))
        self.assertEqual(b[1].durum, "gecersiz")

    def test_modern_ay_adi_ve_mali_varsayimi(self):
        b = ot.tarihleri_bul("5 Ekim 1200")[0]
        self.assertEqual(b.takvim, "mali")
        self.assertEqual(b.durum, "belirsiz")
        self.assertTrue(any("Malî" in u for u in b.uyarilar))

    def test_miladi_yil_yine_yakalanmaz(self):
        self.assertEqual(ot.tarihleri_bul("12 Mart 1917 günü"), [])


class OT07_DisKaynak(unittest.TestCase):
    def test_dogrulama_kaynak_alanlari(self):
        import csv
        yol = Path(__file__).resolve().parent.parent / "veri" / "dogrulama.csv"
        with yol.open(encoding="utf-8") as f:
            satirlar = list(csv.DictReader(f))
        for alan in ("eser", "sayfa", "belge_no", "url_doi", "tarih_rejimi", "transkripsiyon",
                     "kaynak_turu"):
            self.assertIn(alan, satirlar[0])
        self.assertTrue(any(s["olay"].startswith("698 sayılı") for s in satirlar))

    def test_capraz_kontrol_sahte_modul_kullanmaz(self):
        yol = Path(__file__).resolve().parent.parent / "dev" / "capraz_kontrol.py"
        self.assertNotIn("types.ModuleType", yol.read_text(encoding="utf-8"))


class OT08_SinirDenetimleri(unittest.TestCase):
    def test_negatif_sapma(self):
        with self.assertRaises(ValueError):
            ot.olasi_aralik(1300, 1, 1, -2)
        with self.assertRaises(ValueError):
            ot.hafta_gunuyle_esle(1300, 1, 1, "Cuma", -1)

    def test_kesirli_gun(self):
        with self.assertRaises(ot.GecersizTarih):
            ot.hicri_to_miladi(1300, 1, 1.5)
        self.assertEqual(ot.cevir_sonuc("hicri", 1300, 1, 1.5).durum, "gecersiz")

    def test_cok_buyuk_yil(self):
        with self.assertRaises(ot.GecersizTarih):
            ot.hicri_to_miladi(99999, 1, 1)
        self.assertEqual(ot.cevir_sonuc("hicri", 99999, 1, 1).durum, "gecersiz")

    def test_ters_tablo(self):
        with self.assertRaises(ValueError):
            ot.muharrem_tablosu(io.StringIO(), 10, 5)


class OT09_OzelSivisListesi(unittest.TestCase):
    def test_gecersiz_listeler(self):
        for liste in ((1121, 1121, 1154, 1188, 1221, 1255), (1121, 1154, 1188, 1221, 1256),
                      (1050, 1121, 1154, 1188, 1221, 1255)):
            with self.subTest(liste=liste), self.assertRaises(ValueError):
                mali.mali_to_jdn(1200, 3, 1, sivis=liste)

    def test_sinirli_onbellek(self):
        self.assertIsNotNone(mali._tablo.cache_info().maxsize)


class OT10_Kapsam(unittest.TestCase):
    def test_miladi_komutu_mali_gosterir(self):
        kod, cikti, _ = _sessiz(["miladi", "1800-01-01"])
        self.assertEqual(kod, 0)
        self.assertIn("Malî", cikti)
        self.assertIn("Jülyen", cikti)

    def test_dogrudan_donustur(self):
        self.assertEqual(str(ot.donustur("rumi", 1333, "Mart", 1, "hicri")),
                         str(ot.miladi_to_hicri(date(1917, 3, 1))))
        self.assertEqual(ot.donustur("hicri", 1300, 3, 12, "miladi"), date(1883, 1, 21))


class OT11_1917Mesaji(unittest.TestCase):
    def test_16_28_subat(self):
        with self.assertRaises(ot.GecersizTarih) as h:
            ot.rumi_to_miladi(1332, "Şubat", 20)
        self.assertIn("16-28 Şubat 1332", str(h.exception))
        self.assertNotIn("16-29", str(h.exception))


class OT13_TabloGuvenliCikti(unittest.TestCase):
    def test_formul_hucreleri(self):
        girdi = "belge,tarih\n=HYPERLINK(\"x\"),15 Şubat 1332\n"
        ham, guvenli = io.StringIO(), io.StringIO()
        ot.csv_cevir(io.StringIO(girdi), ham, "tarih", "rumi")
        ot.csv_cevir(io.StringIO(girdi), guvenli, "tarih", "rumi", tablo_guvenli=True)
        self.assertIn('\n"=HYPERLINK', ham.getvalue())
        self.assertIn("'=HYPERLINK", guvenli.getvalue())


class JulyenGosterimi(unittest.TestCase):
    def test_1580(self):
        s = ot.cevir_sonuc("hicri", 987, "Zilhicce", 4)
        self.assertEqual(s.miladi, date(1580, 2, 1))
        self.assertEqual(s.julyen, (1580, 1, 22))
        self.assertIn("öncül Gregoryen", s.gosterim)
        self.assertIn("Jülyen 1580-01-22", s.gosterim)


class GecisSinirlari(unittest.TestCase):
    """Raporun 6.2 maddesi: geçiş yıllarının çevresinde önceki ve sonraki gün."""

    def test_rumi_gecisleri(self):
        cift = [((1332, 2, 15), date(1917, 2, 28)), ((1333, 3, 1), date(1917, 3, 1)),
                ((1333, 12, 31), date(1917, 12, 31)), ((1334, 1, 1), date(1918, 1, 1)),
                ((1341, 12, 31), date(1925, 12, 31)), ((1256, 3, 1), date(1840, 3, 13))]
        for (y, a, g), beklenen in cift:
            self.assertEqual(ot.rumi_to_miladi(y, a, g), beklenen)
        with self.assertRaises(ot.GecersizTarih):
            ot.miladi_to_rumi(date(1926, 1, 1))
        with self.assertRaises(ot.GecersizTarih):
            ot.miladi_to_rumi(date(1840, 3, 12))

    def test_mali_yilbasi_gecisleri(self):
        # Her geçişte Şubat'ın son günü ile ertesi 1 Mart ardışık iki gündür
        for jyil in (1709, 1710, 1742, 1743, 1774, 1775, 1807, 1839):
            with self.subTest(jyil=jyil):
                jdn = mali.julian_to_jdn(jyil, 3, 1)
                y1, a1, g1 = mali.jdn_to_mali(jdn)
                y0, a0, _ = mali.jdn_to_mali(jdn - 1)
                self.assertEqual((a1, g1, a0), (3, 1, 2))
                self.assertGreaterEqual(y1 - y0, 1)
                self.assertEqual(mali.mali_to_jdn(y1, 3, 1), jdn)

    def test_1872_ve_1288(self):
        self.assertEqual(ot.mali_to_miladi(1287, 2, 29), date(1872, 3, 12))
        self.assertEqual(ot.mali_to_miladi(1288, 3, 1), date(1872, 3, 13))


if __name__ == "__main__":
    unittest.main()
