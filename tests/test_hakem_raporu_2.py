"""İkinci dış kod incelemesinin (21 Aralık 2026) P0 karşı örnekleri.

İnceleme bir yapay zekâ aracıyla (ChatGPT) yapıldı; insan hakem incelemesi değildir.

Raporun 7.2 bölümündeki 0.5.1 kabul kapısı ve OT-R2-01 ... OT-R2-06.
Her test beklenen durum ve alanları doğrular; yalnız geçti/kaldı değil.
Testler 0.5.0'da başarısız olacak biçimde yazıldı, sonra kod düzeltildi.
"""
import csv
import dataclasses
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from pathlib import Path

import osmanli_tarih as ot
from osmanli_tarih import mali
from osmanli_tarih.__main__ import main


def _calistir(argv):
    with redirect_stdout(io.StringIO()) as o, redirect_stderr(io.StringIO()) as e:
        kod = main(argv)
    return kod, o.getvalue(), e.getvalue()


class R2_01_YapisalGecersizlikVeCozulemedi(unittest.TestCase):
    def test_1255_cozulemedi(self):
        s = ot.cevir_sonuc("mali", 1255, "Mart", 1)
        self.assertEqual(s.durum, "cozulemedi")
        self.assertIsNone(s.miladi)
        self.assertEqual(s.adaylar, ())
        self.assertIsNone(s.hata)
        self.assertTrue(any("1839-1840" in u for u in s.uyarilar), s.uyarilar)
        self.assertEqual(s.sozluk()["aday_durumu"], "yok-hicbir-model")

    def test_1255_yapisal_gecersizler(self):
        for ay, gun in ((0, 0), (3, 32), (2, 31), (13, 1)):
            with self.subTest(ay=ay, gun=gun):
                s = ot.cevir_sonuc("mali", 1255, ay, gun)
                self.assertEqual(s.durum, "gecersiz")
                self.assertTrue(s.hata)
                self.assertNotIn("sıvış", s.hata)

    def test_1154_yapisal_gecersiz_sivis_mesaji_vermez(self):
        s = ot.cevir_sonuc("mali", 1154, 2, 31)
        self.assertEqual(s.durum, "gecersiz")
        self.assertNotIn("sıvış", s.hata)

    def test_1255_subat_29_yapisal_gecerli(self):
        # Jülyen 1840 artık yıldır; 29 Şubat 1255 yapısal olarak mümkündür
        self.assertEqual(ot.cevir_sonuc("mali", 1255, 2, 29).durum, "cozulemedi")


class R2_02_ProfilKimligi(unittest.TestCase):
    def test_rezerv_kimlik_farkli_liste_reddedilir(self):
        sahte = dataclasses.replace(mali.AKGUR_KURAL, sivis=mali.SAHILLIOGLU_HIBRIT.sivis)
        with self.assertRaises(ValueError):
            ot.cevir_sonuc("mali", 1154, 3, 1, profil=sahte)
        with self.assertRaises(ValueError):
            ot.mali_to_miladi(1300, 3, 1, profil=sahte)   # 1256 sonrası da denetlenir

    def test_ozel_liste_ozeti_tasir(self):
        s = ot.cevir_sonuc("mali", 1154, 3, 1, sivis=mali.SAHILLIOGLU_HIBRIT.sivis)
        self.assertTrue(s.model.startswith("mali-ozel-"))
        self.assertEqual(s.model_parametreleri["sivis_ozeti"],
                         mali.SAHILLIOGLU_HIBRIT.ozet)
        self.assertEqual(s.model_parametreleri["sivis"], list(mali.SAHILLIOGLU_HIBRIT.sivis))
        self.assertEqual(s.model_turu, "model")

    def test_ozel_kimlikli_profil_kabul(self):
        p = mali.MaliProfil("benim-modelim", "Deneme", mali.SAHILLIOGLU_HIBRIT.sivis, "model",
                            "deneme", "deneme")
        s = ot.cevir_sonuc("mali", 1154, 3, 1, profil=p)
        self.assertEqual((s.miladi, s.model), (date(1742, 3, 12), "benim-modelim"))

    def test_ozet_kararlı(self):
        self.assertEqual(len(mali.AKGUR_KURAL.ozet), 64)
        self.assertNotEqual(mali.AKGUR_KURAL.ozet, mali.SAHILLIOGLU_HIBRIT.ozet)


class R2_03_KanitZinciriDisaAktarim(unittest.TestCase):
    ALANLAR = ("kaynak", "tarih_turu", "belgesel_dogrulama", "rejim", "model_turu",
               "model_parametreleri", "aday_durumu", "adaylar_json", "paket_surumu")

    def test_sozluk_alanlari(self):
        d = ot.cevir_sonuc("mali", 1155, 3, 1).sozluk()
        for alan in self.ALANLAR:
            self.assertIn(alan, d)
        self.assertEqual(d["rejim"], "Gregoryen")
        self.assertEqual(d["model_turu"], "kuramsal")
        self.assertEqual(d["aday_durumu"], "var")
        adaylar = json.loads(d["adaylar_json"])
        self.assertTrue(all({"miladi", "modeller"} <= set(a) for a in adaylar))
        self.assertTrue(all("sivis_ozeti" in m for a in adaylar for m in a["modeller"]))
        self.assertEqual(json.loads(d["model_parametreleri"])["sivis_ozeti"],
                         mali.AKGUR_KURAL.ozet)

    def test_aday_durumu_degerleri(self):
        self.assertEqual(ot.cevir_sonuc("rumi", 1300, 3, 1).sozluk()["aday_durumu"], "uygulanmaz")
        self.assertEqual(ot.cevir_sonuc("mali", 1200, 3, 1).sozluk()["aday_durumu"], "tek-sonuc")
        self.assertEqual(ot.cevir_sonuc("hicri", 1300, 2, 31).sozluk()["aday_durumu"], "yok-gecersiz")

    def test_csv_kaynak_sutunlari(self):
        c = io.StringIO()
        ot.csv_cevir(io.StringIO("tarih\n1 Mart 1155\n"), c, "tarih", "mali")
        satir = next(csv.DictReader(io.StringIO(c.getvalue())))
        for alan in self.ALANLAR:
            self.assertIn(alan, satir)
        self.assertIn("Akgür", satir["kaynak"])

    def test_ters_yon_json(self):
        d = ot.miladi_sonuc(date(1742, 3, 12))
        json.dumps(d)   # serileşebilir
        self.assertEqual(d["mali"]["secili"]["tarih"], "1 Mart 1155")
        self.assertEqual(d["mali"]["durum"], "belirsiz")
        self.assertIn("mali-sahillioglu-hibrit",
                      [a["model"] for a in d["mali"]["adaylar"]])
        self.assertEqual(d["hicri"]["model"], "hicri-tablo-II-sivil")
        self.assertEqual(d["rumi"]["durum"], "kapsam-disi")

    def test_cli_json(self):
        kod, cikti, _ = _calistir(["mali", "1 Mart 1155", "--json"])
        self.assertEqual(kod, 0)
        self.assertEqual(json.loads(cikti)["durum"], "belirsiz")
        kod, cikti, _ = _calistir(["miladi", "1742-03-12", "--json"])
        self.assertEqual(json.loads(cikti)["mali"]["durum"], "belirsiz")

    def test_bul_cli_her_satirda_model(self):
        with tempfile.TemporaryDirectory() as d:
            y = Path(d) / "b.txt"
            y.write_text("15 Şubat 1332 ve 40 Safer 1300", encoding="utf-8")
            _, cikti, _ = _calistir(["bul", str(y)])
        satirlar = cikti.strip().splitlines()
        self.assertEqual(len(satirlar), 2)
        self.assertIn("rumi-resmi-1840-1925", satirlar[0])
        self.assertIn("hicri-tablo-II-sivil", satirlar[1])


class R2_04_KayipsizRedVeKatiMod(unittest.TestCase):
    GIRDI = "tarih,not\n15 Şubat 1332,a,FAZLA,\"x,y\"\n1 Mart 1333\n1 Mart 1334,b\n"

    def test_fazla_ve_eksik_alan_kayipsiz(self):
        cikti, ret = io.StringIO(), io.StringIO()
        ozet = ot.csv_cevir(io.StringIO(self.GIRDI), cikti, "tarih", "rumi", reddedilen=ret)
        self.assertEqual((ozet.toplam, ozet.hatali, ozet.cevrilen, ozet.reddedilen), (3, 2, 1, 2))
        satirlar = list(csv.reader(io.StringIO(ret.getvalue())))
        self.assertEqual(satirlar[0][:2], ["satir_no", "neden"])
        self.assertEqual(satirlar[1][2:], ["15 Şubat 1332", "a", "FAZLA", "x,y"])
        self.assertEqual(satirlar[2][2:], ["1 Mart 1333"])   # eksik alan, boşla karışmaz
        ana = list(csv.DictReader(io.StringIO(cikti.getvalue())))
        self.assertEqual(json.loads(ana[0]["ham_alanlar"]), ["15 Şubat 1332", "a", "FAZLA", "x,y"])
        self.assertEqual(json.loads(ana[1]["ham_alanlar"]), ["1 Mart 1333"])

    def test_cli_kati_cikis_kodu(self):
        with tempfile.TemporaryDirectory() as d:
            g = Path(d) / "g.csv"
            g.write_text("tarih\n1 Mart 1155\n15 Şubat 1332\n", encoding="utf-8")
            kod, _, _ = _calistir(["toplu", str(g), "--sutun", "tarih", "--takvim", "mali",
                                   "-o", str(Path(d) / "o.csv")])
            self.assertEqual(kod, 0)
            kod, _, hata = _calistir(["toplu", str(g), "--sutun", "tarih", "--takvim", "mali",
                                      "-o", str(Path(d) / "o.csv"), "--kati"])
            self.assertEqual(kod, 1)
            self.assertIn("1 belirsiz", hata)
            g.write_text("tarih\n40 Mart 1300\n", encoding="utf-8")
            kod, _, _ = _calistir(["toplu", str(g), "--sutun", "tarih", "--takvim", "rumi",
                                   "-o", str(Path(d) / "o.csv")])
            self.assertEqual(kod, 1)   # geçersiz satır varsa katı mod olmadan da 1

    def test_cli_reddedilen_dosyasi(self):
        with tempfile.TemporaryDirectory() as d:
            g = Path(d) / "g.csv"
            g.write_text(self.GIRDI, encoding="utf-8")
            r = Path(d) / "red.csv"
            kod, _, _ = _calistir(["toplu", str(g), "--sutun", "tarih", "--takvim", "rumi",
                                   "-o", str(Path(d) / "o.csv"), "--reddedilen", str(r)])
            self.assertEqual(kod, 1)
            self.assertIn("FAZLA", r.read_text(encoding="utf-8"))

    def test_unicode_formul_ve_satir_basi(self):
        g = "a,tarih\n\uff1dHYPERLINK(1),1 Mart 1333\n\"\nx\",1 Mart 1333\n"
        c = io.StringIO()
        ot.csv_cevir(io.StringIO(g), c, "tarih", "rumi", tablo_guvenli=True)
        satirlar = list(csv.reader(io.StringIO(c.getvalue())))
        self.assertTrue(satirlar[1][0].startswith("'\uff1d"))
        self.assertTrue(satirlar[2][0].startswith("'\n"))


class R2_05_MetinVeSinirlar(unittest.TestCase):
    def test_kisaltma_buyuk_kucuk_harf(self):
        for metin in ("29/za/1306", "29/ZA/1306", "29.za.1306"):
            with self.subTest(metin=metin):
                b = ot.tarihleri_bul(metin)
                self.assertEqual(len(b), 1)
                self.assertEqual((b[0].takvim, b[0].ay, b[0].miladi),
                                 ("hicri", 11, ot.hicri_to_miladi(1306, 11, 29)))
        self.assertEqual(ot.tarihleri_bul("29 za 1306"), [])   # boşlukla küçük harf aranmaz

    def test_uc_haneli_gun_gecersiz_bulgu(self):
        b = ot.tarihleri_bul("100 Safer 1300")
        self.assertEqual(len(b), 1)
        self.assertEqual((b[0].gun, b[0].durum), (100, "gecersiz"))

    def test_iki_bilinmeyen_sozcuk(self):
        b = ot.tarihleri_bul("12 Rebiülevvel yanlış fazla 1300")
        self.assertEqual(len(b), 1)
        self.assertEqual(b[0].durum, "belirsiz")
        self.assertTrue(any("yanlış fazla" in u for u in b[0].uyarilar))

    def test_iki_sozcuklu_ay_ve_sene(self):
        b = ot.tarihleri_bul("fî 15 Teşrîn-i Evvel sene 1210 tarihli")
        self.assertEqual((b[0].takvim, b[0].ay), ("mali", 10))
        self.assertFalse(any("tanınmayan" in u for u in b[0].uyarilar))

    def test_9999_siniri(self):
        s = ot.cevir_sonuc("hicri", 9666, 4, 2)
        self.assertEqual((s.durum, s.miladi), ("aritmetik", date(9999, 12, 31)))
        self.assertEqual(s.aralik[1], date(9999, 12, 31))
        self.assertTrue(any("kırpıldı" in u for u in s.uyarilar))
        self.assertEqual(ot.cevir_sonuc("hicri", 9666, 4, 3).durum, "gecersiz")

    def test_tasan_sapma(self):
        with self.assertRaises(ValueError):
            ot.olasi_aralik(1300, 1, 1, 10 ** 13)
        with self.assertRaises(ValueError):
            ot.hafta_gunuyle_esle(1300, 1, 1, "Cuma", 10 ** 6)
        with self.assertRaises(ValueError):
            ot.cevir_sonuc("hicri", 1300, 1, 1, sapma=31)
        self.assertEqual(len(ot.olasi_aralik(1300, 1, 1, 30)), 2)


class R2_06_TersDonusum(unittest.TestCase):
    def test_1839_1840_uyarisi_etiketler_ayniyken(self):
        d = ot.miladi_sonuc(date(1839, 6, 13))
        etiketler = {a["tarih"] for a in d["mali"]["adaylar"]} | {d["mali"]["secili"]["tarih"]}
        self.assertEqual(etiketler, {"1 Haziran 1254"})
        self.assertEqual(d["mali"]["durum"], "belirsiz")
        self.assertTrue(any("1839-1840" in u for u in d["mali"]["uyarilar"]))

    def test_1926_sonrasi_mesaj(self):
        d = ot.miladi_sonuc(date(1930, 1, 1))
        self.assertEqual(d["mali"]["durum"], "kapsam-disi")
        self.assertIn("1925", d["mali"]["hata"])
        d = ot.miladi_sonuc(date(1600, 1, 1))
        self.assertIn("1677", d["mali"]["hata"])

    def test_cli_1930(self):
        _, cikti, _ = _calistir(["miladi", "1930-01-01"])
        mali_satiri = next(s for s in cikti.splitlines() if s.startswith("Malî"))
        self.assertIn("1925", mali_satiri)

    def test_profiller_komutu_duyarlilik_listeler(self):
        _, cikti, _ = _calistir(["profiller"])
        self.assertIn("ay-basi-erken-2g", cikti)
        self.assertIn(mali.AKGUR_KURAL.ozet[:12], cikti)


if __name__ == "__main__":
    unittest.main()
