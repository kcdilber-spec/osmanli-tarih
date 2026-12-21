"""Malî takvim, 1677-1925: kuramsal profil ve modeller.

1256 (1840) ve sonrası için Malî takvim Rumî takvimle aynıdır; bu yıllar
``rumi`` modülüne bırakılır. Bu modül 1088-1255 Malî yıllarını **model olarak**
hesaplar. Sonuçlar belgeyle doğrulanmış bir kronoloji değildir.

Kaynaklarda bulunanlar:
- Yılbaşı Jülyen 1 Mart'tır; aylar ve günler Jülyen takvimidir
  (A. Necati Akgür, "Takvim", TDV İslâm Ansiklopedisi, c. 39, ss. 487-490).
- Başlangıç: 4 Safer 1088 (8 Nisan 1677) tarihli ferman (Akgür). Paket ilk
  Malî yıl olarak 1 Mart 1088 = Jülyen 1 Mart 1677'yi kabul eder; bu bir
  varsayımdır, fermanın tarihi değildir.
- Yıl numarası: yılbaşının (1 Mart) içinde bulunduğu Hicrî yılın numarası
  (Akgür). Bu kurala göre yaklaşık 33 yılda bir Hicrî yıl numarası hiç
  yılbaşına denk gelmez ve atlanır: sıvış yılı.
- 1 Mart 1256 = 9 Muharrem 1256 = 13 Mart 1840 (Akgür; Özsaray 2019).
- 1872'de kural bozuldu: 1 Mart 1288 = 3 Muharrem 1289 (Akgür). Sonrası Rumî.

Kaynaklar arasındaki gerilim (çözülmedi):
- Kural, tablo Hicrî takvimiyle uygulanınca 1121, 1154, 1188, 1221 ve 1255
  sıvış yılı çıkar (``mali-akgur-kural``). Akgür 1255'i sıvış yılı olarak anar.
- Halil Sahillioğlu ("Sıvış Yılı Buhranları", 1967-68) s. 102'de 33 yıllık
  döngüden 1155 (1742), 1189 (1775), 1222 (1807) ve 1256 (1840) yıllarını
  verir; bunlar için düşme kararı belgesi göstermez. Aynı makalenin s. 83'ünde
  1255 ve 1288'in fiilen düşülmediği yazılıdır; makalede aktarılan 1152 (1740)
  tarihli bir belge ise 1154'te tedahül beklendiğini söyler.
- Osmanlı ay başları gözleme dayandığı için tablo takvimiyle 1-2 gün fark
  olabilir. 1 Mart'ın 1 Muharrem'e 2 günden yakın düştüğü yıllarda (1709,
  1774, 1807) kuralın sonucu bu farka duyarlıdır.

Bu yüzden modül tek bir "doğru" liste seçmez: her profil bir kimlik, kaynak
ve açıklama taşır; ``adaylar`` bütün modellerin sonucunu birlikte verir.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from functools import lru_cache

from . import rumi
from ._jdn import jdn_to_julian, julian_month_length, julian_to_jdn
from .hatalar import GecersizTarih
from .hicri import jdn_to_hicri, tamsayi

AY_ADLARI = rumi.AY_ADLARI
ILK_YIL = 1088
ILK_JULYEN_YIL = 1677
RUMI_BASLANGIC = 1256          # 1 Mart 1256 = Jülyen 1 Mart 1840
SON_JULYEN_YIL = 1839          # Malî 1255 öncesinin son yılbaşı yılı
GECIS_YILLARI = (1254, 1255)   # 1839-1840 geçişi kaynaklarda tartışmalı
GOZLEM_KAYMALARI = (-2, -1, 1, 2)


@lru_cache(maxsize=8)
def kurala_gore_sivis(kayma: int = 0) -> tuple[int, ...]:
    """Akgür'ün kuralından hesaplanan sıvış yılları (1677-1840).

    ``kayma``: 1 Mart'ın Hicrî tarihi, tablo takviminde ``kayma`` gün sonraki
    günün tarihi gibi okunur; yani +k, ay başlarının tablodan k gün **erken**,
    -k ise k gün **geç** olduğu varsayımıdır. 0 tablo takvimidir.
    """
    atlanan, onceki = [], None
    for jyil in range(ILK_JULYEN_YIL, SON_JULYEN_YIL + 2):
        yil = jdn_to_hicri(julian_to_jdn(jyil, 3, 1) + kayma)[0]
        if onceki is not None:
            atlanan.extend(range(onceki + 1, yil))
        onceki = yil
    return tuple(atlanan)


# Sahillioğlu'nun s. 102'deki listesi, kaynakta yazıldığı gibi (1256/1840 dahil).
SAHILLIOGLU_SIVIS = (1121, 1155, 1189, 1222, 1256)


@dataclass(frozen=True)
class MaliProfil:
    kimlik: str
    ad: str
    sivis: tuple[int, ...]
    tur: str           # "kuramsal" ya da "model"
    kaynak: str
    aciklama: str

    @property
    def ozet(self) -> str:
        """Sıvış listesinin SHA-256 özeti (yeniden üretilebilirlik için)."""
        return liste_ozeti(self.sivis)

    def parametreler(self) -> dict:
        return {"profil": self.kimlik, "tur": self.tur, "sivis": list(self.sivis),
                "sivis_ozeti": self.ozet}


def liste_ozeti(sivis) -> str:
    return hashlib.sha256(",".join(str(s) for s in sorted(sivis)).encode()).hexdigest()


AKGUR_KURAL = MaliProfil(
    "mali-akgur-kural", "Akgür'ün kuralı, tablo Hicrî takvimiyle",
    kurala_gore_sivis(), "kuramsal",
    "A. N. Akgür, \"Takvim\", TDV İslâm Ansiklopedisi 39, ss. 487-490",
    "Malî yıl numarası, 1 Mart'ın düştüğü Hicrî yıldır; Hicrî tarih tablo "
    "takvimiyle (hicri-tablo-II-sivil) hesaplanır. Kuramsal sonuçtur; tarihî "
    "uygulamanın fiilî yıl etiketleri belgeyle doğrulanmadı.")

SAHILLIOGLU_HIBRIT = MaliProfil(
    "mali-sahillioglu-hibrit", "Sahillioğlu'nun 1742/1775/1807 yıllarıyla hibrit model",
    (1121, 1155, 1189, 1222, 1255), "model",
    "H. Sahillioğlu, \"Sıvış Yılı Buhranları\", İÜ İktisat Fakültesi Mecmuası 27 "
    "(1967-68), s. 102 (liste) ve s. 83",
    "Paketin kurduğu bir modeldir, tarihçi tarafından doğrulanmış kronoloji değildir. "
    "1121, 1155, 1189, 1222 Sahillioğlu'nun s. 102'deki listesinden alınır; onun "
    "1256'sı yerine 1255 düşürülür, çünkü 1 Mart 1256 = 13 Mart 1840 sabittir. "
    "Sahillioğlu s. 83'te 1255'in fiilen düşülmediğini yazar; bu gerilim çözülmedi.")

PROFILLER = {p.kimlik: p for p in (AKGUR_KURAL, SAHILLIOGLU_HIBRIT)}
VARSAYILAN_PROFIL = AKGUR_KURAL.kimlik


def _gozlem_profili(kayma: int) -> MaliProfil:
    yon = "erken" if kayma > 0 else "gec"
    yon_metni = "erken" if kayma > 0 else "geç"
    return MaliProfil(
        f"mali-akgur-kural/ay-basi-{yon}-{abs(kayma)}g",
        f"Akgür'ün kuralı, Hicrî ay başları tablodan {abs(kayma)} gün {yon_metni}",
        kurala_gore_sivis(kayma), "model", AKGUR_KURAL.kaynak,
        f"Gözleme dayalı Hicrî ay başlarının tablo takviminden {abs(kayma)} gün {yon_metni} "
        "olduğu varsayımıyla kuralın sonucu (duyarlılık denetimi).")


@lru_cache(maxsize=1)
def aday_profiller() -> tuple[MaliProfil, ...]:
    """Belirsizlik denetiminde birlikte hesaplanan profiller (yinelenen liste yok)."""
    sonuc, gorulen = [], set()
    for p in (AKGUR_KURAL, SAHILLIOGLU_HIBRIT, *map(_gozlem_profili, GOZLEM_KAYMALARI)):
        if p.sivis not in gorulen:
            gorulen.add(p.sivis)
            sonuc.append(p)
    return tuple(sonuc)


def yapisal_dogrula(ay: int, gun: int) -> None:
    """Modelden bağımsız denetim: Malî ay 1-12, gün o Jülyen ayında olabilecek en çok gün.

    Şubat için 29 kabul edilir (artık yıl olasılığı); kesin uzunluk modelin
    verdiği Jülyen yıla göre ayrıca denetlenir.
    """
    if not 1 <= ay <= 12:
        raise GecersizTarih(f"Ay 1-12 arasında olmalı (1 = Kânûn-ı Sânî): {ay}")
    en_cok = 29 if ay == 2 else julian_month_length(2001, ay)
    if not 1 <= gun <= en_cok:
        raise GecersizTarih(f"{AY_ADLARI[ay - 1]} ayı en çok {en_cok} gün çeker: {gun}")


def _rezerv_profiller() -> dict[str, MaliProfil]:
    return {**PROFILLER, **{p.kimlik: p for p in aday_profiller()}}


def profil_coz(profil=None, sivis=None) -> MaliProfil:
    """Kimlik, ``MaliProfil`` ya da özel sıvış listesinden profili döndürür.

    Paketin kendi kimliklerinden biri farklı bir listeyle verilirse ``ValueError``:
    aksi hâlde sonuç yanlış model ve kaynakla etiketlenirdi.
    """
    if sivis is not None:
        if profil is not None:
            raise ValueError("profil ve sivis birlikte verilemez")
        liste = _liste_dogrula(sivis)
        return MaliProfil(f"mali-ozel-{liste_ozeti(liste)[:12]}", "Kullanıcının sıvış listesi",
                          liste, "model", "kullanıcı", "Kullanıcının verdiği sıvış listesi.")
    if profil is None:
        return AKGUR_KURAL
    if isinstance(profil, MaliProfil):
        rezerv = _rezerv_profiller().get(profil.kimlik)
        if (rezerv is not None and profil != rezerv) or (
                profil.kimlik.startswith("mali-ozel-")
                and profil.kimlik != f"mali-ozel-{liste_ozeti(profil.sivis)[:12]}"):
            raise ValueError(f"'{profil.kimlik}' paketin ayrılmış bir profil kimliğidir ve "
                             "verilen profil onunla aynı değil; kendi profilinize başka bir "
                             "kimlik verin")
        _liste_dogrula(profil.sivis)
        return profil
    try:
        return _rezerv_profiller()[profil]
    except (KeyError, TypeError):
        raise ValueError(f"Bilinmeyen Malî profil: {profil!r}; "
                         f"seçenekler: {', '.join(PROFILLER)}") from None


def _liste_dogrula(sivis) -> tuple[int, ...]:
    liste = tuple(sivis)
    for s in liste:
        if isinstance(s, bool) or not isinstance(s, int):
            raise ValueError(f"Sıvış yılı tamsayı olmalı: {s!r}")
    if len(set(liste)) != len(liste):
        raise ValueError(f"Sıvış listesinde yinelenen yıl var: {liste}")
    disarda = [s for s in liste if not ILK_YIL < s < RUMI_BASLANGIC]
    if disarda:
        raise ValueError(f"Sıvış yılları {ILK_YIL + 1}-{RUMI_BASLANGIC - 1} arasında olmalı "
                         f"(1256 ve sonrası resmî Rumî takvimdir): {disarda}")
    liste = tuple(sorted(liste))
    _tablo(liste)   # 1840 bağlantısını denetler
    return liste


@lru_cache(maxsize=32)
def _tablo(sivis: tuple[int, ...]) -> tuple[dict[int, int], dict[int, int]]:
    """Malî yıl -> yılbaşının Jülyen yılı ve tersi."""
    yildan, julyenden = {}, {}
    yil = ILK_YIL
    for jyil in range(ILK_JULYEN_YIL, SON_JULYEN_YIL + 1):
        while yil in sivis:
            yil += 1
        yildan[yil], julyenden[jyil] = jyil, yil
        yil += 1
    if julyenden[SON_JULYEN_YIL] != RUMI_BASLANGIC - 2:
        raise ValueError(
            "Sıvış listesi 1840'taki 1 Mart 1256 başlangıcıyla tutarsız: "
            f"1839 yılbaşı {julyenden[SON_JULYEN_YIL]} çıkıyor, 1254 olmalı")
    return yildan, julyenden


def mali_to_jdn(yil: int, ay: int, gun: int, sivis=None, profil=None) -> int:
    """Seçilen tek profile göre Malî tarihi JDN'e çevirir.

    Profil bu yıl numarasını kullanmıyorsa ``GecersizTarih`` fırlatır. Bütün
    modelleri birlikte görmek için ``cevir_sonuc("mali", ...)`` kullanın.
    """
    yil, ay, gun = tamsayi(yil, "Yıl"), tamsayi(ay, "Ay"), tamsayi(gun, "Gün")
    p = profil_coz(profil, sivis)   # 1256 sonrası da profil denetlenir
    if yil >= RUMI_BASLANGIC:
        return rumi.rumi_to_jdn(yil, ay, gun)
    if yil < ILK_YIL:
        raise GecersizTarih(f"Malî takvim {ILK_YIL} (1677) yılında başlar: {yil}")
    if yil in p.sivis:
        raise GecersizTarih(f"{yil}, {p.kimlik} profilinde sıvış yılıdır; "
                            "bu profilde bu yıl numarası kullanılmaz")
    yildan, _ = _tablo(p.sivis)
    if yil not in yildan:
        raise GecersizTarih(f"{yil} Malî yılı bu sıvış listesiyle desteklenen aralıkta değil")
    if not 1 <= ay <= 12:
        raise GecersizTarih(f"Ay 1-12 arasında olmalı (1 = Kânûn-ı Sânî): {ay}")
    jyil = yildan[yil] if ay >= 3 else yildan[yil] + 1
    son = julian_month_length(jyil, ay)
    if not 1 <= gun <= son:
        raise GecersizTarih(f"{AY_ADLARI[ay - 1]} {yil} için gün 1-{son} arasında olmalı: {gun}")
    return julian_to_jdn(jyil, ay, gun)


def jdn_to_mali(jdn: int, sivis=None, profil=None) -> tuple[int, int, int]:
    p = profil_coz(profil, sivis)
    if jdn >= julian_to_jdn(1840, 3, 1):
        return rumi.jdn_to_rumi(jdn)
    if jdn < julian_to_jdn(ILK_JULYEN_YIL, 3, 1):
        raise GecersizTarih("Malî takvim (paketin varsayımıyla) Jülyen 1 Mart 1677'de başlar")
    jyil, ay, gun = jdn_to_julian(jdn)
    bas = jyil if ay >= 3 else jyil - 1
    _, julyenden = _tablo(p.sivis)
    return julyenden[bas], ay, gun


def adaylar(yil: int, ay: int, gun: int) -> list[tuple[MaliProfil, int | None, str | None]]:
    """Her aday profil için (profil, JDN ya da None, hata) üçlüsü."""
    sonuc = []
    for p in aday_profiller():
        try:
            sonuc.append((p, mali_to_jdn(yil, ay, gun, profil=p), None))
        except GecersizTarih as h:
            sonuc.append((p, None, str(h)))
    return sonuc


def ters_adaylar(jdn: int) -> list[tuple[MaliProfil, tuple[int, int, int]]]:
    """Bir günün bütün aday profillerdeki Malî karşılıkları."""
    return [(p, jdn_to_mali(jdn, profil=p)) for p in aday_profiller()]


def uyarilar(yil: int, sivis=None, profil=None) -> list[str]:
    """Yıl için kaynak belirsizliği açıklamaları (boş liste: belirsizlik görülmedi)."""
    yil = tamsayi(yil, "Yıl")
    if yil >= RUMI_BASLANGIC or yil < ILK_YIL:
        return []
    notlar = []
    sonuclar = {}
    for p in (profil_coz(profil, sivis), *aday_profiller()):
        sonuclar[p.kimlik] = None if yil in p.sivis else _tablo(p.sivis)[0].get(yil)
    farkli = {v for v in sonuclar.values() if v is not None}
    kullanmayan = [k for k, v in sonuclar.items() if v is None]
    if len(farkli) > 1:
        notlar.append(f"{yil} yılının yılbaşı modeller arasında farklı Jülyen yıla düşüyor")
    if kullanmayan and farkli:
        notlar.append(f"{yil} yıl numarası şu modellerde hiç kullanılmaz (sıvış): "
                      f"{', '.join(kullanmayan)}")
    if len(farkli) > 1 or (kullanmayan and farkli):
        notlar.append("Belgedeki Hicrî tarih ya da haftanın günüyle karşılaştırın")
    if yil in GECIS_YILLARI:
        notlar.append(
            "1839-1840 geçişi kaynaklarda tartışmalı: Akgür'e göre 1255 sıvış yılıdır, "
            "Sahillioğlu (s. 83) 1255'in fiilen düşülmediğini yazar; birincil belgeyle "
            "doğrulanmadı")
    return notlar


def uyari(yil: int, sivis=None, profil=None) -> str | None:
    """``uyarilar`` sonucunu tek metin olarak döndürür; yoksa ``None``."""
    return "; ".join(uyarilar(yil, sivis, profil)) or None
