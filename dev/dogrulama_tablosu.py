"""veri/dogrulama.csv'deki kaynaklı tarihleri paketle çevirip Markdown tablo üretir.

Kullanım: PYTHONPATH=src python dev/dogrulama_tablosu.py
"""
import csv
from datetime import date
from pathlib import Path

import osmanli_tarih as ot

CEVIR = {"hicri": ot.hicri_to_miladi, "rumi": ot.rumi_to_miladi, "mali": ot.mali_to_miladi}
yol = Path(__file__).resolve().parent.parent / "veri" / "dogrulama.csv"

print("| Olay | Kaynaktaki tarih | Kaynağa göre Miladî | Paketin sonucu | Fark (gün) | Kaynak türü |")
print("|---|---|---|---|---|---|")
for s in csv.DictReader(yol.open(encoding="utf-8")):
    beklenen = date.fromisoformat(s["beklenen_miladi"])
    sonuc = CEVIR[s["takvim"]](int(s["yil"]), s["ay"], int(s["gun"]))
    fark = (sonuc - beklenen).days
    kaynak_tarih = f'{s["gun"]} {s["ay"]} {s["yil"]} ({s["takvim"].capitalize()})'
    print(f'| {s["olay"]} | {kaynak_tarih} | {beklenen:%d.%m.%Y} | {sonuc:%d.%m.%Y} | {fark:+d} '
          f'| {s["kaynak_turu"]} |')
