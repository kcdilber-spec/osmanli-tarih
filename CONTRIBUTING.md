# Katkı rehberi / Contributing

Katkılarınızı memnuniyetle karşılıyoruz. / Contributions are welcome.

## En değerli katkı: belgeye dayalı tarih

Paketin bir belgedeki ya da basılı bir tablodaki tarihle çeliştiğini
gördüyseniz bir konu (issue) açın: **Belgeye dayalı hata bildirimi** şablonunu
kullanın ya da `veri/dogrulama.csv` dosyasına bir satır ekleyip çekme isteği
(pull request) gönderin. Her satırda şunlar bulunmalı:

| Alan | Açıklama |
|---|---|
| `olay`, `takvim`, `yil`, `ay`, `gun` | Belgede yazan tarih (takvim: hicri, rumi, mali) |
| `beklenen_miladi` | Kaynağın verdiği Miladî karşılık (YYYY-AA-GG) |
| `tarih_rejimi` | Kaynağın Miladî tarihi Gregoryen mi Jülyen mi verdiği |
| `eser`, `sayfa`, `belge_no`, `url_doi` | Tam künye; arşiv belgesinde fon/dosya/gömlek numarası |
| `transkripsiyon` | Tarihin belgedeki yazılışı (çeviriyazı) |
| `kaynak_turu` | birincil, birincil (çeviri), ikincil |

Özellikle aranıyor: 1677-1840 arası **Malî** tarihli belgelerin Hicrî ya da
Miladî karşılıkları (1709, 1742, 1775, 1807 ve 1839-1840 yılbaşları), Faik
Reşit Unat'ın *Hicrî Tarihleri Milâdî Tarihe Çevirme Kılavuzu* ve
*Takvîmü's-Sinîn* tablolarıyla satır satır karşılaştırma.

Bir kaynak kuralları değiştiriyorsa lütfen kuralı doğrudan değiştirmeyin:
yeni bir Malî profil (`src/osmanli_tarih/mali.py`, `MaliProfil`) olarak
önerin. Paket kaynaklar arasında taraf tutmaz, farkı gösterir.

## Testler

```bash
PYTHONPATH=src python -m unittest discover -s tests
pip install -r requirements-dev.txt && PYTHONPATH=src python dev/capraz_kontrol.py
PYTHONPATH=src python dev/dogrulama_tablosu.py
```

Her hata düzeltmesi önce başarısız olan bir regresyon testiyle gelmelidir.
Paketin çalışma bağımlılığı yoktur; lütfen yeni bağımlılık eklemeyin.

## English

The most valuable contribution is a dated document or printed table that
disagrees with the package. Open an issue with the "document-based error
report" template, or add a row to `veri/dogrulama.csv` with a full citation
(work, page, archive reference, URL/DOI), the calendar regime of the
Gregorian date (Gregorian or Julian) and a transcription of the date as
written. Where sources disagree, propose a new fiscal (Malî) profile rather
than changing the default rule. Please add a failing regression test with
every fix, and keep the package dependency-free.
