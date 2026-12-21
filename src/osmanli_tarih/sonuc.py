"""Bütün çeviri yolları için tek tip sonuç şeması.

``cevir_sonuc`` ve ``metinden_sonuc`` tarih hatalarında istisna fırlatmaz;
sorunu ``durum`` ve ``hata`` alanlarında döndürür. Aynı şema API'de,
``tarihleri_bul`` bulgularında, CSV çıktısında ve komut satırında kullanılır.

``durum`` değerleri:

- ``kural``: resmî takvimin belgelenmiş kuralı (Rumî 1840-1925).
- ``aritmetik``: tablo Hicrî takvimi; gerçek tarih ``aralik`` içinde aranmalı.
- ``model``: 1840 öncesi Malî tarih; bütün modeller aynı günü veriyor, ama
  sonuç yine de belgeyle doğrulanmış değildir.
- ``belirsiz``: modeller farklı gün veriyor ya da kaynaklar tartışmalı;
  ``adaylar`` ve ``uyarilar`` okunmalı.
- ``profil-disi``: seçilen model bu tarihi tanımıyor, başka bir okuma
  tanıyor (ör. tablo takviminde 29 çeken ayın 30. günü); ``miladi`` boştur,
  ``adaylar`` doludur.
- ``gecersiz``: hiçbir modelde olanaksız ya da çözümlenemeyen girdi.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from . import adlar, hicri, mali, rumi
from ._jdn import jdn_to_gregorian, jdn_to_julian
from .hatalar import GecersizTarih

GREGORYEN_BASLANGIC_JDN = 2299161   # 15 Ekim 1582

HICRI_KAYNAK = ("R. H. van Gent, \"Variants of the tabular Islamic calendar\" (Tip II, "
                "sivil başlangıç); F. R. Unat, Hicrî Tarihleri Milâdî Tarihe Çevirme "
                "Kılavuzu ile karşılaştırma bekliyor")
RUMI_KAYNAK = ("1917 tarih düzenlemesi; 1918 yılbaşı tamimi; 698 sayılı Kanun (Resmî Ceride "
               "260, 2.1.1926); Özsaray (2019); Temelkuran (1971)")

DURUMLAR = ("kural", "aritmetik", "model", "belirsiz", "profil-disi", "gecersiz")


@dataclass(frozen=True)
class Aday:
    miladi: date
    model: str
    aciklama: str = ""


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

    def sozluk(self) -> dict[str, str]:
        """CSV ve JSON için düz sözlük."""
        jul = self.julyen
        return {
            "miladi": self.miladi.isoformat() if self.miladi else "",
            "julyen": f"{jul[0]:04d}-{jul[1]:02d}-{jul[2]:02d}" if jul else "",
            "gun_adi": _gun_adi(self.miladi) if self.miladi else "",
            "olasi_bas": self.aralik[0].isoformat() if self.aralik else "",
            "olasi_son": self.aralik[1].isoformat() if self.aralik else "",
            "durum": self.durum,
            "model": self.model,
            "adaylar": "; ".join(f"{a.miladi.isoformat()} ({a.model})" for a in self.adaylar),
            "uyari": " | ".join(self.uyarilar),
            "hata": self.hata or "",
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
    if isinstance(sapma, bool) or not isinstance(sapma, int) or sapma < 0:
        raise ValueError(f"sapma 0 ya da pozitif bir tamsayı olmalı: {sapma!r}")
    return sapma


def _aralik(jdn: int, sapma: int) -> tuple[date, date]:
    return jdn_to_date(jdn - sapma), jdn_to_date(jdn + sapma)


def _gecersiz(takvim, yil, ay, gun, hata, girdi, **temel) -> Sonuc:
    return Sonuc(takvim, _int_ya_da_none(yil), _int_ya_da_none(ay), _int_ya_da_none(gun),
                 None, "gecersiz", hata=str(hata), girdi=girdi, **temel)


def _int_ya_da_none(x):
    return x if isinstance(x, int) and not isinstance(x, bool) else None


def hicri_sonuc(yil, ay, gun, girdi: str = "", sapma: int = 2) -> Sonuc:
    sapma = sapma_dogrula(sapma)
    temel = _temel("hicri")
    try:
        ay_no = adlar.hicri_ay(ay)
        yil, ay_no, gun = (hicri.tamsayi(yil, "Yıl"), hicri.tamsayi(ay_no, "Ay"),
                           hicri.tamsayi(gun, "Gün"))
        if gun == 30 and 1 <= ay_no <= 12 and 1 <= yil <= hicri.SON_YIL \
                and hicri.ay_uzunlugu(yil, ay_no) == 29:
            jdn = hicri.hicri_to_jdn(yil, ay_no, 29) + 1
            ad = hicri.AY_ADLARI[ay_no - 1]
            uyari = (f"{ad} {yil} tablo profilinde 29 gün çeker; ay gözleme göre 30 çektiyse "
                     f"30 {ad}, 29 {ad}'ın ertesi günüdür. Aday bu varsayımla verildi.")
            return Sonuc("hicri", yil, ay_no, gun, None, "profil-disi",
                         adaylar=(Aday(jdn_to_date(jdn), "hicri-gozlem-30-gun",
                                       "29. günün ertesi"),),
                         aralik=_aralik(jdn, sapma), uyarilar=(uyari,), girdi=girdi, **temel)
        if not 1 <= gun <= 30:
            raise GecersizTarih(f"Hicrî bir ay 29 ya da 30 gün çeker: {gun}")
        jdn = hicri.hicri_to_jdn(yil, ay_no, gun)
        miladi = jdn_to_date(jdn)
        aralik = _aralik(jdn, sapma)
    except GecersizTarih as h:
        return _gecersiz("hicri", yil, ay, gun, h, girdi, **temel)
    return Sonuc("hicri", yil, ay_no, gun, miladi, "aritmetik", aralik=aralik, girdi=girdi,
                 jdn=jdn, **temel)


def rumi_sonuc(yil, ay, gun, girdi: str = "", takvim: str = "rumi") -> Sonuc:
    temel = _temel("rumi")
    try:
        ay_no = adlar.rumi_ay(ay)
        jdn = rumi.rumi_to_jdn(yil, ay_no, gun)
    except GecersizTarih as h:
        return _gecersiz(takvim, yil, ay, gun, h, girdi, **temel)
    return Sonuc(takvim, yil, ay_no, gun, jdn_to_date(jdn), "kural", girdi=girdi, jdn=jdn,
                 **temel)


def mali_sonuc(yil, ay, gun, girdi: str = "", profil=None, sivis=None) -> Sonuc:
    p = mali.profil_coz(profil, sivis)   # bilinmeyen profil programcı hatasıdır: ValueError
    if isinstance(yil, int) and not isinstance(yil, bool) and yil >= mali.RUMI_BASLANGIC:
        return rumi_sonuc(yil, ay, gun, girdi, takvim="mali")
    temel = dict(model=p.kimlik, tarih_turu="kuramsal-model", kaynak=p.kaynak)
    try:
        ay_no = adlar.rumi_ay(ay)
        yil, ay_no, gun = (hicri.tamsayi(yil, "Yıl"), hicri.tamsayi(ay_no, "Ay"),
                           hicri.tamsayi(gun, "Gün"))
        if yil < mali.ILK_YIL:
            raise GecersizTarih(f"Malî takvim {mali.ILK_YIL} (1677) yılında başlar: {yil}")
    except GecersizTarih as h:
        return _gecersiz("mali", yil, ay, gun, h, girdi, **temel)

    try:
        secili, secili_hata = mali.mali_to_jdn(yil, ay_no, gun, profil=p), None
    except GecersizTarih as h:
        secili, secili_hata = None, str(h)
    sonuclar = mali.adaylar(yil, ay_no, gun)
    if p.kimlik not in {q.kimlik for q, _, _ in sonuclar}:
        sonuclar.insert(0, (p, secili, secili_hata))

    gunler: dict[int, list[str]] = {}
    for q, jdn, _ in sonuclar:
        if jdn is not None:
            gunler.setdefault(jdn, []).append(q.kimlik)
    adaylar = tuple(Aday(jdn_to_date(j), ", ".join(m), "") for j, m in sorted(gunler.items()))

    if not gunler:
        hep_sivis = all(yil in q.sivis for q, _, _ in sonuclar)
        if hep_sivis and yil in mali.GECIS_YILLARI:
            return Sonuc("mali", yil, ay_no, gun, None, "profil-disi",
                         uyarilar=(secili_hata, *mali.uyarilar(yil, profil=p)),
                         girdi=girdi, **temel)
        return _gecersiz("mali", yil, ay_no, gun, secili_hata, girdi, **temel)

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
        return _gecersiz(takvim, None, None, None, h, metin, **_temel(takvim, kw.get("profil")))
    return cevir_sonuc(takvim, yil, ay, gun, girdi=metin, **kw)


def _temel(takvim: str, profil=None) -> dict:
    if takvim == "hicri":
        return dict(model=hicri.MODEL, tarih_turu="aritmetik-model", kaynak=HICRI_KAYNAK)
    if takvim == "rumi":
        return dict(model=rumi.MODEL, tarih_turu="resmi-takvim-kurali", kaynak=RUMI_KAYNAK,
                    belgesel_dogrulama="kural-kaynakli")
    p = mali.profil_coz(profil)
    return dict(model=p.kimlik, tarih_turu="kuramsal-model", kaynak=p.kaynak)


__all__ = ["Aday", "DURUMLAR", "Sonuc", "cevir_sonuc", "metinden_sonuc"]

