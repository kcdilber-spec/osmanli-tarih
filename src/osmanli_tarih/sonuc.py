"""Yapılandırılmış çeviri sonucu: tek tip şema.

``cevir_sonuc``, ``metinden_sonuc`` ve ``miladi_sonuc`` tarih hatalarında
istisna fırlatmaz; sorunu ``durum`` ve ``hata`` alanlarında döndürür. Aynı şema
``tarihleri_bul`` bulgularında, CSV çıktısında ve komut satırının ``--json``
çıktısında kullanılır. Tek model işlevleri (``hicri_to_miladi`` vb.) bu
bilgileri taşımaz.

``durum`` değerleri:

- ``kural``: resmî takvimin belgelenmiş kuralı (Rumî 1840-1925).
- ``aritmetik``: tablo Hicrî takvimi; gerçek tarih ``aralik`` içinde aranmalı.
- ``model``: 1840 öncesi Malî tarih; bütün modeller aynı günü veriyor, ama
  sonuç yine de belgeyle doğrulanmış değildir.
- ``belirsiz``: modeller farklı gün veriyor, bazı modellerde yıl numarası yok
  ya da kaynaklar tartışmalı; ``adaylar`` ve ``uyarilar`` okunmalı.
- ``profil-disi``: seçilen model bu tarihi tanımıyor, başka bir okuma tanıyor
  (ör. tablo takviminde 29 çeken ayın 30. günü); ``miladi`` boş, ``adaylar`` dolu.
- ``cozulemedi``: tarih yapısal olarak geçerli, ama hiçbir model bir gün
  vermiyor ve kaynaklar çelişiyor (Malî 1255); ``adaylar`` boş.
- ``gecersiz``: yapısal olarak olanaksız ya da çözümlenemeyen girdi.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date

from . import adlar, hicri, mali, rumi
from ._jdn import gregorian_to_jdn, jdn_to_gregorian, jdn_to_julian, julian_to_jdn
from ._surum import SURUM
from .hatalar import GecersizTarih

GREGORYEN_BASLANGIC_JDN = 2299161   # 15 Ekim 1582
EN_KUCUK_JDN = gregorian_to_jdn(1, 1, 1)
EN_BUYUK_JDN = gregorian_to_jdn(9999, 12, 31)
SAPMA_UST_SINIRI = 30

HICRI_KAYNAK = ("R. H. van Gent, \"Variants of the tabular Islamic calendar\" (Tip II, "
                "sivil başlangıç); F. R. Unat, Hicrî Tarihleri Milâdî Tarihe Çevirme "
                "Kılavuzu ile karşılaştırma bekliyor")
RUMI_KAYNAK = ("1917 tarih düzenlemesi; 1918 yılbaşı tamimi; 698 sayılı Kanun (Resmî Ceride "
               "260, 2.1.1926); Özsaray (2019); Temelkuran (1971)")

DURUMLAR = ("kural", "aritmetik", "model", "belirsiz", "profil-disi", "cozulemedi", "gecersiz")


@dataclass(frozen=True)
class Aday:
    miladi: date
    model: str                       # virgülle ayrılmış model kimlikleri
    aciklama: str = ""
    modeller: tuple[dict, ...] = ()  # her model: kimlik, tür, sıvış özeti

    def sozluk(self) -> dict:
        return {"miladi": self.miladi.isoformat(), "model": self.model,
                "aciklama": self.aciklama, "modeller": [dict(m) for m in self.modeller]}


@dataclass(frozen=True)
class Sonuc:
    takvim: str
    yil: int | None
    ay: int | None
    gun: int | None
    miladi: date | None
    durum: str
    model: str
    tarih_turu: str
    kaynak: str
    belgesel_dogrulama: str = "dogrulanmadi"
    adaylar: tuple[Aday, ...] = ()
    aralik: tuple[date, date] | None = None
    uyarilar: tuple[str, ...] = ()
    hata: str | None = None
    girdi: str = ""
    jdn: int | None = field(default=None, repr=False)
    model_turu: str = ""
    model_parametreleri: dict = field(default_factory=dict, compare=False)

    @property
    def julyen(self) -> tuple[int, int, int] | None:
        return jdn_to_julian(self.jdn) if self.jdn is not None else None

    @property
    def rejim(self) -> str | None:
        """``miladi`` alanının takvim rejimi."""
        if self.jdn is None:
            return None
        return "Gregoryen" if self.jdn >= GREGORYEN_BASLANGIC_JDN else "öncül Gregoryen"

    @property
    def gosterim(self) -> str:
        """Gregoryen ve Jülyen karşılığı açık etiketle: "1580-02-01 (öncül Gregoryen) = Jülyen ..."."""
        if self.miladi is None:
            return "-"
        jy, jm, jd = self.julyen
        return f"{self.miladi.isoformat()} ({self.rejim}) = Jülyen {jy:04d}-{jm:02d}-{jd:02d}"

    @property
    def kesin_mi(self) -> bool:
        """Sonuç bir resmî takvim kuralına mı dayanıyor (yalnız ``kural``)."""
        return self.durum == "kural"

    @property
    def aday_durumu(self) -> str:
        """Aday listesinin boş ya da dolu olmasının nedeni."""
        if self.durum == "gecersiz":
            return "yok-gecersiz"
        if self.durum == "cozulemedi":
            return "yok-hicbir-model"
        if self.adaylar:
            return "var"
        if self.durum == "model":
            return "tek-sonuc"
        return "uygulanmaz"

    def json_sozluk(self) -> dict:
        """İç içe, makine okunur sözlük (JSON'a doğrudan yazılabilir)."""
        jul = self.julyen
        return {
            "girdi": self.girdi, "takvim": self.takvim,
            "yil": self.yil, "ay": self.ay, "gun": self.gun,
            "miladi": self.miladi.isoformat() if self.miladi else None,
            "rejim": self.rejim,
            "julyen": f"{jul[0]:04d}-{jul[1]:02d}-{jul[2]:02d}" if jul else None,
            "gun_adi": _gun_adi(self.miladi) if self.miladi else None,
            "durum": self.durum, "model": self.model, "model_turu": self.model_turu,
            "model_parametreleri": self.model_parametreleri,
            "aralik": [self.aralik[0].isoformat(), self.aralik[1].isoformat()]
            if self.aralik else None,
            "aday_durumu": self.aday_durumu,
            "adaylar": [a.sozluk() for a in self.adaylar],
            "uyarilar": list(self.uyarilar), "hata": self.hata,
            "kaynak": self.kaynak, "tarih_turu": self.tarih_turu,
            "belgesel_dogrulama": self.belgesel_dogrulama, "paket_surumu": SURUM,
        }

    def sozluk(self) -> dict[str, str]:
        """CSV için düz sözlük; iç içe alanlar JSON metni olarak."""
        j = self.json_sozluk()
        return {
            "miladi": j["miladi"] or "",
            "julyen": j["julyen"] or "",
            "gun_adi": j["gun_adi"] or "",
            "olasi_bas": j["aralik"][0] if j["aralik"] else "",
            "olasi_son": j["aralik"][1] if j["aralik"] else "",
            "durum": self.durum,
            "model": self.model,
            "adaylar": "; ".join(f"{a.miladi.isoformat()} ({a.model})" for a in self.adaylar),
            "uyari": " | ".join(self.uyarilar),
            "hata": self.hata or "",
            "rejim": j["rejim"] or "",
            "model_turu": self.model_turu,
            "model_parametreleri": json.dumps(self.model_parametreleri, ensure_ascii=False),
            "aday_durumu": self.aday_durumu,
            "adaylar_json": json.dumps(j["adaylar"], ensure_ascii=False),
            "kaynak": self.kaynak,
            "tarih_turu": self.tarih_turu,
            "belgesel_dogrulama": self.belgesel_dogrulama,
            "paket_surumu": SURUM,
        }


_GUN = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")


def _gun_adi(t: date) -> str:
    return _GUN[t.weekday()]


def jdn_to_date(jdn: int) -> date:
    try:
        return date(*jdn_to_gregorian(jdn))
    except (ValueError, OverflowError):
        raise GecersizTarih("Tarih Python'un desteklediği 1-9999 yılları dışında") from None


def sapma_dogrula(sapma) -> int:
    if isinstance(sapma, bool) or not isinstance(sapma, int) \
            or not 0 <= sapma <= SAPMA_UST_SINIRI:
        raise ValueError(f"sapma 0-{SAPMA_UST_SINIRI} arasında bir tamsayı olmalı: {sapma!r}")
    return sapma


def aralik_hesapla(jdn: int, sapma: int) -> tuple[tuple[date, date], str | None]:
    """±sapma gün; Python tarih sınırında kırpılır ve not döner."""
    bas, son = max(jdn - sapma, EN_KUCUK_JDN), min(jdn + sapma, EN_BUYUK_JDN)
    notu = None
    if (bas, son) != (jdn - sapma, jdn + sapma):
        notu = "Olası aralık Python'un tarih sınırında (1-9999) kırpıldı"
    return (jdn_to_date(bas), jdn_to_date(son)), notu


def _int_ya_da_none(x):
    return x if isinstance(x, int) and not isinstance(x, bool) else None


def _temel(takvim: str, profil=None, sapma: int = 2) -> dict:
    if takvim == "hicri":
        return dict(model=hicri.MODEL, tarih_turu="aritmetik-model", kaynak=HICRI_KAYNAK,
                    model_turu="aritmetik",
                    model_parametreleri={"artik_yillar_30": [2, 5, 7, 10, 13, 16, 18, 21, 24,
                                                             26, 29],
                                         "baslangic_jdn": hicri.HICRI_EPOCH_JDN,
                                         "sapma_gun": sapma})
    if takvim == "rumi":
        return dict(model=rumi.MODEL, tarih_turu="resmi-takvim-kurali", kaynak=RUMI_KAYNAK,
                    belgesel_dogrulama="kural-kaynakli", model_turu="resmi-kural",
                    model_parametreleri={"baslangic": "1840-03-13", "son": "1925-12-31",
                                         "duzeltme_1917": "16-28 Şubat 1332 atlandı",
                                         "yilbasi_1918": "1 Kânûn-ı Sânî 1334"})
    p = mali.profil_coz(profil)
    return dict(model=p.kimlik, tarih_turu="kuramsal-model", kaynak=p.kaynak,
                model_turu=p.tur, model_parametreleri=p.parametreler())


def _gecersiz(takvim, yil, ay, gun, hata, girdi, **temel) -> Sonuc:
    return Sonuc(takvim, _int_ya_da_none(yil), _int_ya_da_none(ay), _int_ya_da_none(gun),
                 None, "gecersiz", hata=str(hata), girdi=girdi, **temel)


def hicri_sonuc(yil, ay, gun, girdi: str = "", sapma: int = 2) -> Sonuc:
    sapma = sapma_dogrula(sapma)
    temel = _temel("hicri", sapma=sapma)
    try:
        ay_no = adlar.hicri_ay(ay)
        yil, ay_no, gun = (hicri.tamsayi(yil, "Yıl"), hicri.tamsayi(ay_no, "Ay"),
                           hicri.tamsayi(gun, "Gün"))
        if gun == 30 and 1 <= ay_no <= 12 and 1 <= yil <= hicri.SON_YIL \
                and hicri.ay_uzunlugu(yil, ay_no) == 29:
            jdn = hicri.hicri_to_jdn(yil, ay_no, 29) + 1
            ad = hicri.AY_ADLARI[ay_no - 1]
            uyarilar = [f"{ad} {yil} tablo profilinde 29 gün çeker; ay gözleme göre 30 "
                        f"çektiyse 30 {ad}, 29 {ad}'ın ertesi günüdür. Aday bu varsayımla "
                        "verildi."]
            aday_tarihi = jdn_to_date(jdn)
            aralik, notu = aralik_hesapla(jdn, sapma)
            uyarilar += [notu] if notu else []
            return Sonuc("hicri", yil, ay_no, gun, None, "profil-disi",
                         adaylar=(Aday(aday_tarihi, "hicri-gozlem-30-gun", "29. günün ertesi",
                                       ({"kimlik": "hicri-gozlem-30-gun", "tur": "model"},)),),
                         aralik=aralik, uyarilar=tuple(uyarilar), girdi=girdi, **temel)
        if not 1 <= gun <= 30:
            raise GecersizTarih(f"Hicrî bir ay 29 ya da 30 gün çeker: {gun}")
        jdn = hicri.hicri_to_jdn(yil, ay_no, gun)
        miladi = jdn_to_date(jdn)
        aralik, notu = aralik_hesapla(jdn, sapma)
    except GecersizTarih as h:
        return _gecersiz("hicri", yil, ay, gun, h, girdi, **temel)
    return Sonuc("hicri", yil, ay_no, gun, miladi, "aritmetik", aralik=aralik,
                 uyarilar=(notu,) if notu else (), girdi=girdi, jdn=jdn, **temel)


def rumi_sonuc(yil, ay, gun, girdi: str = "", takvim: str = "rumi") -> Sonuc:
    temel = _temel("rumi")
    try:
        ay_no = adlar.rumi_ay(ay)
        jdn = rumi.rumi_to_jdn(yil, ay_no, gun)
    except GecersizTarih as h:
        return _gecersiz(takvim, yil, ay, gun, h, girdi, **temel)
    return Sonuc(takvim, yil, ay_no, gun, jdn_to_date(jdn), "kural", girdi=girdi, jdn=jdn,
                 **temel)


def _model_bilgisi(p: mali.MaliProfil) -> dict:
    return {"kimlik": p.kimlik, "tur": p.tur, "sivis_ozeti": p.ozet}


def mali_sonuc(yil, ay, gun, girdi: str = "", profil=None, sivis=None) -> Sonuc:
    p = mali.profil_coz(profil, sivis)   # bilinmeyen ya da çakışan profil: ValueError
    if isinstance(yil, int) and not isinstance(yil, bool) and yil >= mali.RUMI_BASLANGIC:
        return rumi_sonuc(yil, ay, gun, girdi, takvim="mali")
    temel = dict(model=p.kimlik, tarih_turu="kuramsal-model", kaynak=p.kaynak,
                 model_turu=p.tur, model_parametreleri=p.parametreler())
    try:
        ay_no = adlar.rumi_ay(ay)
        yil, ay_no, gun = (hicri.tamsayi(yil, "Yıl"), hicri.tamsayi(ay_no, "Ay"),
                           hicri.tamsayi(gun, "Gün"))
        if yil < mali.ILK_YIL:
            raise GecersizTarih(f"Malî takvim {mali.ILK_YIL} (1677) yılında başlar: {yil}")
        mali.yapisal_dogrula(ay_no, gun)   # model kapsamından önce
    except GecersizTarih as h:
        return _gecersiz("mali", yil, ay, gun, h, girdi, **temel)

    try:
        secili, secili_hata = mali.mali_to_jdn(yil, ay_no, gun, profil=p), None
    except GecersizTarih as h:
        secili, secili_hata = None, str(h)
    sonuclar = mali.adaylar(yil, ay_no, gun)
    if p.kimlik not in {q.kimlik for q, _, _ in sonuclar}:
        sonuclar.insert(0, (p, secili, secili_hata))

    gunler: dict[int, list[mali.MaliProfil]] = {}
    for q, jdn, _ in sonuclar:
        if jdn is not None:
            gunler.setdefault(jdn, []).append(q)
    adaylar = tuple(
        Aday(jdn_to_date(j), ", ".join(q.kimlik for q in qs), "",
             tuple(_model_bilgisi(q) for q in qs))
        for j, qs in sorted(gunler.items()))

    if not gunler:
        if all(yil in q.sivis for q, _, _ in sonuclar):
            return Sonuc("mali", yil, ay_no, gun, None, "cozulemedi",
                         uyarilar=(f"{yil} yıl numarası hiçbir modelde kullanılmıyor",
                                   *mali.uyarilar(yil, profil=p)),
                         girdi=girdi, **temel)
        ilk_hata = next((h for q, _, h in sonuclar if yil not in q.sivis), secili_hata)
        return _gecersiz("mali", yil, ay_no, gun, ilk_hata, girdi, **temel)

    uyarilar = list(mali.uyarilar(yil, profil=p))
    if secili is None:
        uyarilar.insert(0, secili_hata)
        return Sonuc("mali", yil, ay_no, gun, None, "profil-disi", adaylar=adaylar,
                     uyarilar=tuple(uyarilar), girdi=girdi, **temel)
    reddeden = any(jdn is None for _, jdn, _ in sonuclar)
    belirsiz = len(gunler) > 1 or reddeden or yil in mali.GECIS_YILLARI
    return Sonuc("mali", yil, ay_no, gun, jdn_to_date(secili),
                 "belirsiz" if belirsiz else "model",
                 adaylar=adaylar if belirsiz else (), uyarilar=tuple(uyarilar),
                 girdi=girdi, jdn=secili, **temel)


def cevir_sonuc(takvim: str, yil, ay, gun, *, profil=None, sivis=None, sapma: int = 2,
                girdi: str = "") -> Sonuc:
    """Bir tarihi tek tip ``Sonuc`` olarak çevirir; tarih hatalarında istisna fırlatmaz."""
    if takvim == "hicri":
        return hicri_sonuc(yil, ay, gun, girdi, sapma)
    if takvim == "rumi":
        return rumi_sonuc(yil, ay, gun, girdi)
    if takvim == "mali":
        return mali_sonuc(yil, ay, gun, girdi, profil, sivis)
    raise ValueError("takvim 'hicri', 'rumi' ya da 'mali' olmalı")


def metinden_sonuc(metin: str, takvim: str, **kw) -> Sonuc:
    """"12 Rebîülevvel 1300" gibi metni çözümleyip ``cevir_sonuc`` sonucunu döndürür."""
    if takvim not in ("hicri", "rumi", "mali"):
        raise ValueError("takvim 'hicri', 'rumi' ya da 'mali' olmalı")
    try:
        gun, ay, yil = adlar.coz(metin)
    except GecersizTarih as h:
        return _gecersiz(takvim, None, None, None, h, metin,
                         **_temel(takvim, kw.get("profil"), kw.get("sapma", 2)))
    return cevir_sonuc(takvim, yil, ay, gun, girdi=metin, **kw)


def _tarih_metni(takvim: str, yil: int, ay: int, gun: int) -> str:
    adlar_ = hicri.AY_ADLARI if takvim == "hicri" else rumi.AY_ADLARI
    return f"{gun} {adlar_[ay - 1]} {yil}"


def miladi_sonuc(tarih: date, profil=None) -> dict:
    """Ters yön: bir Miladî günün Hicrî, Rumî ve Malî karşılıkları (JSON'a uygun).

    Malî tarafta seçili modelin etiketi, bütün aday modellerin etiketleri,
    durum ve uyarılar birlikte döner; 1839-1840 gibi kaynakların tartıştığı
    yıllarda etiketler aynı olsa da uyarı verilir.
    """
    p = mali.profil_coz(profil)
    jdn = gregorian_to_jdn(tarih.year, tarih.month, tarih.day)
    jy, jm, jd = jdn_to_julian(jdn)
    sonuc = {
        "miladi": tarih.isoformat(),
        "rejim": "Gregoryen" if jdn >= GREGORYEN_BASLANGIC_JDN else "öncül Gregoryen",
        "julyen": f"{jy:04d}-{jm:02d}-{jd:02d}", "gun_adi": _gun_adi(tarih),
        "paket_surumu": SURUM,
    }
    try:
        y, a, g = hicri.jdn_to_hicri(jdn)
        sonuc["hicri"] = {"tarih": _tarih_metni("hicri", y, a, g), "yil": y, "ay": a, "gun": g,
                          "durum": "aritmetik", **_temel("hicri"),
                          "uyarilar": ["Tablo takvimi; belgedeki tarih 1-2 gün farklı olabilir"]}
    except GecersizTarih as h:
        sonuc["hicri"] = {"durum": "kapsam-disi", "hata": str(h)}
    try:
        y, a, g = rumi.jdn_to_rumi(jdn)
        sonuc["rumi"] = {"tarih": _tarih_metni("rumi", y, a, g), "yil": y, "ay": a, "gun": g,
                         "durum": "kural", **_temel("rumi")}
    except GecersizTarih:
        sonuc["rumi"] = {"durum": "kapsam-disi",
                         "hata": "Rumî takvim yalnız 13 Mart 1840 - 31 Aralık 1925 arasında "
                                 "kullanıldı"}
    sonuc["mali"] = _mali_ters(jdn, p)
    return sonuc


def _mali_ters(jdn: int, p: mali.MaliProfil) -> dict:
    if jdn > EN_SON_MALI_JDN:
        return {"durum": "kapsam-disi",
                "hata": "Malî (Rumî) takvim resmî kullanımda 31 Aralık 1925'te sona erdi "
                        "(698 sayılı Kanun); sonrası Miladî takvimdir"}
    if jdn < julian_to_jdn(mali.ILK_JULYEN_YIL, 3, 1):
        return {"durum": "kapsam-disi",
                "hata": "Malî takvim paketin varsayımıyla Jülyen 1 Mart 1677'de (Miladî "
                        "11 Mart 1677) başlar"}
    if jdn >= julian_to_jdn(1840, 3, 1):
        y, a, g = rumi.jdn_to_rumi(jdn)
        return {"secili": {"model": rumi.MODEL, "tarih": _tarih_metni("mali", y, a, g),
                           "yil": y, "ay": a, "gun": g},
                "adaylar": [], "durum": "kural", "uyarilar": [], **_temel("rumi")}
    y, a, g = mali.jdn_to_mali(jdn, profil=p)
    adaylar = []
    for q, (qy, qa, qg) in mali.ters_adaylar(jdn):
        adaylar.append({"model": q.kimlik, "tur": q.tur, "sivis_ozeti": q.ozet,
                        "tarih": _tarih_metni("mali", qy, qa, qg), "yil": qy,
                        "ayni_mi": (qy, qa, qg) == (y, a, g)})
    farkli = any(not x["ayni_mi"] for x in adaylar)
    uyarilar = list(mali.uyarilar(y, profil=p))
    if farkli:
        uyarilar.insert(0, "Bu gün modellere göre farklı Malî yıl numarasıyla etiketleniyor")
    durum = "belirsiz" if farkli or y in mali.GECIS_YILLARI else "model"
    return {"secili": {"model": p.kimlik, "tarih": _tarih_metni("mali", y, a, g),
                       "yil": y, "ay": a, "gun": g},
            "adaylar": adaylar, "durum": durum, "uyarilar": uyarilar,
            "model": p.kimlik, "model_turu": p.tur, "model_parametreleri": p.parametreler(),
            "kaynak": p.kaynak, "tarih_turu": "kuramsal-model",
            "belgesel_dogrulama": "dogrulanmadi"}


EN_SON_MALI_JDN = gregorian_to_jdn(1925, 12, 31)

__all__ = ["Aday", "DURUMLAR", "Sonuc", "cevir_sonuc", "metinden_sonuc", "miladi_sonuc"]
