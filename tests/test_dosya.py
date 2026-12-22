"""0.6: dosya komutu, otomatik takvim, sütun seçimi, Excel ve CSV metni."""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import osmanli_tarih as ot  # noqa: E402
from osmanli_tarih import dosya  # noqa: E402
from osmanli_tarih.__main__ import main  # noqa: E402
from osmanli_tarih.toplu import EK_SUTUNLAR  # noqa: E402

try:
    import openpyxl  # noqa: F401
    EXCEL = True
except ImportError:
    EXCEL = False


def _sessiz(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        kod = main(argv)
    return kod, out.getvalue(), err.getvalue()


class OtomatikTakvim(unittest.TestCase):
    def test_hicri_ay_adi(self):
        s = ot.otomatik_sonuc("fî 12 Rebîülevvel sene 1300")
        self.assertEqual((s.takvim, s.miladi, s.durum), ("hicri", date(1883, 1, 21), "aritmetik"))

    def test_katalog_kisaltmasi(self):
        s = ot.otomatik_sonuc("29/Za/1306")
        self.assertEqual(s.takvim, "hicri")
        self.assertEqual(s.miladi, ot.metinden_sonuc("29/Za/1306", "hicri").miladi)

    def test_rumi(self):
        s = ot.otomatik_sonuc("15 Şubat 1332")
        self.assertEqual((s.takvim, s.miladi, s.durum), ("rumi", date(1917, 2, 28), "kural"))

    def test_mali_varsayimi_belirsiz_ve_uyarili(self):
        s = ot.otomatik_sonuc("1 Mart 1200")
        self.assertEqual(s.takvim, "mali")
        self.assertEqual(s.miladi, ot.mali_to_miladi(1200, "Mart", 1))
        self.assertEqual(s.durum, "belirsiz")
        self.assertTrue(any("Malî takvim varsayıldı" in u for u in s.uyarilar))

    def test_acik_takvimle_ayni_gun(self):
        for metin, takvim in (("12 Rebîülevvel 1300", "hicri"), ("1 Mart 1333", "rumi"),
                              ("7 Zilhicce 1293", "hicri")):
            self.assertEqual(ot.otomatik_sonuc(metin).miladi,
                             ot.metinden_sonuc(metin, takvim).miladi, metin)

    def test_ay_adi_yoksa_gecersiz(self):
        s = ot.otomatik_sonuc("12/3/1300")
        self.assertEqual((s.takvim, s.durum, s.miladi), ("bilinmiyor", "gecersiz", None))
        self.assertIn("Takvim tanınamadı", s.hata)

    def test_iki_tarih_gecersiz(self):
        s = ot.otomatik_sonuc("12 Rebîülevvel 1300 ve 15 Şubat 1332")
        self.assertEqual(s.durum, "gecersiz")
        self.assertIn("2 tarih", s.hata)

    def test_bos(self):
        self.assertEqual(ot.otomatik_sonuc("  ").hata, "Boş hücre")

    def test_tarih_disi_metin_belirsiz(self):
        s = ot.otomatik_sonuc("12 Rebîülevvel 1300 (okunamadı?)")
        self.assertEqual(s.durum, "belirsiz")
        self.assertEqual(s.miladi, date(1883, 1, 21))
        self.assertTrue(any("tarih dışı metin" in u for u in s.uyarilar))

    def test_noktalama_belirsiz_yapmaz(self):
        self.assertEqual(ot.otomatik_sonuc("15 Şubat 1332.").durum, "kural")

    def test_gecersiz_gun_gecersiz_kalir(self):
        self.assertEqual(ot.otomatik_sonuc("32 Mart 1300").durum, "gecersiz")

    def test_hucre_cevir_takvim_denetimi(self):
        with self.assertRaises(ValueError):
            ot.hucre_cevir("1 Mart 1300", "miladi")
        self.assertEqual(ot.hucre_cevir("1 Mart 1300", "rumi").durum, "kural")


class SutunSecimi(unittest.TestCase):
    satirlar = [["A-1", "12 Rebîülevvel 1300", "x"], ["A-2", "15 Şubat 1332", "y"]]

    def test_ada_gore_buyuk_kucuk_harf(self):
        self.assertEqual(dosya.sutun_sec(["no", "Tarih", "not"], self.satirlar), "Tarih")
        self.assertEqual(dosya.sutun_sec(["no", "DATE", "not"], self.satirlar), "DATE")

    def test_adinda_gecen(self):
        self.assertEqual(dosya.sutun_sec(["no", "belge_tarihi", "not"], self.satirlar),
                         "belge_tarihi")

    def test_icerige_gore(self):
        self.assertEqual(dosya.sutun_sec(["no", "zaman", "not"], self.satirlar), "zaman")

    def test_karar_verilemezse_hata(self):
        with self.assertRaises(ValueError):
            dosya.sutun_sec(["a", "b"], [["x", "y"], ["z", "w"]])
        with self.assertRaises(ValueError):   # iki sütun eşit tutuyor
            dosya.sutun_sec(["a", "b"], [["1 Mart 1300", "2 Mart 1300"]])


class TabloCevir(unittest.TestCase):
    baslik = ["no", "tarih"]
    satirlar = [["1", "12 Rebîülevvel 1300"], ["2", "1 Mart 1155"], ["3", "12/3/1300"],
                ["4", "15 Şubat 1332", "fazla"], [], ["", ""]]

    def test_sade_sutunlar_ve_sayilar(self):
        t = dosya.tablo_cevir(self.baslik, self.satirlar)
        self.assertEqual(t.baslik, self.baslik + list(dosya.SADE_SUTUNLAR))
        self.assertEqual(len(t.satirlar), 4)   # boş satırlar atlanır
        o = t.ozet
        self.assertEqual((o.toplam, o.cevrilen, o.belirsiz, o.hatali, o.reddedilen),
                         (4, 1, 1, 2, 1))
        self.assertEqual((o.sutun, o.takvim), ("tarih", "otomatik"))
        self.assertEqual(o.takvimler, {"hicri": 1, "mali": 1, "bilinmiyor": 1})
        ilk = dict(zip(t.baslik, t.satirlar[0]))
        self.assertEqual((ilk["no"], ilk["takvim"], ilk["miladi"], ilk["durum"]),
                         ("1", "hicri", "1883-01-21", "aritmetik"))
        self.assertEqual(ilk["paket_surumu"], ot.__version__)
        bozuk = dict(zip(t.baslik, t.satirlar[3]))
        self.assertEqual(bozuk["durum"], "gecersiz")
        self.assertIn("fazla", bozuk["hata"])   # ham alanlar kaybolmaz

    def test_tum_sutunlar(self):
        t = dosya.tablo_cevir(self.baslik, self.satirlar, tum_sutunlar=True)
        self.assertEqual(t.baslik, self.baslik + ["takvim", *EK_SUTUNLAR])
        bozuk = dict(zip(t.baslik, t.satirlar[3]))
        self.assertEqual(bozuk["ham_alanlar"], '["4", "15 Şubat 1332", "fazla"]')

    def test_acik_takvim_toplu_ile_ayni(self):
        satirlar = [["1", "12 Rebîülevvel 1300"], ["2", "29/Za/1306"]]
        t = dosya.tablo_cevir(self.baslik, satirlar, "tarih", "hicri", tum_sutunlar=True)
        g, c = io.StringIO("no,tarih\n1,12 Rebîülevvel 1300\n2,29/Za/1306\n"), io.StringIO()
        ot.csv_cevir(g, c, "tarih", "hicri")
        toplu_satirlari = [s.split(",") for s in c.getvalue().splitlines()[1:]]
        for a, b in zip(t.satirlar, toplu_satirlari):
            self.assertEqual(a[2 + 1], b[2])   # miladi
            self.assertEqual(a[2 + 6], b[7])   # durum

    def test_excel_kipinde_kisa_satir_bozuk_degil(self):
        t = dosya.tablo_cevir(["tarih", "not"], [["15 Şubat 1332"]], kati_satir=False)
        self.assertEqual(t.ozet.reddedilen, 0)
        self.assertEqual(t.satirlar[0][:2], ["15 Şubat 1332", ""])

    def test_cakisan_ve_yinelenen_sutun(self):
        with self.assertRaises(ValueError):
            dosya.tablo_cevir(["tarih", "durum"], [["1 Mart 1300", "x"]])
        t = dosya.tablo_cevir(["tarih", "durum"], [["1 Mart 1300", "x"]], onek="ot_")
        self.assertIn("ot_durum", t.baslik)
        with self.assertRaises(ValueError):
            dosya.tablo_cevir(["tarih", "tarih"], [])
        with self.assertRaises(ValueError):
            dosya.tablo_cevir(["no", "tarih"], [], sutun="yok")


class DosyaCevir(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dizin = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_csv_varsayilan_cikti_bom_ve_ayirici(self):
        girdi = self.dizin / "katalog.csv"
        icerik = "no;belge tarihi;not\n1;12 Rebîülevvel 1300;=SUM(A1)\n2;15 Şubat 1332;\n"
        girdi.write_text(icerik, encoding="utf-8")
        ozet = ot.dosya_cevir(girdi)
        cikti = self.dizin / "katalog-cevrilmis.csv"
        self.assertEqual(Path(ozet.cikti), cikti)
        self.assertEqual(girdi.read_text(encoding="utf-8"), icerik)   # girdi değişmez
        ham = cikti.read_bytes()
        self.assertTrue(ham.startswith(b"\xef\xbb\xbf"))
        satirlar = ham.decode("utf-8-sig").splitlines()
        self.assertTrue(satirlar[0].startswith("no;belge tarihi;not;takvim;miladi"))
        self.assertIn(";'=SUM(A1);", satirlar[1])   # formül koruması
        self.assertEqual((ozet.sutun, ozet.cevrilen, ozet.hatali), ("belge tarihi", 2, 0))
        ot.dosya_cevir(girdi, self.dizin / "ham.csv", tablo_guvenli=False)
        self.assertIn(";=SUM(A1);", (self.dizin / "ham.csv").read_text(encoding="utf-8-sig"))

    def test_ayni_dosyaya_yazmaz(self):
        girdi = self.dizin / "a.csv"
        girdi.write_text("tarih\n1 Mart 1300\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            ot.dosya_cevir(girdi, girdi)
        self.assertEqual(girdi.read_text(encoding="utf-8"), "tarih\n1 Mart 1300\n")

    def test_sayfa_yalniz_excel(self):
        girdi = self.dizin / "a.csv"
        girdi.write_text("tarih\n1 Mart 1300\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            ot.dosya_cevir(girdi, sayfa="Sayfa1")

    def test_csv_metni(self):
        metin, ozet = ot.csv_metni_cevir("\ufeffno,tarih\n1,15 Şubat 1332\n")
        self.assertTrue(metin.startswith("no,tarih,takvim,miladi"))
        self.assertIn("1917-02-28", metin)
        self.assertEqual(ozet.cevrilen, 1)

    @unittest.skipUnless(EXCEL, "openpyxl kurulu değil")
    def test_excel_gidis_donus(self):
        import openpyxl
        girdi = self.dizin / "katalog.xlsx"
        kitap = openpyxl.Workbook()
        ws = kitap.active
        ws.title = "Fon"
        ws.append(["Dosya No", "Tarih", "Not"])
        ws.append([101, "29/Za/1306", "x"])
        ws.cell(row=2, column=3).value = "=1+1"
        ws.cell(row=2, column=3).data_type = "s"   # formül değil, metin
        ws.append([102.0, "1 Mart 1333", None])
        ws.append([103, "12/3/1300"])
        diger = kitap.create_sheet("Diger")
        diger.append(["tarih"])
        diger.append(["15 Şubat 1332"])
        kitap.save(girdi)
        ozet = ot.dosya_cevir(girdi)
        self.assertEqual((ozet.toplam, ozet.cevrilen, ozet.hatali, ozet.reddedilen), (3, 2, 1, 0))
        sonuc = openpyxl.load_workbook(self.dizin / "katalog-cevrilmis.xlsx")
        self.assertEqual(sonuc.sheetnames, ["sonuc", "aciklama"])
        ws = sonuc["sonuc"]
        baslik = [h.value for h in ws[1]]
        self.assertEqual(baslik[:3], ["Dosya No", "Tarih", "Not"])
        satir = {b: h.value for b, h in zip(baslik, ws[2])}
        self.assertEqual(satir["Dosya No"], "101")
        self.assertEqual(satir["Not"], "=1+1")
        self.assertEqual(ws.cell(row=2, column=3).data_type, "s")   # formül değil
        self.assertEqual(satir["miladi"], ot.metinden_sonuc("29/Za/1306", "hicri")
                         .miladi.isoformat())
        self.assertEqual({b: h.value for b, h in zip(baslik, ws[3])}["Dosya No"], "102")
        aciklama = [r[0] for r in sonuc["aciklama"].iter_rows(values_only=True)]
        self.assertIn("gecersiz", aciklama)
        ozet2 = ot.dosya_cevir(girdi, self.dizin / "diger.csv", sayfa="Diger")
        self.assertEqual(ozet2.cevrilen, 1)
        with self.assertRaises(ValueError):
            ot.dosya_cevir(girdi, sayfa="Yok")


class ExcelYoksa(unittest.TestCase):
    def test_acik_hata_iletisi(self):
        from unittest import mock
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(sys.modules, {"openpyxl": None}):
            yol = Path(d, "a.xlsx")
            yol.write_bytes(b"")
            with self.assertRaisesRegex(ValueError, r"osmanli-tarih\[excel\]"):
                ot.dosya_cevir(yol)
            csv_yol = Path(d, "a.csv")
            csv_yol.write_text("tarih\n15 Şubat 1332\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "openpyxl"):
                ot.dosya_cevir(csv_yol, Path(d, "b.xlsx"))


class DenemeSayfasi(unittest.TestCase):
    """docs/demo.py, tarayıcıdaki sayfanın Pyodide içinde çağırdığı kod."""

    @classmethod
    def setUpClass(cls):
        import importlib.util
        yol = Path(__file__).resolve().parent.parent / "docs" / "demo.py"
        spec = importlib.util.spec_from_file_location("demo_sayfasi", yol)
        cls.demo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.demo)

    def test_islevler(self):
        import json
        self.assertEqual(self.demo.surum(), ot.__version__)
        self.assertIn("mali-akgur-kural", json.loads(self.demo.profiller()))
        j = json.loads(self.demo.tek("15 Şubat 1332"))
        self.assertEqual((j["takvim"], j["miladi"], j["durum"]), ("rumi", "1917-02-28", "kural"))
        self.assertTrue(j["durum_aciklamasi"])
        j = json.loads(self.demo.tek("1 Mart 1154", "mali", "mali-sahillioglu-hibrit"))
        self.assertEqual(j["model"], "mali-sahillioglu-hibrit")
        bulunan = json.loads(self.demo.metin_bul("fî 12 Rebîülevvel sene 1300 ve 29/Za/1306"))
        self.assertEqual([b["metin"] for b in bulunan], ["fî 12 Rebîülevvel sene 1300", "29/Za/1306"])
        j = json.loads(self.demo.csv_cevir("no;tarih\n1;15 Şubat 1332\n"))
        self.assertEqual((j["sutun"], j["cevrilen"]), ("tarih", 1))
        self.assertTrue(j["csv"].startswith("no;tarih;takvim;miladi"))


class Komut(unittest.TestCase):
    def test_cevir(self):
        kod, out, _ = _sessiz(["cevir", "15 Şubat 1332"])
        self.assertEqual(kod, 0)
        self.assertIn("Takvim: rumi", out)
        self.assertIn("1917-02-28", out)
        kod, out, _ = _sessiz(["cevir", "12/3/1300", "--json"])
        self.assertEqual(kod, 2)
        self.assertIn('"durum": "gecersiz"', out)
        kod, _, err = _sessiz(["cevir", "12/3/1300"])
        self.assertEqual(kod, 2)
        self.assertIn("Takvim tanınamadı", err)

    def test_dosya_cikis_kodlari(self):
        with tempfile.TemporaryDirectory() as d:
            temiz = Path(d, "temiz.csv")
            temiz.write_text("tarih\n15 Şubat 1332\n", encoding="utf-8")
            kod, _, err = _sessiz(["dosya", str(temiz)])
            self.assertEqual(kod, 0)
            self.assertIn("temiz-cevrilmis.csv", err)
            belirsiz = Path(d, "b.csv")
            belirsiz.write_text("tarih\n1 Mart 1155\n", encoding="utf-8")
            self.assertEqual(_sessiz(["dosya", str(belirsiz)])[0], 0)
            self.assertEqual(_sessiz(["dosya", str(belirsiz), "--kati"])[0], 1)
            hatali = Path(d, "h.csv")
            hatali.write_text("tarih\n12/3/1300\n", encoding="utf-8")
            self.assertEqual(_sessiz(["dosya", str(hatali)])[0], 1)
            self.assertEqual(_sessiz(["dosya", str(hatali), "--takvim", "hicri",
                                      "-o", str(Path(d, "x.csv"))])[0], 0)
            self.assertEqual(_sessiz(["dosya", str(Path(d, "yok.csv"))])[0], 2)


if __name__ == "__main__":
    unittest.main()
