# osmanli-tarih (English documentation)

[![Tests](https://github.com/kcdilber-spec/osmanli-tarih/actions/workflows/test.yml/badge.svg)](https://github.com/kcdilber-spec/osmanli-tarih/actions/workflows/test.yml)
[![PyPI](https://img.shields.io/pypi/v/osmanli-tarih.svg)](https://pypi.org/project/osmanli-tarih/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25515521.svg)](https://doi.org/10.5281/zenodo.25515521)

A small, dependency-free Python package that converts Ottoman-era **Hijri**,
**Rumi** and fiscal **Mali** dates to the **Gregorian** calendar and between each
other. It is an auditable **research-software prototype**: the recommended
structured API (`cevir_sonuc`, `metinden_sonuc`, `miladi_sonuc`; `--json` on the
command line) returns, with every date, the model that produced it, its source,
possible candidate dates and warnings. The single-model functions
(`hicri_to_miladi` etc.) return only the date.

- **Try it without installing:** [browser demo](https://kcdilber-spec.github.io/osmanli-tarih/)
  (one date, dates in a text, a CSV file; your data stays in the browser).
- **Convert a catalogue spreadsheet:** `osmanli-tarih dosya catalogue.xlsx`
  ([File conversion](#file-conversion-csv-and-excel)).

The primary documentation is the Turkish [README.md](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/README.md);
this file covers the same ground. Function names, status values and output
column names are Turkish; a [glossary](#glossary) is at the end.

## What it does and does not do

- Converts Rumi dates (1840-1925) with the official calendar rules.
- Converts Hijri dates with the **tabular (arithmetical) calendar**. Months in
  Ottoman documents began with the sighting of the crescent, so the actual date
  can differ by 1-2 days.
- Converts pre-1840 fiscal (Mali) dates as a **model**. Fiscal year labels
  (the skipped *sıvış* years) are disputed in the literature; the package does
  not pick one "correct" list but shows where the models differ.
- It does not verify a result against documents. To date an archival document,
  read the result together with the weekday and other dates in the document.

## Similar tools

Date conversion and batch conversion are not new in themselves:

- The Turkish Historical Society's online *Tarih Çevirme Kılavuzu* and the
  converter of Dijital Tarih Akademisi convert Hijri, Rumi and Gregorian dates.
- Till Grallert's [xslt-calendar-conversion](https://github.com/tillgrallert/xslt-calendar-conversion)
  (XSLT, since 2014) covers Hijri, Julian/Rumi, Mali and Coptic calendars with a
  JDN approach.
- [convertdate](https://pypi.org/project/convertdate/) covers Hijri, Gregorian and
  Julian calendars in Python, but not the Rumi and Mali regimes.

What this package adds: a dependency-free Python API and command line with a
Turkish focus; explicit modelling of the fiscal *sıvış* uncertainty; archive
catalogue abbreviations; finding dates in running text; batch conversion of CSV
and Excel files; and a sourced, reproducible validation table.

## Calendars and models

| Calendar | Range | Model id | Kind of result |
|---|---|---|---|
| Hijri | 1 Muharram 1 - 2 Rabi II 9666 AH (= 31 Dec 9999, Python `date` limit) | `hicri-tablo-II-sivil` | Arithmetical; the actual date can differ by ±1-2 days |
| Rumi | 1 Mart 1256 - 31 Kânûn-ı Evvel 1341 (13 March 1840 - 31 December 1925) | `rumi-resmi-1840-1925` | Official calendar rule |
| Mali | 1 Mart 1088 - 1255 (1677-1840) | `mali-akgur-kural` (default) and other profiles | Theoretical model |

From 1256 onwards the package converts fiscal dates with the Rumi calendar rule.
This is for official calendar dates; the conventions of the budget (fiscal) year
and of particular document types need to be assessed separately.

## Installation

Python 3.10 or later. The package has no dependencies.

```bash
pip install osmanli-tarih
pip install "osmanli-tarih[excel]"   # adds openpyxl, for Excel (.xlsx) files
```

Or from source:

```bash
git clone https://github.com/kcdilber-spec/osmanli-tarih
cd osmanli-tarih
pip install .
```

## Usage

### Recommended: one result type

```python
from datetime import date
import osmanli_tarih as ot

s = ot.cevir_sonuc("mali", 1155, "Mart", 1)
s.miladi       # date(1742, 3, 12)  (result of the default model)
s.durum        # "belirsiz" (uncertain)
s.model        # "mali-akgur-kural"
s.uyarilar     # warnings, e.g. that 1155 is a skipped year in another model

s = ot.cevir_sonuc("mali", 1154, "Mart", 1)
s.miladi, s.durum   # (None, "profil-disi"): 1154 does not exist in the default model
s.adaylar           # (Aday(date(1742, 3, 12), "mali-sahillioglu-hibrit"),)

s = ot.metinden_sonuc("4 Zilhicce 987", "hicri")
s.gosterim     # "1580-02-01 (öncül Gregoryen) = Jülyen 1580-01-22"
s.aralik       # (date(1580, 1, 30), date(1580, 2, 3)): possible range
s.sozluk()     # flat dict for CSV (nested fields as JSON text)
s.json_sozluk()   # nested, machine-readable dict

ot.hucre_cevir("15 Şubat 1332")   # calendar detected from the month name (see below)
ot.miladi_sonuc(date(1742, 3, 12))["mali"]   # reverse: every model's label, status, warnings
```

`Sonuc` fields: `miladi` (Gregorian date), `julyen` (Julian equivalent),
`rejim` (calendar regime of `miladi`), `gosterim` (display string), `durum`
(status), `model`, `model_turu`, `model_parametreleri` (for Mali: the skipped-year
list and its SHA-256), `adaylar` (candidates, with model ids), `aday_durumu`,
`aralik` (possible range), `uyarilar` (warnings), `kaynak` (source), `tarih_turu`,
`belgesel_dogrulama` (documentary verification, always `dogrulanmadi` = not
verified), `hata` (error). CSV and `--json` output carry all of these and the
package version.

| `durum` | Meaning |
|---|---|
| `kural` | Official calendar rule (Rumi 1840-1925) |
| `aritmetik` | Tabular Hijri calendar; look for the actual day within `aralik` |
| `model` | Pre-1840 Mali; all models give the same day, but it is not verified against documents |
| `belirsiz` | Uncertain: models give different days, the year is missing in some models, sources conflict or the calendar was assumed |
| `profil-disi` | Not valid in the chosen model, valid in another model or reading; see `adaylar` |
| `cozulemedi` | Structurally valid, but no model yields a day and the sources conflict (Mali 1255); `adaylar` is empty |
| `gecersiz` | Structurally impossible (month 0, 32 March, 31 February), unreadable, or calendar not recognised |

`cevir_sonuc`, `metinden_sonuc` and `hucre_cevir` do not raise on date errors;
they report the problem in `durum` and `hata`. Pre-15 October 1582 Gregorian
dates are proleptic; use `julyen` or `gosterim` for the Julian equivalent.

### File conversion (CSV and Excel)

To convert the date column of a catalogue or data table with one command:

```bash
osmanli-tarih dosya catalogue.xlsx                 # writes catalogue-cevrilmis.xlsx
osmanli-tarih dosya catalogue.csv                  # writes catalogue-cevrilmis.csv
osmanli-tarih dosya catalogue.xlsx --sutun "Document date" --takvim hicri -o result.csv
```

- **Date column:** if `--sutun` is not given, a column named `tarih` or `date`
  (or containing these words) is chosen; failing that, the column whose values
  mostly read as dates. If no decision can be made, the command stops and asks
  for `--sutun`.
- **Calendar:** with the default `--takvim otomatik`, each cell's calendar is
  taken from its month name: a Hijri month name or catalogue abbreviation
  (`29/Za/1306`) means Hijri; a Julian month name with a year of 1256 or later
  means Rumi; with an earlier year the cell is **assumed** to be Mali, a warning
  is written and the status becomes `belirsiz`. Cells without a month name
  (`12/3/1300`) cannot be assigned a calendar; they are marked `gecersiz` and
  need an explicit `--takvim hicri`, `rumi` or `mali`.
- **Added columns:** `takvim` (calendar), `miladi`, `julyen`, `gun_adi`
  (weekday), `olasi_bas` / `olasi_son` (possible range), `durum`, `model`,
  `adaylar`, `uyari`, `hata`, `belgesel_dogrulama`, `paket_surumu`.
  `--tum-sutunlar` adds all provenance columns of the `toplu` command. Input
  columns and values are kept as they are.
- **Excel:** the first sheet is read (`--sayfa` for another). The second sheet of
  the output (`aciklama`) explains the status values and limits. All cells are
  written as text, never as formulas. Excel support needs
  `pip install "osmanli-tarih[excel]"`; the package itself stays dependency-free.
- **CSV:** the delimiter (comma, semicolon, tab) is detected and kept. The output
  is UTF-8 with a BOM so that Excel shows Turkish letters correctly, and cells
  starting with `=`, `+`, `-` or `@` get a leading `'` (turn off with `--ham`).
- The input file is never changed. Exit codes as for `toplu` (below), including
  `--kati`.

To convert a single date and detect its calendar: `osmanli-tarih cevir "fî 12
Rebîülevvel sene 1300"`. In Python: `ot.dosya_cevir("catalogue.xlsx")`,
`ot.hucre_cevir(...)` and `ot.otomatik_sonuc(...)`.

### Browser demo

[kcdilber-spec.github.io/osmanli-tarih](https://kcdilber-spec.github.io/osmanli-tarih/)
lets you try the package without installing it: one date, dates in a text, and
CSV files. The page runs Python in the browser (Pyodide, loaded from jsDelivr)
and loads the latest release of the package from PyPI; the conversion is done by
the package itself, and the dates you type and files you choose are not sent to
a server. The page's source is in `docs/`.

### Single-model functions

```python
ot.hicri_to_miladi(1300, "Rebîülevvel", 12)    # date(1883, 1, 21)
ot.rumi_to_miladi(1332, "Şubat", 15)           # date(1917, 2, 28)
str(ot.miladi_to_rumi(date(1917, 3, 1)))       # "1 Mart 1333"
ot.mali_to_miladi(1200, "Mart", 1)             # date(1786, 3, 12), default model
ot.mali_to_miladi(1154, 3, 1, profil="mali-sahillioglu-hibrit")   # date(1742, 3, 12)
ot.miladi_to_mali_adaylari(date(1742, 3, 12))  # the fiscal label in every model
ot.donustur("rumi", 1333, "Mart", 1, "hicri")  # Tarih: 7 Cemâziyelevvel 1335
ot.olasi_aralik(1293, "Zilhicce", 7)           # (date(1876, 12, 22), date(1876, 12, 26))
ot.hafta_gunuyle_esle(1300, "Rebîülevvel", 12, "Cuma")   # [date(1883, 1, 19)]: narrow by weekday
```

These return a single model's result and raise `GecersizTarih` on invalid
input. Month names tolerate spelling variants (`Rebiülevvel`, `rebiulevvel`,
`3`; `Teşrin-i Evvel`, `tesrinievvel`, `Ekim`). The Turkish State Archives
catalogue abbreviations (M, S, Ra, R, Ca, C, B, Ş, N, L, Za, Z) and the
`29/Za/1306` form are recognised.

### Finding dates in a text

```python
for b in ot.tarihleri_bul("... fî 12 Rebîülevvel sene 1300 ... 1 Mart 1155 ..."):
    print(b.metin, b.takvim, b.miladi, b.durum, b.uyarilar)
```

Limits: the calendar is inferred **only from the month name**, not from the
document's context; a Julian month name with a year before 1256 is taken as Mali,
with a warning, and the result is `belirsiz`. Years must have 3-4 digits (Hijri
100-1500; with Julian month names at most 1341, larger years are treated as
Gregorian and skipped). Invalid days (0, 40, 100) are returned as `gecersiz`
findings rather than skipped. Modern month names (Ocak, Ekim, Kasım, Aralık) are
flagged.

### Command line

```bash
osmanli-tarih cevir "fî 12 Rebîülevvel sene 1300"   # calendar from the month name
osmanli-tarih hicri "12 Rebîülevvel 1300" --gun Cuma
osmanli-tarih rumi "15 Şubat 1332"
osmanli-tarih mali "1 Mart 1155"               # status, model, candidates, warnings
osmanli-tarih mali "1 Mart 1154" --profil mali-sahillioglu-hibrit
osmanli-tarih miladi 1742-03-12                # Hijri, Rumi, Mali (all models), Julian
osmanli-tarih mali "1 Mart 1155" --json        # machine-readable (also cevir, miladi, bul)
osmanli-tarih profiller                        # fiscal models and their sources
osmanli-tarih bul document.txt                 # find and convert dates in a text file
osmanli-tarih dosya catalogue.xlsx             # see "File conversion" above
osmanli-tarih toplu catalogue.csv --sutun tarih --takvim hicri -o result.csv \
    --reddedilen broken.csv --kati
osmanli-tarih tablo --bas 1200 --son 1342 -o muharrem.csv
```

`toplu` is the fully explicit batch command (column and calendar required). Rows
with more or fewer fields than the header are not converted and not dropped: they
are marked `gecersiz`, with their raw fields kept in `ham_alanlar`;
`--reddedilen` also writes them unchanged to a separate file. Exit code: 1 if
there are invalid or broken rows (with `--kati`, also uncertain, out-of-profile
or unresolved rows); 2 for usage or file errors. `--tablo-guvenli` protects
against spreadsheet formula injection. Output is written to a temporary file
first; writing over the input is refused.

`veri/muharrem_1_1500.csv` gives 1 Muharram of every Hijri year with its
proleptic Gregorian and Julian dates, weekday and leap-year flag, for comparison
with printed conversion tables. It is not an independent historical gold
standard.

## Fiscal (Mali) calendar and skipped years

What the sources say:

- The fiscal calendar starts with a decree dated 4 Safer 1088 (8 April 1677)
  (Akgür). The package takes 1 Mart 1088 = Julian 1 March 1677 as the first day;
  this is an assumption.
- The year begins on Julian 1 March; its number is that of the Hijri year in
  which 1 March falls (Akgür). Under this rule a Hijri year number is skipped
  roughly every 33 years: the **sıvış** year.
- 1 Mart 1256 = 9 Muharrem 1256 = 13 March 1840 (Akgür; Özsaray 2019).
- 1 Mart 1288 = 3 Muharrem 1289 = 13 March 1872: the alignment was abandoned (Akgür).

Tension between the sources, **unresolved**:

- Applying the rule with the tabular Hijri calendar gives skipped years 1121,
  1154, 1188, 1221 and 1255. Akgür names 1255 as a skipped year.
- Halil Sahillioğlu ("Sıvış Yılı Buhranları", 1967-68, p. 102) gives 1155
  (1742), 1189 (1775), 1222 (1807) and 1256 (1840) from the 33-year cycle,
  without decision documents for these years. On p. 83 of the same article, 1255
  and 1288 are said not to have been skipped in practice. A document of 1152
  (1740) quoted in the article expects the adjustment in 1154.
- Ottoman month starts were observational, so they can differ by 1-2 days from
  the tabular calendar. In 1709, 1774 and 1807, where 1 March falls within 2 days
  of 1 Muharram, the rule's outcome is sensitive to this.

The package's fiscal models (`osmanli-tarih profiller`):

| Profile | Kind | Skipped years | Note |
|---|---|---|---|
| `mali-akgur-kural` (default) | theoretical | 1121, 1154, 1188, 1221, 1255 | Akgür's rule with the tabular Hijri calendar |
| `mali-sahillioglu-hibrit` | model | 1121, 1155, 1189, 1222, 1255 | Sahillioğlu's 1742/1775/1807 years; 1255 is dropped instead of his 1256. **Not a historian-verified chronology.** |
| `mali-akgur-kural/ay-basi-erken-1g`, `...-erken-2g` | model | 1120, ...; 1120, 1154, 1187, ... | Sensitivity: month starts 1-2 days earlier than the table |

`cevir_sonuc("mali", ...)` computes all these models together: if their days
differ or a year is missing in one model, the result is `belirsiz` or
`profil-disi`. The 1839-1840 transition is always flagged: 1254 `belirsiz`, 1255
`cozulemedi`. Of the 168 fiscal year numbers 1088-1255, the models agree on 157
(`model`); 6 are `belirsiz`, 4 `profil-disi` in the default model and 1
`cozulemedi`. This only shows how far the chosen models agree with each other; it
is not a rate of historical accuracy. The sensitivity profiles test fixed shifts
of 1-2 days; they do not exhaust month-by-month observational differences and are
not a probability distribution or confidence interval.

## Validation

1. **Unit and regression tests** (`tests/`): turning points, the day before and
   after each transition (1709, 1742, 1775, 1807, 1839/1840, 1872, 1917, 1918,
   1926), round trips and invalid input. `tests/test_regresyon_1.py` and
   `tests/test_regresyon_2.py` hold the counter-examples found in two code
   reviews (21 December 2026) with their expected status and fields.
2. **Sourced dates** (`veri/dogrulama.csv`): 26 dates whose equivalents are given
   in published sources, each with work, page, document number, URL/DOI, calendar
   regime, transcription and source type (primary/secondary). Rumi and Mali rows
   must match exactly; for Hijri rows the source's day must fall within the
   possible range. The comparison table is in the Turkish README and is
   regenerated with `PYTHONPATH=src python dev/dogrulama_tablosu.py`. The Hijri
   rows that differ by one day are expected: the tabular calendar computes the
   month start, whereas in documents the month began with the sighting of the
   crescent.
3. **Cross-check** (`dev/capraz_kontrol.py`): every day 1700-1950 compared with a
   pinned version of convertdate (91,675 days, 0 mismatches, run by the developer
   and on every change in GitHub Actions; not independently reproduced). This
   checks the implementation of the tabular Hijri model and of the Julian day
   correspondence of Rumi dates; it does not validate the historical
   observational calendar or the Rumi/Mali **year labels**.
4. **Sourced fiscal year labels** (`veri/mali_yil_etiketleri.csv`,
   `tests/test_mali_yil_etiketleri.py`): for 13 fiscal years between 1088 and
   1256, the Julian year in which the year began, or whether it was skipped. The
   rows were taken from a comparison form and each source was opened and checked
   separately. 7 rows are verified and 1 partly verified, and these 8 agree with
   the default model; in 4 rows the sources conflict (1154/1155, 1189, 1255), and
   the package already marks these years `belirsiz`, `profil-disi` or
   `cozulemedi`; 1 row could not be verified. **This is not a historian's
   review.**

Round-trip tests show internal consistency, not historical accuracy. For the
pre-1840 fiscal period the table holds a single day-level match (1 Mart 1254 =
13 March 1839, citing a mint register); the other evidence is at year level.

## Method and sources

**Hijri:** in the 30-year cycle, years 2, 5, 7, 10, 13, 16, 18, 21, 24, 26 and 29
are leap years; 1 Muharram 1 = Julian 16 July 622, a Friday. In van Gent's
classification this is the "type II, civil epoch" tabular calendar; type I and
Thursday-epoch variants give other results. ±2 days is a working tolerance, not
a statistical confidence interval or a guarantee. The 30th day of a 29-day month
in the tabular profile is not rejected: it returns `profil-disi` with the "day
after the 29th" as candidate; impossible input such as day 31 returns
`gecersiz`.

**Rumi, 1840-1925:**
- Starts with 1 Mart 1256 = 13 March 1840; days are Julian and the year begins
  in March.
- March-December: Julian year = Rumi year + 584; January and February: + 585.
- 1917 reform: 15 Şubat 1332 (28 February 1917) is followed by 1 Mart 1333;
  16-28 Şubat 1332 (13 days) were skipped. Julian 1917 is not a leap year, so
  29 Şubat 1332 does not exist.
- 1333 has ten months, March-December; 1334 begins on 1 January 1918 and its
  days are Gregorian.
- Law no. 698 (art. 2): 31 Kânûn-ı Evvel 1341 is followed by 1 January 1926.

These rules are for **official calendar dates**. Conventions of the budget
(fiscal) year and of particular document types need to be assessed separately.

**Sources:**
- A. Necati Akgür, "Takvim", *TDV İslâm Ansiklopedisi* 39, pp. 487-490.
- Halil Sahillioğlu, "Sıvış Yılı Buhranları", *İÜ İktisat Fakültesi Mecmuası* 27
  (1967-68), pp. 75-111 (especially pp. 83, 101-102).
- M. Özsaray, "Osmanlı belgelerinde kullanılan tarih türleri", *Hazine-i Evrak* 1
  (2019), pp. 28-41.
- Takvimde Tarih Mebdeinin Tebdili Hakkında Kanun, no. 698 (Resmî Ceride 260,
  2 January 1926).
- R. H. van Gent, "Variants of the tabular Islamic calendar", Utrecht University.
- Wikipedia, "Rumi calendar": secondary source for the 1917 and 1918 reforms
  (comparison with primary texts pending).
- Catalogue abbreviations of the Presidency of State Archives of the Republic of
  Türkiye.

## Known limits and open work

- **The fiscal chronology 1677-1840 has not been reviewed by a historian.** At
  year level 8 sourced rows agree with the default model, but around 1742, 1775
  and 1839-1840 the sources conflict (Sahillioğlu p. 102 vs. the 1740 *telhis*
  published by Gemici vs. Akgür). This needs to be resolved with primary
  documents, Unat's guide and the *Takvîmü's-Sinîn* tables.
- **Hijri ±1-2 days:** the tabular calendar cannot reproduce observational month
  starts. If the document gives the weekday, narrow the result with
  `hafta_gunuyle_esle`.
- **The 1917 and 1918 reforms** rest on secondary sources for now.
- **Not covered:** documents that mix Rumi dates with Hijri year numbers;
  Umm al-Qura or observation-based Hijri tables; budget-year conventions.
- The data files (`veri/`) are in the repository and the source distribution
  (sdist), not in the installed package (wheel).

Expert contributions are welcome: if a result contradicts a printed table or a
document, open an issue as described in
[CONTRIBUTING.md](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/CONTRIBUTING.md).
Security reports: [SECURITY.md](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/SECURITY.md).

## Development

```bash
PYTHONPATH=src python -m unittest discover -s tests
pip install -r requirements-dev.txt && PYTHONPATH=src python dev/capraz_kontrol.py
PYTHONPATH=src python dev/dogrulama_tablosu.py
```

Changes are recorded in [CHANGELOG.md](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/CHANGELOG.md).

## Citation and license

If you use the package in your work, please cite it with its version number; see
[CITATION.cff](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/CITATION.cff).
Zenodo archive, all versions: [doi:10.5281/zenodo.25515521](https://doi.org/10.5281/zenodo.25515521).
Each version's own DOI is listed on the Zenodo record (e.g. 0.5.3:
10.5281/zenodo.25515522); citing the DOI of the version you used is recommended.

> Dilber, K. C. (2026). *osmanli-tarih: Osmanlı dönemi Hicrî, Rumî ve Malî tarih
> çevirici* (Version 0.6.0) [Software]. Zenodo. https://doi.org/10.5281/zenodo.25515521

License: [MIT](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/LICENSE).

## Glossary

| Turkish | English |
|---|---|
| Hicrî, Rumî, Malî, Miladî | Hijri, Rumi, fiscal (Mali), Gregorian |
| Jülyen, öncül Gregoryen | Julian, proleptic Gregorian |
| sıvış (yılı) | skipped (fiscal) year |
| cevir, dosya, toplu, bul, tablo | convert, file, batch, find, table |
| sonuc, durum, aday(lar), uyari(lar), hata, kaynak | result, status, candidate(s), warning(s), error, source |
| olasi_bas, olasi_son, aralik | start / end of the possible range, range |
| gun_adi, takvim, sutun, sayfa | weekday, calendar, column, sheet |
| belgesel_dogrulama: dogrulanmadi | documentary verification: not verified |
| kural, aritmetik, model, belirsiz, profil-disi, cozulemedi, gecersiz | rule, arithmetical, model, uncertain, outside profile, unresolved, invalid |
