"""Komut satırı.

  osmanli-tarih hicri "12 Rebîülevvel 1300" --gun Cuma
  osmanli-tarih hicri 29/Za/1306
  osmanli-tarih rumi "15 Şubat 1332"
  osmanli-tarih mali "1 Mart 1200" [--profil mali-sahillioglu-hibrit]
  osmanli-tarih miladi 1917-03-01
  osmanli-tarih bul belge.txt
  osmanli-tarih toplu katalog.csv --sutun tarih --takvim hicri -o sonuc.csv
  osmanli-tarih tablo --bas 1200 --son 1342 -o muharrem.csv
  osmanli-tarih profiller
  (tek tarih komutlarında ve bul'da --json: makine okunur çıktı)

Çıkış kodları: 0 başarılı; 1 toplu işte geçersiz ya da bozuk satır var (--kati
ile belirsiz, profil dışı ve çözülemeyen satırlar da sayılır); 2 kullanım,
dosya ya da tek tarih hatası.

Çıktı dosyaları önce geçici bir dosyaya yazılır ve iş başarıyla bitince
hedefin yerine konur; hata olursa var olan çıktı dosyası değişmez. Çıktı
girdiyle aynı dosyaysa (sembolik ya da sert bağlantı dahil) iş reddedilir.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import sys
import tempfile
from datetime import date
from pathlib import Path

from . import bul, cevir, mali, tablo, toplu
from .hatalar import GecersizTarih
from .sonuc import Sonuc, metinden_sonuc, miladi_sonuc


def _yazdir_sonuc(s: Sonuc) -> None:
    if s.miladi is not None:
        print(f"Miladî: {s.gosterim} ({cevir.gun_adi(s.miladi)})")
    print(f"Durum : {s.durum}  [model: {s.model}]")
    if s.aralik:
        print(f"Olası aralık: {s.aralik[0].isoformat()} - {s.aralik[1].isoformat()}")
    for a in s.adaylar:
        print(f"Aday  : {a.miladi.isoformat()} ({a.model})")
    for u in s.uyarilar:
        print(f"Uyarı : {u}")


def _json_yaz(veri) -> None:
    print(json.dumps(veri, ensure_ascii=False, indent=2))


def _miladi(metin: str, profil: str | None, json_cikti: bool = False) -> int:
    d = miladi_sonuc(date.fromisoformat(metin), profil=profil)
    if json_cikti:
        _json_yaz(d)
        return 0
    print(f"Miladî: {d['miladi']} ({d['rejim']}; {d['gun_adi']}) = Jülyen {d['julyen']}")
    h, r, m = d["hicri"], d["rumi"], d["mali"]
    print(f"Hicrî : {h['tarih']} [{h['model']}; gerçek tarih ±1-2 gün]" if "tarih" in h
          else f"Hicrî : ({h['hata']})")
    print(f"Rumî  : {r['tarih']} [{r['model']}]" if "tarih" in r else f"Rumî  : ({r['hata']})")
    if m["durum"] == "kapsam-disi":
        print(f"Malî  : ({m['hata']})")
        return 0
    print(f"Malî  : {m['secili']['tarih']} [{m['secili']['model']}; durum: {m['durum']}]")
    for a in m["adaylar"]:
        if not a["ayni_mi"]:
            print(f"Aday  : {a['tarih']} ({a['model']})")
    for u in m["uyarilar"]:
        print(f"Uyarı : {u}")
    return 0


def _tek(takvim: str, metin: str, gun_adi: str | None, profil: str | None,
         json_cikti: bool = False) -> int:
    if takvim == "miladi":
        return _miladi(metin, profil, json_cikti)
    kw = {"profil": profil} if takvim == "mali" else {}
    s = metinden_sonuc(metin, takvim, **kw)
    if json_cikti:
        veri = s.json_sozluk()
        if takvim == "hicri" and gun_adi and s.miladi is not None:
            veri["gune_uyan"] = [x.isoformat() for x in
                                 cevir.hafta_gunuyle_esle(s.yil, s.ay, s.gun, gun_adi)]
        _json_yaz(veri)
        return 2 if s.durum == "gecersiz" else 0
    if s.durum == "gecersiz":
        raise GecersizTarih(s.hata)
    _yazdir_sonuc(s)
    if takvim == "hicri" and gun_adi and s.miladi is not None:
        adaylar = cevir.hafta_gunuyle_esle(s.yil, s.ay, s.gun, gun_adi)
        print("Güne uyan: " + (", ".join(x.isoformat() for x in adaylar) or "yok"))
    return 0


def _ayni_dosya(a: str, b: str) -> bool:
    try:
        return os.path.samefile(a, b)
    except OSError:
        return Path(a).resolve() == Path(b).resolve()


@contextlib.contextmanager
def _atomik_cikti(yol: str | None, girdi: str | None = None):
    """Geçici dosyaya yazar, başarıda hedefin yerine koyar; hata olursa hedefe dokunmaz."""
    if not yol or yol == "-":
        yield sys.stdout
        return
    if girdi and girdi != "-" and _ayni_dosya(girdi, yol):
        raise ValueError(f"Çıktı dosyası girdiyle aynı dosya: {yol}; başka bir yol verin")
    hedef = Path(yol).resolve()   # sembolik bağlantının gösterdiği dosyaya yaz
    fd, gecici = tempfile.mkstemp(prefix=f".{hedef.name}.", suffix=".tmp", dir=hedef.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            yield f
        if hedef.exists():
            with contextlib.suppress(OSError):
                os.chmod(gecici, hedef.stat().st_mode & 0o7777)
        os.replace(gecici, hedef)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(gecici)
        raise


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="osmanli-tarih",
                                description="Osmanlı dönemi tarihlerini çevirir.")
    alt = p.add_subparsers(dest="komut", required=True)
    profiller = sorted(mali.PROFILLER)
    for ad in ("hicri", "rumi", "mali", "miladi"):
        a = alt.add_parser(ad, help=f"Tek bir {ad} tarihi çevir")
        a.add_argument("tarih")
        if ad == "hicri":
            a.add_argument("--gun", help="Belgede yazan haftanın günü, ör. Cuma")
        if ad in ("mali", "miladi"):
            a.add_argument("--profil", choices=profiller,
                           help=f"Malî model (varsayılan {mali.VARSAYILAN_PROFIL})")
        a.add_argument("--json", action="store_true", help="Makine okunur JSON çıktı")
    b = alt.add_parser("bul", help="Metin dosyasındaki tarih ifadelerini bul ve çevir")
    b.add_argument("dosya", help="UTF-8 metin dosyası; '-' standart girdi")
    b.add_argument("--profil", choices=profiller)
    b.add_argument("--json", action="store_true", help="Makine okunur JSON çıktı")
    t = alt.add_parser("toplu", help="CSV dosyasındaki tarih sütununu çevir")
    t.add_argument("dosya")
    t.add_argument("--sutun", required=True)
    t.add_argument("--takvim", choices=["hicri", "rumi", "mali"], required=True)
    t.add_argument("--profil", choices=profiller)
    t.add_argument("--onek", default="", help="Eklenen sütun adlarına ön ek, ör. ot_")
    t.add_argument("--tablo-guvenli", action="store_true",
                   help="Formül gibi başlayan hücrelere ' ekle (Excel/LibreOffice için)")
    t.add_argument("-o", "--cikti")
    t.add_argument("--reddedilen", help="Bozuk yapılı satırları olduğu gibi bu CSV'ye yaz")
    t.add_argument("--kati", action="store_true",
                   help="Belirsiz, profil dışı ya da çözülemeyen satır varsa da 1 ile çık")
    m = alt.add_parser("tablo", help="Her Hicrî yılın 1 Muharrem tablosu (kılavuzla karşılaştırma)")
    m.add_argument("--bas", type=int, default=1)
    m.add_argument("--son", type=int, default=1400)
    m.add_argument("-o", "--cikti")
    alt.add_parser("profiller", help="Malî modelleri ve kaynaklarını listele")
    a = p.parse_args(argv)
    try:
        if a.komut in ("hicri", "rumi", "mali", "miladi"):
            return _tek(a.komut, a.tarih, getattr(a, "gun", None), getattr(a, "profil", None),
                        a.json)
        if a.komut == "bul":
            metin = sys.stdin.read() if a.dosya == "-" else Path(a.dosya).read_text(encoding="utf-8")
            bulgular = bul.tarihleri_bul(metin, profil=a.profil)
            if a.json:
                _json_yaz([{"metin": f.metin, "baslangic": f.baslangic, "bitis": f.bitis,
                            **f.sonuc.json_sozluk()} for f in bulgular])
            for f in bulgular if not a.json else ():
                sonuc = f.miladi.isoformat() if f.miladi else f"HATA: {f.hata}" if f.hata else "-"
                aday = "; ".join(f"{x.miladi.isoformat()} ({x.model})" for x in f.adaylar)
                print("\t".join([f.metin, f.takvim or "", sonuc, f.durum or "", f.model or "",
                                 aday, " | ".join(f.uyarilar)]))
        elif a.komut == "toplu":
            if a.cikti and a.reddedilen and _ayni_dosya(a.cikti, a.reddedilen):
                raise ValueError("--reddedilen ve -o aynı dosya olamaz")
            with open(a.dosya, encoding="utf-8-sig", newline="") as g, \
                    _atomik_cikti(a.cikti, a.dosya) as c, \
                    (_atomik_cikti(a.reddedilen, a.dosya) if a.reddedilen
                     else contextlib.nullcontext()) as r:
                ozet = toplu.csv_cevir(g, c, a.sutun, a.takvim, onek=a.onek,
                                       tablo_guvenli=a.tablo_guvenli, profil=a.profil,
                                       reddedilen=r)
            print(f"{ozet.toplam} satır: {ozet.cevrilen} çevrildi, {ozet.belirsiz} belirsiz, "
                  f"profil dışı ya da çözülemedi, {ozet.hatali} hatalı "
                  f"({ozet.reddedilen} bozuk yapılı).", file=sys.stderr)
            if ozet.hatali or (a.kati and ozet.belirsiz):
                return 1
        elif a.komut == "tablo":
            with _atomik_cikti(a.cikti) as c:
                tablo.muharrem_tablosu(c, a.bas, a.son)
        elif a.komut == "profiller":
            for pr in (*mali.PROFILLER.values(),
                       *(q for q in mali.aday_profiller() if q.kimlik not in mali.PROFILLER)):
                print(f"{pr.kimlik} ({pr.tur}): {pr.ad}\n  sıvış: {', '.join(map(str, pr.sivis))}"
                      f"\n  sıvış listesi SHA-256: {pr.ozet}\n  kaynak: {pr.kaynak}"
                      f"\n  {pr.aciklama}\n")
        return 0
    except (GecersizTarih, ValueError, OSError) as h:
        print(f"Hata: {h}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
