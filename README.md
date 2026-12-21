# osmanli-tarih

[![Testler](https://github.com/kcdilber-spec/osmanli-tarih/actions/workflows/test.yml/badge.svg)](https://github.com/kcdilber-spec/osmanli-tarih/actions/workflows/test.yml)
[![Lisans: MIT](https://img.shields.io/badge/lisans-MIT-blue.svg)](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/LICENSE)

Osmanlı dönemi **Hicrî**, **Rumî** ve **Malî** tarihlerini **Miladî** takvime ve
birbirine çeviren, bağımlılığı olmayan küçük bir Python paketi.

*English summary: [below](#english).*

## Neden?

Yaygın Hicrî paketler çoğunlukla yalnız 1924 sonrasını (Ümmü'l-Kurâ takvimi)
kapsıyor ve Rumî ile Malî takvimleri hiç tanımıyor. Arşivle çalışan tarihçi,
edebiyatçı ve kütüphaneciler için Osmanlı dönemini kapsayan, kaynaklarını ve
belirsizliklerini açıkça yazan bir araç gerekiyor.

## Desteklenen takvimler

| Takvim | Kapsam | Yöntem |
|---|---|---|
| Hicrî | 1 Muharrem 1'den itibaren | Aritmetik (tablo) takvim; gerçek tarih ±1-2 gün sapabilir |
| Rumî | 1 Mart 1256 - 31 Kânûn-ı Evvel 1341 (13 Mart 1840 - 31 Aralık 1925) | Jülyen günler, Mart yılbaşı, 1917 düzeltmesi |
| Malî | 1 Mart 1088 - 1255 (1677-1840) | Jülyen günler, Hicrî yıl numarası, sıvış yılları |

1256 ve sonrasında Malî takvim Rumî takvimle aynıdır.

## Kurulum

Python 3.10 veya üstü gerekir. Paketin başka bağımlılığı yoktur.

```bash
pip install osmanli-tarih
```

PyPI'da yayımlanana kadar kaynaktan kurulabilir:

```bash
git clone https://github.com/kcdilber-spec/osmanli-tarih
cd osmanli-tarih
pip install .
```

## Kullanım

```python
from datetime import date
import osmanli_tarih as ot

ot.hicri_to_miladi(1300, "Rebîülevvel", 12)    # date(1883, 1, 21)
ot.rumi_to_miladi(1332, "Şubat", 15)           # date(1917, 2, 28)
ot.metinden_cevir("1 Mart 1256", "rumi")       # date(1840, 3, 13)
str(ot.miladi_to_rumi(date(1917, 3, 1)))       # "1 Mart 1333"
str(ot.miladi_to_hicri(date(1876, 8, 31)))     # "10 Şâban 1293"

# 1840 öncesi Malî takvim (1677-1840):
ot.mali_to_miladi(1200, "Mart", 1)             # date(1786, 3, 12)
str(ot.miladi_to_mali(date(1800, 6, 1)))       # "20 Mayıs 1214"

# Hicrî tarihin olası aralığı ve belgedeki gün adına göre daraltma:
ot.olasi_aralik(1293, "Zilhicce", 7)           # (date(1876, 12, 22), date(1876, 12, 26))
ot.hafta_gunuyle_esle(1300, "Rebîülevvel", 12, "Cuma")   # [date(1883, 1, 19)]

# Devlet Arşivleri katalog biçimi ve kısaltmaları (M, S, Ra, R, Ca, C, B, Ş, N, L, Za, Z):
ot.metinden_cevir("29/Za/1306", "hicri")
ot.metinden_cevir("fî 12 Rebîülevvel sene 1300", "hicri")

# Bir belge metnindeki bütün tarih ifadelerini bul ve çevir:
for b in ot.tarihleri_bul("... fî 12 Rebîülevvel sene 1300 ... 15 Şubat 1332 ..."):
    print(b.metin, b.takvim, b.miladi, b.hata)
```

Ay adları yazım farklarına dayanıklıdır: `Rebiülevvel`, `rebiulevvel`, `3`;
`Teşrin-i Evvel`, `tesrinievvel`, `Ekim` aynı ayı verir.

### Komut satırı

```bash
osmanli-tarih hicri "12 Rebîülevvel 1300" --gun Cuma
osmanli-tarih rumi "15 Şubat 1332"
osmanli-tarih mali "1 Mart 1200"               # sıvışa yakın yıllarda uyarı da verir
osmanli-tarih miladi 1917-03-01
osmanli-tarih hicri 29/Za/1306
osmanli-tarih bul belge.txt                    # metindeki tarihleri listeler
osmanli-tarih toplu katalog.csv --sutun tarih --takvim hicri -o sonuc.csv
osmanli-tarih tablo --bas 1200 --son 1342 -o muharrem.csv
```

**Toplu çeviri:** CSV'deki bütün sütunlar korunur; sona `miladi`, `gun_adi`,
`olasi_bas`, `olasi_son` ve `hata` sütunları eklenir. Ayırıcı (`,` `;` sekme)
kendiliğinden tanınır. Çevrilemeyen satırlar silinmez, nedeni `hata` sütununa yazılır.

**Karşılaştırma tablosu:** `veri/muharrem_1_1500.csv` her Hicrî yılın 1 Muharrem'ini
Miladî ve Jülyen tarih, haftanın günü ve artık yıl bilgisiyle verir. Basılı çevirme
tablolarıyla satır satır karşılaştırmak için hazırlanmıştır.

## Doğrulama

Paket üç yoldan sınanır:

1. **Birim testleri** (`tests/`): bilinen dönüm noktaları, gidiş-dönüş çevirileri,
   geçersiz tarihler, sıvış yılları.
2. **Kaynaklı tarihler** (`veri/dogrulama.csv`, `tests/test_dogrulama.py`): yayımlanmış
   kaynaklarda karşılığı verilmiş tarihler. Rumî ve Malî tarihler tam tutmalıdır;
   Hicrî tarihlerde kaynaktaki gün, paketin verdiği olası aralıkta kalmalıdır.
3. **Çapraz denetim** (`dev/capraz_kontrol.py`): 1700-1950 arasındaki her gün için
   bağımsız [convertdate](https://pypi.org/project/convertdate/) kütüphanesiyle
   karşılaştırma (91.675 gün, uyuşmazlık 0).

Testler her değişiklikte GitHub Actions'ta Python 3.10-3.14 ile çalışır.

| Olay | Kaynaktaki tarih | Kaynağa göre Miladî | Paketin sonucu | Fark (gün) |
|---|---|---|---|---|
| Takvîm-i Vekāyi ilk sayısı | 25 Cemâziyelevvel 1247 (Hicrî) | 01.11.1831 | 01.11.1831 | 0 |
| Rumî takvimin başlangıcı | 1 Mart 1256 (Rumî) | 13.03.1840 | 13.03.1840 | 0 |
| Rumî takvimin başlangıcı | 9 Muharrem 1256 (Hicrî) | 13.03.1840 | 13.03.1840 | 0 |
| 1288 sıvışı | 1 Mart 1288 (Malî) | 13.03.1872 | 13.03.1872 | 0 |
| 1288 sıvışı | 3 Muharrem 1289 (Hicrî) | 13.03.1872 | 13.03.1872 | 0 |
| Kānûn-ı Esâsî'nin ilanı | 11 Kânûn-ı Evvel 1292 (Rumî) | 23.12.1876 | 23.12.1876 | 0 |
| Kānûn-ı Esâsî'nin ilanı | 7 Zilhicce 1293 (Hicrî) | 23.12.1876 | 24.12.1876 | +1 |
| Gazete künyesi | 7 Nisan 1327 (Rumî) | 20.04.1911 | 20.04.1911 | 0 |
| Gazete künyesi | 21 Rebîülâhir 1329 (Hicrî) | 20.04.1911 | 21.04.1911 | +1 |
| 1917 düzeltmesinden önceki son gün | 15 Şubat 1332 (Rumî) | 28.02.1917 | 28.02.1917 | 0 |
| 1917 düzeltmesinden sonraki ilk gün | 1 Mart 1333 (Rumî) | 01.03.1917 | 01.03.1917 | 0 |
| 1334 yılının ilk günü | 1 Kânûn-ı Sânî 1334 (Rumî) | 01.01.1918 | 01.01.1918 | 0 |
| 364 sayılı Kanun (Cumhuriyetin ilanı) | 29 Teşrîn-i Evvel 1339 (Rumî) | 29.10.1923 | 29.10.1923 | 0 |

Her satırın kaynağı `veri/dogrulama.csv` dosyasındadır. Tablo
`PYTHONPATH=src python dev/dogrulama_tablosu.py` ile yeniden üretilir. İki Hicrî
tarihteki bir günlük fark beklenen bir sonuçtur: aritmetik takvim ayın başını
hesapla bulur, Osmanlı belgelerinde ise ay hilalin görülmesiyle başlar.
Yeni kaynaklı tarih eklemek en değerli katkılardan biridir.

## Yöntem ve kaynaklar

**Hicrî:** Aritmetik (tablo) Hicrî takvim kullanılır: 30 yıllık döngüde 2, 5, 7,
10, 13, 16, 18, 21, 24, 26 ve 29. yıllar artıktır; 1 Muharrem 1 = Jülyen
16 Temmuz 622. Osmanlı belgelerindeki aylar hilalin gözlemiyle başladığı için
gerçek tarih **±1-2 gün** sapabilir. `olasi_aralik` bu aralığı, `hafta_gunuyle_esle`
belgedeki gün adına uyan adayları verir.

**Rumî, 1840-1925:**
- 1 Mart 1256 = 13 Mart 1840 ile başlar; günler Jülyen takvimidir, yıl Mart'ta başlar.
- Mart-Aralık: Jülyen yılı = Rumî yıl + 584; Kânûn-ı Sânî ve Şubat: + 585.
- 15 Şubat 1332'yi (28 Şubat 1917) 1 Mart 1333 izler; 16-29 Şubat 1332 yoktur.
- 1333 yılı Mart-Aralık on aydır; 1334 yılı 1 Ocak 1918'de başlar ve günler Miladî'dir.
- Takvim 31 Aralık 1925'te (31 Kânûn-ı Evvel 1341) sona erer.

**Malî, 1677-1840:**
- 4 Safer 1088 (8 Nisan 1677) fermanıyla başlar; paket ilk yıl olarak
  1 Mart 1088 = Jülyen 1 Mart 1677'yi alır. Günler ve aylar Jülyen takvimidir,
  yıl 1 Mart'ta başlar ve Şubat sonunda biter.
- Yıl numarası, 1 Mart'ın içinde bulunduğu Hicrî yılın numarasıdır. Hicrî yıl
  ~11 gün kısa olduğundan yaklaşık 33 yılda bir numara atlanır: **sıvış yılı**.
- Bu kurala göre sıvış yılları **1121, 1154, 1188, 1221, 1255**. Atlanan bir yıl
  girilirse hata verilir.
- 1872'de yıl 1289 yerine 1288 yazıldı (1 Mart 1288 = 3 Muharrem 1289) ve
  eşitleme bırakıldı. Bu yüzden 1256'dan itibaren Malî = Rumî'dir.

**Kaynaklar:**
- A. Necati Akgür, "Takvim", *TDV İslâm Ansiklopedisi*: Malî takvimin kuralı,
  başlangıcı, 1255 ve 1288 sıvışları.
- Özsaray (2019), *Hazine-i Evrak* I: 1 Mart 1256 = 9 Muharrem 1256 = 13 Mart 1840.
- Halil Sahillioğlu, "Sıvış Yılı Buhranları": alternatif sıvış listesi.
- Wikipedia, "Rumi calendar": Rumî kurallar ve 1917 düzeltmesi.
- T.C. Cumhurbaşkanlığı Devlet Arşivleri Başkanlığı katalog kısaltmaları.

## Bilinen belirsizlikler

- **Hicrî ±1-2 gün:** Aritmetik takvim gözleme dayalı ay başlarını tam veremez.
  Belgede haftanın günü yazıyorsa `hafta_gunuyle_esle` ile daraltın.
- **Sıvış listesi:** Halil Sahillioğlu sıvış yıllarını 1121, 1155, 1189, 1222, 1256
  olarak verir; kuralla hesaplanan 1154, 1188 ve 1221'den birer fazla. İki liste
  yalnızca 1742, 1775 ve 1807 yılbaşlarında ayrışır. Farkın nedeni (aritmetik Hicrî
  sapması, atlamanın uygulanma tarihi ya da etiketleme) belgelerle doğrulanmadı.
  Sahillioğlu'nun sırasını kullanmak için:
  `ot.mali_to_miladi(1154, 3, 1, sivis=mali.SAHILLIOGLU_SIVIS[:-1])`.
  Komşu yıllar için `mali.uyari(yil)` açıklama döndürür.
- **Yılbaşına yakın Muharrem:** 1709, 1774 ve 1807'de 1 Muharrem, 1 Mart'a 1-2 gün
  yakın olduğundan aritmetik Hicrî takvim Malî yıl numarasını kaydırabilir.
- **Rumî kuralların kaynağı:** Rumî kurallar şimdilik Wikipedia ve yukarıdaki
  kaynaklara dayanıyor; Faik Reşit Unat'ın *Hicrî Tarihleri Milâdî Tarihe Çevirme
  Kılavuzu* ile karşılaştırma henüz yapılmadı.
- **Henüz kapsanmayanlar:** Rumî tarihlerin Hicrî yıl numaralarıyla karıştırıldığı
  belgeler; Ümmü'l-Kurâ ya da gözleme dayalı Hicrî tablolar.

Uzman katkısına açığız: basılı bir tabloyla ya da belgeyle çelişen bir sonuç
görürseniz lütfen kaynağıyla birlikte bir konu (issue) açın.

## Geliştirme

```bash
PYTHONPATH=src python -m unittest discover -s tests
pip install convertdate && PYTHONPATH=src python dev/capraz_kontrol.py
PYTHONPATH=src python dev/dogrulama_tablosu.py
```

Değişiklikler [CHANGELOG.md](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/CHANGELOG.md) dosyasında tutulur.

## Atıf ve lisans

Bu paketi bir çalışmada kullanırsanız lütfen atıf yapın. Atıf bilgisi
[CITATION.cff](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/CITATION.cff) dosyasındadır; GitHub sayfasındaki "Cite this
repository" bağlantısı APA ve BibTeX biçimini verir.

Lisans: [MIT](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/LICENSE).

---

## English

**osmanli-tarih** converts Ottoman-era dates between the **Hijri**, **Rumi** and
fiscal **Mali** calendars and the Gregorian calendar. It is pure Python with no
dependencies and runs on Python 3.10+.

### Supported calendars

| Calendar | Range | Method |
|---|---|---|
| Hijri | from 1 Muharram 1 AH | Arithmetic (tabular) calendar; real documents may differ by ±1-2 days |
| Rumi | 1 Mart 1256 - 31 Kânûn-ı Evvel 1341 (13 March 1840 - 31 December 1925) | Julian days, year starts in March, 1917 reform |
| Mali | 1 Mart 1088 - 1255 (1677-1840) | Julian days, Hijri year number, skipped (*sıvış*) years |

### Install

```bash
pip install osmanli-tarih
```

Until it is on PyPI: `git clone https://github.com/kcdilber-spec/osmanli-tarih && pip install ./osmanli-tarih`.

### Examples

```python
from datetime import date
import osmanli_tarih as ot

ot.hicri_to_miladi(1300, "Rebîülevvel", 12)    # date(1883, 1, 21)
ot.rumi_to_miladi(1332, "Şubat", 15)           # date(1917, 2, 28)
ot.mali_to_miladi(1200, "Mart", 1)             # date(1786, 3, 12)
str(ot.miladi_to_rumi(date(1917, 3, 1)))       # "1 Mart 1333"
ot.olasi_aralik(1293, "Zilhicce", 7)           # possible range for a Hijri date
ot.metinden_cevir("29/Za/1306", "hicri")       # Ottoman State Archives catalogue format
ot.tarihleri_bul("fî 12 Rebîülevvel sene 1300")  # find all dates in a text
```

Command line: `osmanli-tarih hicri "12 Rebîülevvel 1300"`, `osmanli-tarih rumi "15 Şubat 1332"`,
`osmanli-tarih miladi 1917-03-01`, `osmanli-tarih toplu catalogue.csv --sutun tarih --takvim hicri`.

Function and month names are Turkish (`hicri` = Hijri, `rumi` = Rumi, `mali` = fiscal,
`miladi` = Gregorian). Month names accept common spelling variants and numbers.

### Validation

Unit tests, a table of dates with published equivalents (`veri/dogrulama.csv`,
see the table above) and a day-by-day cross-check against
[convertdate](https://pypi.org/project/convertdate/) for 1700-1950 run on every
change in GitHub Actions. Rumi and Mali dates in the table match exactly; Hijri
dates fall within the predicted ±2-day range (two are off by one day, as expected
for an arithmetic calendar).

### Known uncertainties

- Hijri dates are arithmetic; Ottoman months began with the sighting of the new
  moon, so real dates may differ by 1-2 days.
- The skipped Mali years follow A. N. Akgür (*TDV İslâm Ansiklopedisi*): 1121, 1154,
  1188, 1221, 1255. Halil Sahillioğlu gives 1155, 1189 and 1222 instead of the middle
  three; this is selectable with the `sivis=` parameter and is not yet resolved
  against archival documents.
- Rumi rules have not yet been checked against Faik Reşit Unat's conversion guide.

Corrections backed by a printed table or a dated document are very welcome.

### Citation and license

Please cite this software if you use it in research; see [CITATION.cff](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/CITATION.cff).
License: [MIT](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/LICENSE).
