"""Bir tablo dosyasındaki (CSV ya da Excel) tarih sütununu kolayca çevirir.

``toplu.csv_cevir`` bütün seçenekleri açıkça ister. Bu modül araştırmacının
dosyasını olduğu gibi almak için kısayollar ekler:

- **Sütun:** verilmezse adı ``tarih`` ya da ``date`` olan (ya da adında bunlar
  geçen) sütun seçilir; o da yoksa değerlerinin çoğu tarih olarak okunan sütun.
  Karar verilemezse iş reddedilir ve sütun adı istenir.
- **Takvim:** ``otomatik`` (varsayılan) her hücrenin takvimini ay adından
  çıkarır (``tarihleri_bul`` ile aynı kurallar): Hicrî ay adı ya da katalog
  kısaltması Hicrî; Jülyen ay adı ve 1256 ve sonrası yıl Rumî; 1256 öncesi yıl
  Malî varsayılır, uyarı yazılır ve sonuç ``belirsiz`` olur. Ay adı olmayan
  hücrelerde (ör. ``12/3/1300``) takvim seçilemez; ``hicri``, ``rumi`` ya da
  ``mali`` verilmelidir.
- **Dosya türü:** ``.csv``, ``.tsv``, ``.txt`` ve ``.xlsx``. Excel desteği
  isteğe bağlı ``openpyxl`` paketiyle çalışır: ``pip install "osmanli-tarih[excel]"``.
- **Sade sütunlar:** varsayılan olarak okunması kolay bir sütun takımı eklenir
  (``SADE_SUTUNLAR``); ``tum_sutunlar=True`` ``toplu.EK_SUTUNLAR``'ın hepsini
  ekler. Her iki takımda da ``durum``, ``model`` ve ``uyari`` bulunur: sonucun
  hangi modele dayandığı ve belgeyle doğrulanmadığı satırda görünür.

Girdi dosyasına dokunulmaz; çıktı varsayılan olarak girdinin yanına
``<ad>-cevrilmis.<uzantı>`` adıyla yazılır. Excel çıktısına sütun ve durum
açıklamalarının bulunduğu ikinci bir sayfa eklenir.
"""
from __future__ import annotations

import contextlib
import csv
import dataclasses
import io
import json
import os
import re
import tempfile
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

from . import bul
from ._surum import SURUM
from .sonuc import Sonuc, metinden_sonuc
from .toplu import EK_SUTUNLAR

TAKVIMLER = ("otomatik", "hicri", "rumi", "mali")
SADE_SUTUNLAR = ("takvim", "miladi", "julyen", "gun_adi", "olasi_bas", "olasi_son", "durum",
                 "model", "adaylar", "uyari", "hata", "belgesel_dogrulama", "paket_surumu")
TUM_SUTUNLAR = ("takvim", *EK_SUTUNLAR)
SUTUN_ADLARI = ("tarih", "date")
EXCEL_UZANTILARI = (".xlsx", ".xlsm")
_FORMUL_BASLARI = ("=", "+", "-", "@", "\t", "\r", "\n",
                   "\uff1d", "\uff0b", "\uff0d", "\uff20")
_ANLAMLI = re.compile(r"[0-9A-Za-zÇĞİÖŞÜçğıöşüÂÎÛâîû]")

DURUM_ACIKLAMALARI = (
    ("kural", "Resmî takvim kuralı (Rumî 1840-1925)."),
    ("aritmetik", "Hicrî tablo takvimi; gerçek gün olasi_bas ile olasi_son arasında aranmalı."),
    ("model", "1840 öncesi Malî; bütün modeller aynı günü veriyor, ama belgeyle doğrulanmadı."),
    ("belirsiz", "Modeller farklı gün veriyor, yıl bazı modellerde yok, kaynaklar tartışmalı "
                 "ya da takvim varsayıldı; adaylar ve uyari okunmalı."),
    ("profil-disi", "Seçilen model bu tarihi tanımıyor, başka bir model ya da okuma tanıyor; "
                    "adaylar dolu."),
    ("cozulemedi", "Yapısal olarak geçerli, ama hiçbir model bir gün vermiyor ve kaynaklar "
                   "çelişiyor (Malî 1255)."),
    ("gecersiz", "Yapısal olarak olanaksız, takvimi tanınmayan ya da okunamayan girdi."),
)
_UYARI_NOTU = ("Sonuçlar hesaplama ya da modeldir; hiçbiri belgeyle doğrulanmış değildir "
               "(belgesel_dogrulama). 1677-1840 Malî kronolojisi tarihçi denetiminden "
               "geçmemiş bir modeldir. Hicrî tablo takvimi gözleme dayalı ay başlarından "
               "1-2 gün sapabilir.")


@dataclass(frozen=True)
class DosyaOzet:
    cevrilen: int    # durum: kural, aritmetik ya da model
    belirsiz: int    # durum: belirsiz, profil-disi ya da cozulemedi
    hatali: int      # durum: gecersiz ya da bozuk satır
    toplam: int
    sutun: str
    takvim: str
    reddedilen: int = 0
    takvimler: dict = field(default_factory=dict)   # otomatik: takvim -> satır sayısı
    cikti: str | None = None

    @property
    def temiz_mi(self) -> bool:
        return self.belirsiz == 0 and self.hatali == 0


@dataclass(frozen=True)
class TabloSonucu:
    baslik: list[str]
    satirlar: list[list[str]]
    ozet: DosyaOzet


def otomatik_sonuc(metin: str, profil=None) -> Sonuc:
    """Hücredeki tarihin takvimini ay adından çıkarıp çevirir.

    Takvim ``Sonuc.takvim`` alanındadır; tanınamazsa ``"bilinmiyor"`` ve durum
    ``gecersiz`` olur. Hücrede birden çok tarih varsa durum ``gecersiz`` olur.
    Hücredeki öteki anlamlı metin uyarı olarak yazılır ve sonuç ``belirsiz`` olur.
    """
    metin = (metin or "").strip()
    bulgular = bul.tarihleri_bul(metin, profil=profil)
    if len(bulgular) == 1 and bulgular[0].sonuc is not None:
        b = bulgular[0]
        s = b.sonuc
        kalan = (metin[:b.baslangic] + " " + metin[b.bitis:]).strip()
        if _ANLAMLI.search(kalan):
            uyari = (f"Hücredeki tarih dışı metin yok sayıldı: {kalan!r}; okuma belgeyle "
                     "denetlenmeli")
            durum = "belirsiz" if s.miladi is not None else s.durum
            s = _degistir(s, durum=durum, uyarilar=(uyari, *s.uyarilar))
        return _degistir(s, girdi=metin)
    if not metin:
        hata = "Boş hücre"
    elif bulgular:
        hata = (f"Hücrede {len(bulgular)} tarih ifadesi var; her hücrede bir tarih "
                "olmalı")
    else:
        hata = ("Takvim tanınamadı: ay adı (ör. Rebîülevvel, Şubat) ya da katalog "
                "kısaltması (ör. 29/Za/1306) yok ya da Jülyen ay adıyla yıl 1341'den büyük "
                "(Miladî sayılır). Takvimi açıkça verin (hicri, rumi, mali)")
    return Sonuc(takvim="bilinmiyor", yil=None, ay=None, gun=None, miladi=None,
                 durum="gecersiz", model="", tarih_turu="", kaynak="", hata=hata,
                 girdi=metin)


def _degistir(s: Sonuc, **alanlar) -> Sonuc:
    return dataclasses.replace(s, **alanlar)


def hucre_cevir(metin: str, takvim: str = "otomatik", profil=None) -> Sonuc:
    """Tek bir hücre metnini çevirir; ``takvim`` ``TAKVIMLER``'den biri."""
    if takvim not in TAKVIMLER:
        raise ValueError(f"takvim şunlardan biri olmalı: {', '.join(TAKVIMLER)}")
    if takvim == "otomatik":
        return otomatik_sonuc(metin, profil=profil)
    kw = {"profil": profil} if takvim == "mali" else {}
    return metinden_sonuc((metin or "").strip(), takvim, **kw)


def _ayristirilabilir(metin: str) -> bool:
    return otomatik_sonuc(metin).durum != "gecersiz"


def sutun_sec(baslik: list[str], satirlar: list[list[str]], takvim: str = "otomatik") -> str:
    """Tarih sütununu adından, olmazsa içeriğinden seçer; seçemezse ``ValueError``."""
    adlar = [(a or "").strip().casefold() for a in baslik]
    for ad in SUTUN_ADLARI:
        if ad in adlar:
            return baslik[adlar.index(ad)]
    icerenler = [baslik[i] for i, a in enumerate(adlar) if any(s in a for s in SUTUN_ADLARI)]
    if len(icerenler) == 1:
        return icerenler[0]
    adaylar = range(len(baslik)) if not icerenler else \
        [i for i, a in enumerate(baslik) if a in icerenler]
    ornek = [s for s in satirlar if any((h or "").strip() for h in s)][:200]
    puanlar = []
    for i in adaylar:
        dolu = [s[i] for s in ornek if i < len(s) and (s[i] or "").strip()]
        if not dolu:
            continue
        if takvim == "otomatik":
            tutan = sum(_ayristirilabilir(h) for h in dolu)
        else:
            tutan = sum(hucre_cevir(h, takvim).durum != "gecersiz" for h in dolu)
        puanlar.append((tutan / len(ornek) if ornek else 0, i))
    puanlar.sort(reverse=True)
    if not puanlar or puanlar[0][0] < 0.5 or (len(puanlar) > 1 and puanlar[1][0] == puanlar[0][0]):
        raise ValueError(f"Tarih sütunu seçilemedi; sütun adını verin (--sutun). "
                         f"Sütunlar: {baslik}")
    return baslik[puanlar[0][1]]


def tablo_cevir(baslik: list[str], satirlar: list[list[str]], sutun: str | None = None,
                takvim: str = "otomatik", *, profil=None, onek: str = "",
                tum_sutunlar: bool = False, kati_satir: bool = True) -> TabloSonucu:
    """Bellekteki bir tabloyu çevirir; dosya okumaz ya da yazmaz.

    ``kati_satir=True`` (CSV) başlıktan farklı sayıda alanı olan satırı bozuk
    sayar; ``False`` (Excel) kısa satırları boş hücreyle tamamlar, yalnız
    başlığın dışında dolu hücre varsa satırı bozuk sayar.
    """
    if takvim not in TAKVIMLER:
        raise ValueError(f"takvim şunlardan biri olmalı: {', '.join(TAKVIMLER)}")
    baslik = ["" if a is None else str(a) for a in baslik]
    if not baslik or not any(a.strip() for a in baslik):
        raise ValueError("Dosyanın ilk satırında sütun adları yok")
    yinelenen = sorted({a for a in baslik if baslik.count(a) > 1})
    if yinelenen:
        raise ValueError(f"Girdide yinelenen sütun adı var, veri kaybolabilir: {yinelenen}")
    if sutun is None:
        sutun = sutun_sec(baslik, satirlar, takvim)
    elif sutun not in baslik:
        raise ValueError(f"'{sutun}' sütunu bulunamadı: {baslik}")
    ekler_ham = TUM_SUTUNLAR if tum_sutunlar else SADE_SUTUNLAR
    ekler = [onek + a for a in ekler_ham]
    cakisan = [a for a in ekler if a in baslik]
    if cakisan:
        raise ValueError(f"Eklenecek sütun adları girdide zaten var: {cakisan}; "
                         "ön ek verin (ör. --onek ot_)")
    sira = baslik.index(sutun)
    cevrilen = belirsiz = hatali = toplam = red = 0
    takvimler: dict[str, int] = {}
    cikti = []
    for alanlar in satirlar:
        alanlar = ["" if h is None else str(h) for h in alanlar]
        if not any(h.strip() for h in alanlar):
            continue   # boş satır veri taşımaz
        toplam += 1
        fazla = alanlar[len(baslik):]
        bozuk = (len(alanlar) != len(baslik)) if kati_satir else any(h.strip() for h in fazla)
        if bozuk:
            red += 1
            hatali += 1
            fark = len(alanlar) - len(baslik)
            ek = dict.fromkeys(ekler_ham, "")
            ek.update(durum="gecersiz", paket_surumu=SURUM,
                      hata=(f"Satırda {len(baslik)} alan beklenirken {len(alanlar)} alan var "
                            f"({'fazla' if fark > 0 else 'eksik'}: {abs(fark)}); çevrilmedi; "
                            "ham alanlar 'ham_alanlar' sütununda" if tum_sutunlar else
                            f"Satırda {len(baslik)} alan beklenirken {len(alanlar)} alan var; "
                            f"çevrilmedi. Ham alanlar: {json.dumps(alanlar, ensure_ascii=False)}"))
            if tum_sutunlar:
                ek["ham_alanlar"] = json.dumps(alanlar, ensure_ascii=False)
            temel = (alanlar + [""] * len(baslik))[:len(baslik)]
        else:
            temel = (alanlar + [""] * len(baslik))[:len(baslik)]
            s = hucre_cevir(temel[sira], takvim, profil)
            ek = s.sozluk()
            ek["takvim"] = s.takvim
            ek["ham_alanlar"] = ""
            takvimler[s.takvim] = takvimler.get(s.takvim, 0) + 1
            if s.durum == "gecersiz":
                hatali += 1
            elif s.durum in ("belirsiz", "profil-disi", "cozulemedi"):
                belirsiz += 1
            else:
                cevrilen += 1
        cikti.append(temel + [ek.get(k, "") for k in ekler_ham])
    ozet = DosyaOzet(cevrilen, belirsiz, hatali, toplam, sutun, takvim, red, takvimler)
    return TabloSonucu(baslik + ekler, cikti, ozet)


# --- Okuma ve yazma -----------------------------------------------------------

def _openpyxl():
    try:
        import openpyxl
    except ImportError:
        raise ValueError("Excel dosyaları için openpyxl gerekir: "
                         'pip install "osmanli-tarih[excel]" (ya da dosyayı CSV olarak kaydedin)'
                         ) from None
    return openpyxl


def _hucre_metni(deger) -> str:
    if deger is None:
        return ""
    if isinstance(deger, bool):
        return str(deger)
    if isinstance(deger, float) and deger.is_integer():
        return str(int(deger))
    if isinstance(deger, datetime):
        return deger.date().isoformat() if deger.time() == datetime.min.time() \
            else deger.isoformat(sep=" ")
    if isinstance(deger, date):
        return deger.isoformat()
    return str(deger)


def excel_oku(yol, sayfa: str | None = None) -> tuple[list[str], list[list[str]]]:
    """Excel dosyasının bir sayfasını (varsayılan ilk sayfa) metin satırlarına çevirir."""
    openpyxl = _openpyxl()
    kitap = openpyxl.load_workbook(yol, read_only=True, data_only=True)
    try:
        if sayfa is None:
            ws = kitap.worksheets[0]
        elif sayfa in kitap.sheetnames:
            ws = kitap[sayfa]
        else:
            raise ValueError(f"'{sayfa}' sayfası yok; sayfalar: {kitap.sheetnames}")
        satirlar = [[_hucre_metni(h) for h in satir] for satir in ws.iter_rows(values_only=True)]
    finally:
        kitap.close()
    while satirlar and not any(h.strip() for h in satirlar[0]):
        satirlar.pop(0)
    if not satirlar:
        raise ValueError("Sayfa boş")
    baslik = satirlar[0]
    while baslik and not baslik[-1].strip():
        baslik = baslik[:-1]
    return baslik, satirlar[1:]


def csv_oku(metin: str) -> tuple[list[str], list[list[str]], str]:
    """CSV metnini okur; ayırıcıyı (virgül, noktalı virgül, sekme) kendisi bulur."""
    ornek = metin[:4096]
    try:
        ayirici = csv.Sniffer().sniff(ornek, delimiters=",;\t").delimiter
    except csv.Error:
        ayirici = ","
    satirlar = list(csv.reader(io.StringIO(metin, newline=""), delimiter=ayirici))
    if not satirlar:
        raise ValueError("Dosya boş")
    return satirlar[0], satirlar[1:], ayirici


def _guvenli(deger: str) -> str:
    return "'" + deger if deger.startswith(_FORMUL_BASLARI) else deger


def csv_yaz(f, baslik, satirlar, ayirici=",", tablo_guvenli=True) -> None:
    g = _guvenli if tablo_guvenli else (lambda x: x)
    yazici = csv.writer(f, delimiter=ayirici, lineterminator="\n")
    yazici.writerow([g(a) for a in baslik])
    for s in satirlar:
        yazici.writerow([g(h) for h in s])


def excel_yaz(yol, baslik, satirlar, ozet: DosyaOzet | None = None) -> None:
    """Sonucu .xlsx olarak yazar. Bütün hücreler metindir: formül olarak yorumlanmaz."""
    openpyxl = _openpyxl()
    from openpyxl.styles import Font
    kitap = openpyxl.Workbook()
    ws = kitap.active
    ws.title = "sonuc"
    for i, satir in enumerate([baslik, *satirlar], start=1):
        for j, deger in enumerate(satir, start=1):
            h = ws.cell(row=i, column=j)
            h.value = deger
            h.data_type = "s"   # "=..." ile başlayan metin formül olmasın
    for h in ws[1]:
        h.font = Font(bold=True)
    ws.freeze_panes = "A2"
    if satirlar:
        ws.auto_filter.ref = ws.dimensions
    ac = kitap.create_sheet("aciklama")
    satirlar_ac = [("osmanli-tarih", SURUM), ("Not", _UYARI_NOTU)]
    if ozet is not None:
        satirlar_ac += [("Tarih sütunu", ozet.sutun), ("Takvim", ozet.takvim),
                        ("Satır", str(ozet.toplam)), ("Çevrilen", str(ozet.cevrilen)),
                        ("Belirsiz, profil dışı ya da çözülemedi", str(ozet.belirsiz)),
                        ("Geçersiz ya da bozuk", str(ozet.hatali))]
    satirlar_ac += [("", ""), ("durum", "Anlamı"), *DURUM_ACIKLAMALARI]
    for i, (a, b) in enumerate(satirlar_ac, start=1):
        for j, deger in enumerate((a, b), start=1):
            h = ac.cell(row=i, column=j)
            h.value = deger
            h.data_type = "s"
    ac.column_dimensions["A"].width = 38
    ac.column_dimensions["B"].width = 100
    kitap.save(yol)


def varsayilan_cikti(girdi) -> Path:
    p = Path(girdi)
    return p.with_name(f"{p.stem}-cevrilmis{p.suffix}")


def _ayni_dosya(a, b) -> bool:
    try:
        return os.path.samefile(a, b)
    except OSError:
        return Path(a).resolve() == Path(b).resolve()


@contextlib.contextmanager
def _gecici_yol(hedef: Path):
    hedef = hedef.resolve()
    fd, gecici = tempfile.mkstemp(prefix=f".{hedef.name}.", suffix=".tmp", dir=hedef.parent)
    os.close(fd)
    try:
        yield gecici
        if hedef.exists():
            with contextlib.suppress(OSError):
                os.chmod(gecici, hedef.stat().st_mode & 0o7777)
        os.replace(gecici, hedef)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(gecici)
        raise


def dosya_cevir(girdi, cikti=None, sutun: str | None = None, takvim: str = "otomatik", *,
                profil=None, sayfa: str | None = None, onek: str = "",
                tum_sutunlar: bool = False, tablo_guvenli: bool = True) -> DosyaOzet:
    """CSV ya da Excel dosyasındaki tarih sütununu çevirip yeni bir dosyaya yazar.

    ``cikti`` verilmezse girdinin yanına ``<ad>-cevrilmis.<uzantı>`` yazılır;
    uzantı çıktının biçimini belirler (``.xlsx`` ya da CSV). Girdi dosyasına
    dokunulmaz; çıktı önce geçici dosyaya yazılır. CSV çıktısı Excel'in Türkçe
    harfleri doğru açması için UTF-8 BOM ile yazılır; ``tablo_guvenli`` formül
    gibi başlayan hücrelerin başına ``'`` koyar.
    """
    girdi = Path(girdi)
    hedef = Path(cikti) if cikti else varsayilan_cikti(girdi)
    if girdi.exists() and hedef.exists() and _ayni_dosya(girdi, hedef):
        raise ValueError(f"Çıktı dosyası girdiyle aynı dosya: {hedef}; başka bir yol verin")
    excel_girdi = girdi.suffix.lower() in EXCEL_UZANTILARI
    ayirici = ","
    if excel_girdi:
        baslik, satirlar = excel_oku(girdi, sayfa)
    else:
        if sayfa is not None:
            raise ValueError("--sayfa yalnız Excel dosyalarında kullanılır")
        baslik, satirlar, ayirici = csv_oku(girdi.read_text(encoding="utf-8-sig"))
    sonuc = tablo_cevir(baslik, satirlar, sutun, takvim, profil=profil, onek=onek,
                        tum_sutunlar=tum_sutunlar, kati_satir=not excel_girdi)
    with _gecici_yol(hedef) as gecici:
        if hedef.suffix.lower() in EXCEL_UZANTILARI:
            excel_yaz(gecici, sonuc.baslik, sonuc.satirlar, sonuc.ozet)
        else:
            with open(gecici, "w", encoding="utf-8-sig", newline="") as f:
                csv_yaz(f, sonuc.baslik, sonuc.satirlar,
                        "\t" if hedef.suffix.lower() == ".tsv" else ayirici, tablo_guvenli)
    o = sonuc.ozet
    return DosyaOzet(o.cevrilen, o.belirsiz, o.hatali, o.toplam, o.sutun, o.takvim,
                     o.reddedilen, o.takvimler, str(hedef))


def csv_metni_cevir(metin: str, sutun: str | None = None, takvim: str = "otomatik", *,
                    profil=None, tum_sutunlar: bool = False,
                    tablo_guvenli: bool = True) -> tuple[str, DosyaOzet]:
    """CSV metnini çevirip CSV metni döndürür (tarayıcıdaki deneme sayfası için)."""
    baslik, satirlar, ayirici = csv_oku(metin.lstrip("\ufeff"))
    sonuc = tablo_cevir(baslik, satirlar, sutun, takvim, profil=profil,
                        tum_sutunlar=tum_sutunlar)
    f = io.StringIO()
    csv_yaz(f, sonuc.baslik, sonuc.satirlar, ayirici, tablo_guvenli)
    return f.getvalue(), sonuc.ozet


__all__ = ["DURUM_ACIKLAMALARI", "DosyaOzet", "SADE_SUTUNLAR", "TAKVIMLER", "TUM_SUTUNLAR",
           "TabloSonucu", "csv_metni_cevir", "dosya_cevir", "excel_oku", "excel_yaz",
           "hucre_cevir", "otomatik_sonuc", "sutun_sec", "tablo_cevir", "varsayilan_cikti"]
