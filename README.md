# osmanli-tarih

[![Testler](https://github.com/kcdilber-spec/osmanli-tarih/actions/workflows/test.yml/badge.svg)](https://github.com/kcdilber-spec/osmanli-tarih/actions/workflows/test.yml)
[![Lisans: MIT](https://img.shields.io/badge/lisans-MIT-blue.svg)](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/LICENSE)
[![PyPI](https://img.shields.io/pypi/v/osmanli-tarih.svg)](https://pypi.org/project/osmanli-tarih/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25515521.svg)](https://doi.org/10.5281/zenodo.25515521)

Osmanlı dönemi **Hicrî**, **Rumî** ve **Malî** tarihlerini **Miladî** takvime ve
birbirine çeviren, bağımlılığı olmayan küçük bir Python paketi. Denetlenebilir bir
**araştırma yazılımı prototipidir**: önerilen yapılandırılmış API'de
(`cevir_sonuc`, `metinden_sonuc`, `miladi_sonuc`; komut satırında `--json`)
sonuç, hangi modelle hesaplandığını, kaynağını, olası adayları ve uyarıları
birlikte verir. Tek model işlevleri (`hicri_to_miladi` vb.) yalnız tarihi döndürür.

- **Kurmadan denemek için:** [tarayıcıda çalışan deneme sayfası](https://kcdilber-spec.github.io/osmanli-tarih/)
  (tek tarih, metindeki tarihler ve CSV dosyası; veriler tarayıcıdan çıkmaz).
- **Bir katalog tablosunu çevirmek için:** `osmanli-tarih dosya katalog.xlsx`
  ([Dosya çevirme](#dosya-çevirme-csv-ve-excel)).

*English documentation: [README_EN.md](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/README_EN.md).*

## Ne yapar, ne yapmaz

- Rumî takvimi (1840-1925) resmî kurallarıyla çevirir.
- Hicrî tarihleri **tablo (aritmetik) takvimiyle** çevirir. Osmanlı belgelerindeki
  aylar hilalin gözlemiyle başladığı için gerçek tarih 1-2 gün farklı olabilir.
- 1840 öncesi Malî tarihleri **model** olarak çevirir. Malî yıl etiketleri
  (sıvış yılları) kaynaklar arasında tartışmalıdır; paket tek bir "doğru" liste
  seçmez, modellerin farkını gösterir.
- Bir sonucu belgeyle doğrulamaz. Arşiv belgesindeki tarihin karşılığı için
  sonuç, belgedeki haftanın günü ve başka tarihlerle birlikte değerlendirilmelidir.

## Benzer araçlar

Tarih çevirme ve toplu çevirme tek başına yeni değildir:

- Türk Tarih Kurumu'nun çevrimiçi *Tarih Çevirme Kılavuzu* ve Dijital Tarih
  Akademisi'nin çevirme aracı Hicrî, Rumî ve Miladî çeviri yapar.
- Till Grallert'in [xslt-calendar-conversion](https://github.com/tillgrallert/xslt-calendar-conversion)
  çalışması (2014'ten bu yana, XSLT) Hicrî, Jülyen/Rumî, Malî ve Kıptî takvimleri
  JDN yaklaşımıyla kapsar.
- [convertdate](https://pypi.org/project/convertdate/) Python'da Hicrî, Gregoryen ve
  Jülyen takvimleri kapsar; Rumî ve Malî rejimlerini kapsamaz.

Bu paketin katkısı: Türkçe odaklı, bağımlılıksız bir Python API ve komut satırı;
Malî sıvış belirsizliğinin açık modellenmesi; arşiv katalog kısaltmaları; metin
içinden tarih bulma; CSV toplu çeviri ve kaynaklı, yeniden üretilebilir bir
doğrulama tablosu.

## Takvimler ve modeller

| Takvim | Kapsam | Model kimliği | Sonuç türü |
|---|---|---|---|
| Hicrî | 1 Muharrem 1 - 2 Rebîülâhir 9666 (= 31.12.9999, Python `date` sınırı) | `hicri-tablo-II-sivil` | Aritmetik; gerçek tarih ±1-2 gün sapabilir |
| Rumî | 1 Mart 1256 - 31 Kânûn-ı Evvel 1341 (13.03.1840 - 31.12.1925) | `rumi-resmi-1840-1925` | Resmî takvim kuralı |
| Malî | 1 Mart 1088 - 1255 (1677-1840) | `mali-akgur-kural` (varsayılan) ve diğer profiller | Kuramsal model |

Paket 1256 ve sonrasında Malî tarihleri Rumî takvim kuralıyla çevirir. Bu, resmî
takvim tarihleri içindir; bütçe (malî) yılının ve belge türlerinin kendi kullanım
gelenekleri ayrıca değerlendirilmelidir.

## Kurulum

Python 3.10 veya üstü gerekir. Paketin başka bağımlılığı yoktur.

```bash
pip install osmanli-tarih
pip install "osmanli-tarih[excel]"   # Excel (.xlsx) dosyaları için openpyxl ile birlikte
```

Ya da kaynaktan:

```bash
git clone https://github.com/kcdilber-spec/osmanli-tarih
cd osmanli-tarih
pip install .
```

## Kullanım

### Önerilen: tek tip sonuç

```python
from datetime import date
import osmanli_tarih as ot

s = ot.cevir_sonuc("mali", 1155, "Mart", 1)
s.miladi       # date(1742, 3, 12)  (varsayılan modelin sonucu)
s.durum        # "belirsiz"
s.model        # "mali-akgur-kural"
s.uyarilar     # ("1155 yıl numarası şu modellerde hiç kullanılmaz (sıvış): mali-sahillioglu-hibrit", ...)

s = ot.cevir_sonuc("mali", 1154, "Mart", 1)
s.miladi, s.durum   # (None, "profil-disi"): varsayılan modelde 1154 yok
s.adaylar           # (Aday(date(1742, 3, 12), "mali-sahillioglu-hibrit"),)

s = ot.metinden_sonuc("4 Zilhicce 987", "hicri")
s.gosterim     # "1580-02-01 (öncül Gregoryen) = Jülyen 1580-01-22"
s.aralik       # (date(1580, 1, 30), date(1580, 2, 3))
s.sozluk()     # CSV için düz sözlük (iç içe alanlar JSON metni)
s.json_sozluk()   # iç içe, makine okunur sözlük

ot.cevir_sonuc("mali", 1255, "Mart", 1).durum    # "cozulemedi": hiçbir model 1255'i kullanmıyor
ot.cevir_sonuc("mali", 1255, "Mart", 32).durum   # "gecersiz": yapısal olarak olanaksız
ot.miladi_sonuc(date(1742, 3, 12))["mali"]       # ters yön: her modelin etiketi, durum, uyarılar
```

`Sonuc` alanları: `miladi`, `julyen`, `rejim`, `gosterim`, `durum`, `model`,
`model_turu`, `model_parametreleri` (Malî'de sıvış listesi ve SHA-256 özeti),
`adaylar` (her aday için model kimlikleri ve liste özetleri), `aday_durumu`,
`aralik`, `uyarilar`, `kaynak`, `tarih_turu`, `belgesel_dogrulama`, `hata`. CSV
ve `--json` çıktısı bu alanların hepsini ve paket sürümünü taşır.

| `durum` | Anlamı |
|---|---|
| `kural` | Resmî takvim kuralı (Rumî 1840-1925) |
| `aritmetik` | Hicrî tablo takvimi; gerçek gün `aralik` içinde aranmalı |
| `model` | 1840 öncesi Malî; bütün modeller aynı günü veriyor, ama belgeyle doğrulanmadı |
| `belirsiz` | Modeller farklı gün veriyor, bazı modellerde yıl yok ya da kaynaklar tartışmalı |
| `profil-disi` | Seçilen model bu tarihi tanımıyor, başka bir model ya da okuma tanıyor; `adaylar` dolu |
| `cozulemedi` | Yapısal olarak geçerli, ama hiçbir model bir gün vermiyor ve kaynaklar çelişiyor (Malî 1255); `adaylar` boş |
| `gecersiz` | Yapısal olarak olanaksız (ör. 0. ay, 32 Mart, 31 Şubat) ya da çözümlenemeyen girdi |

`aday_durumu` boş aday listesinin nedenini söyler: `var`, `tek-sonuc` (modeller
aynı günde birleşiyor), `uygulanmaz` (Rumî kural ve Hicrî aritmetik sonuçta aday
listesi kullanılmaz), `yok-hicbir-model`, `yok-gecersiz`.

Malî tarihlerde önce ay ve gün modelden bağımsız denetlenir, sonra modellerin
kapsamına bakılır. Özel bir profil (`MaliProfil`) paketin ayrılmış kimliklerinden
birini farklı bir listeyle taşıyamaz; `sivis=` ile verilen listeler
`mali-ozel-<özet>` kimliğini alır.

`cevir_sonuc` ve `metinden_sonuc` tarih hatalarında istisna fırlatmaz; sorunu
`durum` ve `hata` alanlarında döndürür.

### Dosya çevirme (CSV ve Excel)

Bir katalog ya da veri tablosundaki tarih sütununu tek komutla çevirmek için:

```bash
osmanli-tarih dosya katalog.xlsx                 # sonuç: katalog-cevrilmis.xlsx
osmanli-tarih dosya katalog.csv                  # sonuç: katalog-cevrilmis.csv
osmanli-tarih dosya katalog.xlsx --sutun "Belge Tarihi" --takvim hicri -o sonuc.csv
```

- **Tarih sütunu** verilmezse adı `tarih` ya da `date` olan (ya da adında bunlar
  geçen) sütun, o da yoksa değerlerinin çoğu tarih olarak okunan sütun seçilir.
  Karar verilemezse komut durur ve `--sutun` ister.
- **Takvim** verilmezse (`--takvim otomatik`) her hücrenin takvimi ay adından
  bulunur: Hicrî ay adı ya da katalog kısaltması (`29/Za/1306`) Hicrî; Jülyen ay
  adı ve 1256 ve sonrası yıl Rumî; 1256 öncesi yıl Malî **varsayılır**, uyarı
  yazılır ve sonuç `belirsiz` olur. Ay adı olmayan hücrelerde (`12/3/1300`)
  takvim seçilemez; satır `gecersiz` olur ve `--takvim hicri` gibi açıkça
  verilmesi gerekir.
- **Eklenen sütunlar:** `takvim`, `miladi`, `julyen`, `gun_adi`, `olasi_bas`,
  `olasi_son`, `durum`, `model`, `adaylar`, `uyari`, `hata`,
  `belgesel_dogrulama`, `paket_surumu`. `--tum-sutunlar` `toplu` komutunun bütün
  kaynak sütunlarını ekler. Girdideki sütunlar ve değerler olduğu gibi kalır.
- **Excel:** ilk sayfa okunur (`--sayfa` ile başka bir sayfa). Çıktının ikinci
  sayfası (`aciklama`) durum değerlerini ve sınırları açıklar. Bütün hücreler
  metin olarak yazılır, formül olarak yorumlanmaz. Excel desteği için
  `pip install "osmanli-tarih[excel]"` gerekir; paketin kendisi yine
  bağımlılıksızdır.
- **CSV:** ayırıcı (virgül, noktalı virgül, sekme) kendiliğinden bulunur ve
  çıktıda korunur. Çıktı Excel'in Türkçe harfleri doğru açması için UTF-8 BOM ile
  yazılır ve `=`, `+`, `-`, `@` ile başlayan hücrelerin başına `'` konur
  (`--ham` ile kapatılır).
- Girdi dosyasına dokunulmaz. Çıkış kodları `toplu` ile aynıdır (`--kati` dahil).

Tek bir tarihin takvimini ay adından bulmak için `osmanli-tarih cevir "fî 12
Rebîülevvel sene 1300"`. Python'da aynı işler `ot.dosya_cevir("katalog.xlsx")`,
`ot.hucre_cevir("15 Şubat 1332")` ve `ot.otomatik_sonuc(...)` ile yapılır.

Bütün seçenekleri açıkça isteyen eski `toplu` komutu (aşağıda) değişmeden durur.

### Deneme sayfası

[kcdilber-spec.github.io/osmanli-tarih](https://kcdilber-spec.github.io/osmanli-tarih/)
paketi kurmadan dener: tek tarih, metindeki tarihler ve CSV dosyası çevirisi.
Sayfa Python'u tarayıcıda çalıştırır (Pyodide, jsDelivr'den) ve paketin
PyPI'daki son sürümünü yükler; hesap paketin kendisiyle yapılır, yazılan tarih ve
seçilen dosya bir sunucuya gönderilmez. Sayfanın kaynağı `docs/` klasöründedir.

### Tek model işlevleri

```python
from datetime import date

ot.hicri_to_miladi(1300, "Rebîülevvel", 12)    # date(1883, 1, 21)
ot.rumi_to_miladi(1332, "Şubat", 15)           # date(1917, 2, 28)
str(ot.miladi_to_rumi(date(1917, 3, 1)))       # "1 Mart 1333"
ot.mali_to_miladi(1200, "Mart", 1)             # date(1786, 3, 12), varsayılan model
ot.mali_to_miladi(1154, 3, 1, profil="mali-sahillioglu-hibrit")   # date(1742, 3, 12)
ot.miladi_to_mali_adaylari(date(1742, 3, 12))  # her modelin Malî etiketi
ot.donustur("rumi", 1333, "Mart", 1, "hicri")  # Tarih: 7 Cemâziyelevvel 1335
ot.olasi_aralik(1293, "Zilhicce", 7)           # (date(1876, 12, 22), date(1876, 12, 26))
ot.hafta_gunuyle_esle(1300, "Rebîülevvel", 12, "Cuma")   # [date(1883, 1, 19)]
```

Bu işlevler tek bir modelin sonucunu döndürür ve geçersiz girdide `GecersizTarih`
fırlatır. Miladî sonuçlar `datetime.date`'tir; 15 Ekim 1582 öncesi için bu
**öncül (proleptik) Gregoryen** tarihtir. Jülyen karşılık için `Sonuc.julyen`
ya da `Sonuc.gosterim` kullanın.

Ay adları yazım farklarına dayanıklıdır: `Rebiülevvel`, `rebiulevvel`, `3`;
`Teşrin-i Evvel`, `tesrinievvel`, `Ekim` aynı ayı verir. Devlet Arşivleri katalog
kısaltmaları (M, S, Ra, R, Ca, C, B, Ş, N, L, Za, Z) ve `29/Za/1306` biçimi tanınır.

### Metinden tarih bulma

```python
for b in ot.tarihleri_bul("... fî 12 Rebîülevvel sene 1300 ... 1 Mart 1155 ..."):
    print(b.metin, b.takvim, b.miladi, b.durum, b.uyarilar)
```

Sınırlar:

- Takvim yalnız **ay adından** çıkarılır, belge bağlamı okunmaz. Jülyen ay adı ve
  1256 öncesi yıl Malî sayılır; bu varsayım uyarı olarak yazılır ve sonuç
  `belirsiz` olur.
- Yıl 3-4 basamaklı olmalıdır: Hicrî ay adlarıyla 100-1500; Jülyen ay adlarıyla en
  çok 1341, daha büyük yıllar Miladî sayılıp atlanır. 99 ya da 1501 gibi kapsam
  dışı yıllar bulgu olarak dönmez.
- Gün 1-3 basamaklı okunur; 0, 40 ya da 100 gibi geçersiz günler atlanmaz,
  `gecersiz` bulgu olarak döner. Dört ve daha çok basamaklı "gün" aranmaz.
- Katalog kısaltmaları "/" ya da "." ile ayrıldığında büyük-küçük harf
  duyarsızdır (`29/za/1306`, `29/ZA/1306`); boşlukla ayrıldığında yalnız
  katalogdaki yazım (`29 Za 1306`) tanınır.
- Ay adından sonra en çok iki sözcük daha okunur; "sene" dışındakiler uyarıyla
  `belirsiz` olur. Daha uzun bozuk ifadeler hiç bulunmaz.
- Modern ay adları (Ocak, Ekim, Kasım, Aralık) uyarıyla işaretlenir.

### Komut satırı

```bash
osmanli-tarih cevir "fî 12 Rebîülevvel sene 1300"   # takvim ay adından bulunur
osmanli-tarih hicri "12 Rebîülevvel 1300" --gun Cuma
osmanli-tarih rumi "15 Şubat 1332"
osmanli-tarih mali "1 Mart 1155"               # durum, model, adaylar, uyarılar
osmanli-tarih mali "1 Mart 1154" --profil mali-sahillioglu-hibrit
osmanli-tarih miladi 1742-03-12                # Hicrî, Rumî, Malî (bütün modeller), Jülyen
osmanli-tarih mali "1 Mart 1155" --json        # makine okunur sonuç (miladi ve bul da --json alır)
osmanli-tarih profiller                        # Malî modelleri ve kaynakları
osmanli-tarih bul belge.txt                    # metin, takvim, sonuç, durum, model, adaylar, uyarılar
osmanli-tarih dosya katalog.xlsx               # bkz. "Dosya çevirme"
osmanli-tarih toplu katalog.csv --sutun tarih --takvim hicri -o sonuc.csv \
    --reddedilen bozuk.csv --kati
osmanli-tarih tablo --bas 1200 --son 1342 -o muharrem.csv
```

**Toplu çeviri:** Başlıkla aynı sayıda alanı olan satırlarda bütün sütunlar ve
değerler korunur; sona sonuç sütunları (`miladi`, `julyen`, `gun_adi`,
`olasi_bas`, `olasi_son`, `durum`, `model`, `adaylar`, `uyari`, `hata`) ve kaynak
sütunları (`rejim`, `model_turu`, `model_parametreleri`, `aday_durumu`,
`adaylar_json`, `kaynak`, `tarih_turu`, `belgesel_dogrulama`, `paket_surumu`,
`ham_alanlar`) eklenir. Bu adlardan biri girdide zaten varsa iş reddedilir;
`--onek ot_` ile eklenen sütunlara ön ek verilir. Yinelenen başlık reddedilir.

Başlıktan fazla ya da eksik alanı olan satır çevrilmez ve silinmez: ana çıktıda
`gecersiz` olur ve bütün ham alanları `ham_alanlar` sütununda JSON listesi olarak
(alan sınırları ve eksik alan sayısı korunarak) durur. `--reddedilen bozuk.csv`
bu satırları ayrıca olduğu gibi yazar.

Çıkış kodu: geçersiz ya da bozuk satır varsa 1; `--kati` ile belirsiz, profil dışı
ya da çözülemeyen satır varsa da 1; kullanım ya da dosya hatasında 2.

Çıktıyı elektronik tabloda açacaksanız `--tablo-guvenli` kullanın: `=`, `+`, `-`,
`@` (tam genişlik biçimleri dahil) ya da sekme/satır başıyla başlayan hücrelerin
başına `'` konur; bu kip ham değeri değiştirir, ham çıktı ayrı kalır. Çıktı önce
geçici dosyaya yazılır; çıktı girdiyle aynı dosyaysa iş reddedilir ve hata olursa
eski çıktı değişmez.

**Karşılaştırma tablosu:** `veri/muharrem_1_1500.csv` her Hicrî yılın 1 Muharrem'ini
öncül Gregoryen ve Jülyen tarih, haftanın günü ve artık yıl bilgisiyle verir.
Basılı çevirme tablolarıyla satır satır karşılaştırmak içindir; bağımsız bir
tarihî altın veri seti değildir.

## Malî takvim ve sıvış yılları

Kaynaklarda bulunanlar:

- 4 Safer 1088 (8 Nisan 1677) tarihli fermanla başlar (Akgür). Paket ilk yıl
  olarak 1 Mart 1088 = Jülyen 1 Mart 1677'yi alır; bu bir varsayımdır.
- Yıl Jülyen 1 Mart'ta başlar; yıl numarası, 1 Mart'ın içinde bulunduğu Hicrî
  yılın numarasıdır (Akgür). Bu kurala göre yaklaşık 33 yılda bir Hicrî yıl
  numarası atlanır: **sıvış yılı**.
- 1 Mart 1256 = 9 Muharrem 1256 = 13 Mart 1840 (Akgür; Özsaray 2019).
- 1 Mart 1288 = 3 Muharrem 1289 = 13 Mart 1872: eşitleme bırakıldı (Akgür).

Kaynaklar arasındaki gerilim, **çözülmedi**:

- Kural tablo Hicrî takvimiyle uygulanınca sıvış yılları 1121, 1154, 1188, 1221
  ve 1255 çıkar. Akgür 1255'i sıvış yılı olarak anar.
- Halil Sahillioğlu ("Sıvış Yılı Buhranları", 1967-68, s. 102) 33 yıllık döngüden
  1155 (1742), 1189 (1775), 1222 (1807) ve 1256 (1840) yıllarını verir; bu yıllar
  için düşme kararı belgesi göstermez. Aynı makalenin s. 83'ünde 1255 ve 1288'in
  fiilen düşülmediği yazılıdır. Makalede aktarılan 1152 (1740) tarihli bir belge
  1154'te tedahül beklendiğini söyler.
- Osmanlı ay başları gözleme dayandığından tablo takvimiyle 1-2 gün fark olabilir.
  1 Mart'ın 1 Muharrem'e 2 günden yakın düştüğü 1709, 1774 ve 1807'de kuralın
  sonucu bu farka duyarlıdır.

Paketin Malî modelleri (`osmanli-tarih profiller`):

| Profil | Tür | Sıvış yılları | Not |
|---|---|---|---|
| `mali-akgur-kural` (varsayılan) | kuramsal | 1121, 1154, 1188, 1221, 1255 | Akgür'ün kuralı, tablo Hicrî takvimiyle |
| `mali-sahillioglu-hibrit` | model | 1121, 1155, 1189, 1222, 1255 | Sahillioğlu'nun 1742/1775/1807 yılları; onun 1256'sı yerine 1255 düşürülür. **Tarihçi tarafından doğrulanmış kronoloji değildir.** |
| `mali-akgur-kural/ay-basi-erken-1g`, `...-erken-2g` | model | 1120, ...; 1120, 1154, 1187, ... | Duyarlılık: ay başları tablodan 1-2 gün erken |

`cevir_sonuc("mali", ...)` bütün bu modelleri birlikte hesaplar: günler farklıysa
ya da bir modelde yıl numarası yoksa sonuç `belirsiz` ya da `profil-disi` olur.
1839-1840 geçişi her zaman işaretlenir: 1254 `belirsiz`, 1255 `cozulemedi`
(hiçbir model 1255'i kullanmıyor, ama Sahillioğlu s. 83 bu yılın fiilen
düşülmediğini yazıyor). 1088-1255 arasındaki 168 Malî yıl numarasından
157'sinde modeller aynı günü verir (`model`); 6 yıl `belirsiz`, 4 yıl varsayılan
modelde `profil-disi`, 1 yıl `cozulemedi` çıkar. Bu dağılım yalnız seçilen
modellerin birbiriyle uyuştuğunu gösterir; tarihî doğruluk oranı değildir.

Duyarlılık profilleri sabit 1-2 günlük erken kaymaları sınar; ay ay değişen
gerçek gözlem farklarını tüketmez, bir olasılık dağılımı ya da güven aralığı
değildir. `osmanli-tarih profiller` bütün profilleri sıvış listeleri ve
SHA-256 özetleriyle listeler.

## Doğrulama

1. **Birim ve regresyon testleri** (`tests/`): dönüm noktaları, geçişlerde önceki
   ve sonraki gün (1709, 1742, 1775, 1807, 1839/1840, 1872, 1917, 1918, 1926),
   gidiş-dönüş, geçersiz girdiler. `tests/test_regresyon_1.py` ve
   `tests/test_regresyon_2.py`, iki kod incelemesinde (21.12.2026) bulunan
   karşı örnekleri beklenen durum ve alanlarıyla içerir.
2. **Kaynaklı tarihler** (`veri/dogrulama.csv`): yayımlanmış kaynaklarda karşılığı
   verilen 26 tarih; her satırda eser, sayfa, belge numarası, URL/DOI, tarih
   rejimi (Gregoryen/Jülyen), transkripsiyon ve kaynak türü (birincil/ikincil).
   Rumî ve Malî satırlar tam tutmalı, Hicrî satırlarda kaynaktaki gün olası
   aralıkta kalmalıdır.
3. **Çapraz denetim** (`dev/capraz_kontrol.py`, `requirements-dev.txt`):
   1700-1950 arasındaki her gün için sabitlenmiş convertdate sürümüyle
   karşılaştırma (91.675 gün, uyuşmazlık 0; geliştiricinin koşusu ve GitHub
   Actions'taki her değişiklik koşusu, bağımsız olarak yeniden üretilmedi). Bu, Hicrî tablo modelinin ve Rumî
   Jülyen gün karşılığının uygulanışını doğrular; tarihî gözlem takvimini ya da
   Rumî/Malî **yıl etiketlerini** doğrulamaz.

4. **Kaynaklı Malî yıl etiketleri** (`veri/mali_yil_etiketleri.csv`,
   `tests/test_mali_yil_etiketleri.py`): 1088-1256 arasında 13 Malî yıl için
   yılbaşının hangi Jülyen yılına düştüğü ya da yılın atlandığı. Satırlar bir
   karşılaştırma formundan alındı; her kaynak ayrıca açılıp denetlendi. 7 satır doğrulandı, 1 satır kısmen doğrulandı ve bu 8
   satır varsayılan modelle uyuşuyor. 4 satırda kaynaklar çelişiyor (1154/1155,
   1189, 1255) ve paket bu yılları zaten `belirsiz`, `profil-disi` ya da
   `cozulemedi` işaretliyor; 1 satır doğrulanamadı. **Bu bir tarihçi denetimi
   değildir.**

Gidiş-dönüş testleri kendi içinde tutarlılığı gösterir, tarihsel doğruluğu
kanıtlamaz. 1840 öncesi Malî dönem için tabloda tek bir gün eşleşmesi var
(1 Mart 1254 = 13 Mart 1839, darphane defterine atıfla); öteki kanıtlar yıl
düzeyindedir.

| Olay | Kaynaktaki tarih | Kaynağa göre Miladî | Paketin sonucu | Fark (gün) | Kaynak türü |
|---|---|---|---|---|---|
| 4 Safer 1088 tarihli Malî takvim fermanı | 4 Safer 1088 (Hicrî) | 08.04.1677 | 08.04.1677 | 0 | ikincil |
| Takvîm-i Vekāyi ilk sayısı | 25 Cemâziyelevvel 1247 (Hicrî) | 01.11.1831 | 01.11.1831 | 0 | ikincil |
| Rumî takvimin başlangıcı (1 Mart 1256) | 1 Mart 1256 (Rumî) | 13.03.1840 | 13.03.1840 | 0 | ikincil |
| Rumî takvimin başlangıcı (9 Muharrem 1256) | 9 Muharrem 1256 (Hicrî) | 13.03.1840 | 13.03.1840 | 0 | ikincil |
| 1 Mart 1257 = 19 Muharrem 1257 | 19 Muharrem 1257 (Hicrî) | 13.03.1841 | 13.03.1841 | 0 | ikincil |
| 1 Mart 1258 = 30 Muharrem 1258 | 30 Muharrem 1258 (Hicrî) | 13.03.1842 | 13.03.1842 | 0 | ikincil |
| 1288 sıvışı (1 Mart 1288) | 1 Mart 1288 (Malî) | 13.03.1872 | 13.03.1872 | 0 | ikincil |
| 1288 sıvışı (3 Muharrem 1289) | 3 Muharrem 1289 (Hicrî) | 13.03.1872 | 13.03.1872 | 0 | ikincil |
| Kānûn-ı Esâsî'nin ilanı (Rumî) | 11 Kânûn-ı Evvel 1292 (Rumî) | 23.12.1876 | 23.12.1876 | 0 | birincil (çeviri) |
| Kānûn-ı Esâsî'nin ilanı (Hicrî) | 7 Zilhicce 1293 (Hicrî) | 23.12.1876 | 24.12.1876 | +1 | birincil (çeviri) |
| Gazete künyesi (Rumî) | 7 Nisan 1327 (Rumî) | 20.04.1911 | 20.04.1911 | 0 | ikincil (görsel) |
| Gazete künyesi (Hicrî) | 21 Rebîülâhir 1329 (Hicrî) | 20.04.1911 | 21.04.1911 | +1 | ikincil (görsel) |
| 1917 düzeltmesinden önceki son gün | 15 Şubat 1332 (Rumî) | 28.02.1917 | 28.02.1917 | 0 | ikincil |
| 1917 düzeltmesinden sonraki ilk gün | 1 Mart 1333 (Rumî) | 01.03.1917 | 01.03.1917 | 0 | ikincil |
| 1334 yılının ilk günü | 1 Kânûn-ı Sânî 1334 (Rumî) | 01.01.1918 | 01.01.1918 | 0 | ikincil |
| 364 sayılı Kanun (Cumhuriyetin ilanı) | 29 Teşrîn-i Evvel 1339 (Rumî) | 29.10.1923 | 29.10.1923 | 0 | ikincil |
| 698 sayılı Kanun'un kabulü (Rumî) | 26 Kânûn-ı Evvel 1341 (Rumî) | 26.12.1925 | 26.12.1925 | 0 | birincil |
| 698 sayılı Kanun'un kabulü (Hicrî) | 9 Cemâziyelâhir 1344 (Hicrî) | 26.12.1925 | 25.12.1925 | -1 | birincil |
| 698 sayılı Kanun, madde 2: Rumî takvimin son günü | 31 Kânûn-ı Evvel 1341 (Rumî) | 31.12.1925 | 31.12.1925 | 0 | birincil |
| 1 Muharrem 1100 | 1 Muharrem 1100 (Hicrî) | 26.10.1688 | 26.10.1688 | 0 | birincil (arşiv) atıflı ikincil |
| 1 Mart 1254 (Darphane defteri) | 1 Mart 1254 (Malî) | 13.03.1839 | 13.03.1839 | 0 | birincil (arşiv) atıflı ikincil |
| 1 Muharrem 1255 | 1 Muharrem 1255 (Hicrî) | 17.03.1839 | 17.03.1839 | 0 | ikincil |
| Kānûn-ı Esâsî'nin ilanı (BOA atfı) | 7 Zilhicce 1293 (Hicrî) | 23.12.1876 | 24.12.1876 | +1 | birincil (arşiv) atıflı ikincil |
| Safer 1300'ün son günü | 29 Safer 1300 (Hicrî) | 09.01.1883 | 09.01.1883 | 0 | birincil (arşiv) atıflı ikincil |
| 1 Rebîülevvel 1300 (Mecmûa-i Fünûn) | 1 Rebîülevvel 1300 (Hicrî) | 10.01.1883 | 10.01.1883 | 0 | birincil (süreli yayın) atıflı ikincil |
| TTK kılavuzu örneği (haftanın günüyle) | 4 Zilhicce 987 (Hicrî) | 31.01.1580 | 01.02.1580 | +1 | ikincil (resmî kurum kılavuzu) |

Tablo `PYTHONPATH=src python dev/dogrulama_tablosu.py` ile yeniden üretilir.
Hicrî satırlardaki bir günlük farklar beklenen sonuçtur: tablo takvimi ayın başını
hesapla bulur, belgelerde ise ay hilalin görülmesiyle başlar.

## Yöntem ve kaynaklar

**Hicrî:** 30 yıllık döngüde 2, 5, 7, 10, 13, 16, 18, 21, 24, 26 ve 29. yıllar
artıktır; 1 Muharrem 1 = Jülyen 16 Temmuz 622 Cuma. Van Gent'in sınıflandırmasında
bu "Tip II, sivil başlangıç" tablo takvimidir; Tip I ve Perşembe başlangıçlı
varyantlar başka sonuç verir. ±2 gün bir çalışma toleransıdır; istatistiksel güven
aralığı ya da garanti değildir. Tablo profilinde 29 çeken bir ayın 30. günü
reddedilmez: `profil-disi` döner ve "29. günün ertesi" adayı verilir; 31. gün
gibi olanaksız girdiler `gecersiz` döner.

**Rumî, 1840-1925:**
- 1 Mart 1256 = 13 Mart 1840 ile başlar; günler Jülyen takvimidir, yıl Mart'ta başlar.
- Mart-Aralık: Jülyen yılı = Rumî yıl + 584; Kânûn-ı Sânî ve Şubat: + 585.
- 1917 düzenlemesi: 15 Şubat 1332'yi (28 Şubat 1917) 1 Mart 1333 izler.
  16-28 Şubat 1332 (13 gün) atlandı; Jülyen 1917 artık yıl olmadığından 29 Şubat
  1332 zaten yoktur.
- 1333 yılı Mart-Aralık on aydır; 1334 yılı 1 Ocak 1918'de başlar ve günler Miladî'dir.
- 698 sayılı Kanun (md. 2): 31 Kânûn-ı Evvel 1341'i 1 Kânûn-ı Sânî 1926 izler.

Bu kurallar **resmî takvim tarihleri** içindir. Bütçe (malî) yılı ve belge
türlerine göre farklı kullanım gelenekleri ayrıca değerlendirilmelidir.

**Kaynaklar:**
- A. Necati Akgür, "Takvim", *TDV İslâm Ansiklopedisi* 39, ss. 487-490: Malî
  takvimin kuralı, başlangıcı, 1255 ve 1288 sıvışları, 1256-1258 yılbaşları.
- Halil Sahillioğlu, "Sıvış Yılı Buhranları", *İÜ İktisat Fakültesi Mecmuası* 27
  (1967-68), ss. 75-111 (özellikle ss. 83, 101-102).
- M. Özsaray, "Osmanlı belgelerinde kullanılan tarih türleri", *Hazine-i Evrak* 1
  (2019), ss. 28-41: 1 Mart 1256 = 9 Muharrem 1256 = 13 Mart 1840.
- Takvimde Tarih Mebdeinin Tebdili Hakkında Kanun, No. 698 (Resmî Ceride 260,
  2.1.1926).
- R. H. van Gent, "Variants of the tabular Islamic calendar", Utrecht University.
- Wikipedia, "Rumi calendar": 1917 ve 1918 düzenlemeleri için ikincil kaynak
  (birincil metinlerle karşılaştırma bekliyor).
- T.C. Cumhurbaşkanlığı Devlet Arşivleri Başkanlığı katalog kısaltmaları.

## Bilinen sınırlar ve açık işler

- **Malî 1677-1840 tarihçi denetiminden geçmedi.** Yıl düzeyinde 8 kaynaklı
  satır varsayılan modelle uyuşuyor, ama 1742, 1775 ve 1839-1840 çevresinde
  kaynaklar çelişiyor: Sahillioğlu s. 102 sıvış yılı olarak 1155, 1189, 1222 ve
  1256'yı yazarken Gemici'nin yayımladığı 1740 tarihli telhis 1154'ü, Akgür 1255'i
  anar. Bu çelişki birincil belgelerle, Unat'ın kılavuzu ve *Takvîmü's-Sinîn*
  tablolarıyla çözülmeli.
- **Hicrî ±1-2 gün:** Tablo takvimi gözleme dayalı ay başlarını tam veremez.
  Belgede haftanın günü yazıyorsa `hafta_gunuyle_esle` ile daraltın.
- **1917 ve 1918 düzenlemeleri** şimdilik ikincil kaynaklara dayanıyor; 1917
  kanun metni (Temelkuran 1971, Belge 3) ve 24 Kânûn-ı Evvel 1333 tamiminin aslı
  karşılaştırılmadı.
- **Kapsanmayanlar:** Rumî tarihlerin Hicrî yıl numaralarıyla karıştırıldığı
  belgeler; Ümmü'l-Kurâ ya da gözleme dayalı Hicrî tablolar; bütçe yılına özgü
  kullanımlar.
- Veri dosyaları (`veri/`) depoda ve kaynak dağıtımında (sdist) bulunur, kurulan
  pakete (wheel) dahil değildir.

Uzman katkısına açığız: basılı bir tabloyla ya da belgeyle çelişen bir sonuç
görürseniz [CONTRIBUTING.md](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/CONTRIBUTING.md)
dosyasındaki biçimle bir konu (issue) açın. Güvenlik bildirimleri için
[SECURITY.md](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/SECURITY.md).

## Geliştirme

```bash
PYTHONPATH=src python -m unittest discover -s tests
pip install -r requirements-dev.txt && PYTHONPATH=src python dev/capraz_kontrol.py
PYTHONPATH=src python dev/dogrulama_tablosu.py
```

Değişiklikler [CHANGELOG.md](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/CHANGELOG.md) dosyasında tutulur.

## Atıf ve lisans

Bu paketi bir çalışmada kullanırsanız lütfen sürüm numarasıyla atıf yapın. Atıf
bilgisi [CITATION.cff](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/CITATION.cff)
dosyasındadır. Zenodo arşivi, bütün sürümler için: [doi:10.5281/zenodo.25515521](https://doi.org/10.5281/zenodo.25515521).
Her sürümün kendi DOI'si Zenodo kaydında listelenir (ör. 0.5.3: 10.5281/zenodo.25515522);
kullandığınız sürümün DOI'sini yazmanız önerilir.

> Dilber, K. C. (2026). *osmanli-tarih: Osmanlı dönemi Hicrî, Rumî ve Malî tarih
> çevirici* (Sürüm 0.6.0) [Yazılım]. Zenodo. https://doi.org/10.5281/zenodo.25515521

Lisans: [MIT](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/LICENSE).

---

## English

**osmanli-tarih** is a small, dependency-free Python research-software prototype
that converts Ottoman-era **Hijri**, **Rumi** and fiscal **Mali** dates to the
Gregorian calendar and back. Every result reports the model used, its source,
candidate dates and warnings. The pre-1840 fiscal chronology is a model, **not a
historian-verified chronology**, and tabular Hijri dates can differ by 1-2 days
from documents.

```bash
pip install osmanli-tarih                       # or "osmanli-tarih[excel]" for .xlsx files
osmanli-tarih cevir "fî 12 Rebîülevvel sene 1300"   # calendar detected from the month name
osmanli-tarih dosya catalogue.xlsx              # converts the date column, writes catalogue-cevrilmis.xlsx
```

Try it without installing: [browser demo](https://kcdilber-spec.github.io/osmanli-tarih/).
Full English documentation: [README_EN.md](https://github.com/kcdilber-spec/osmanli-tarih/blob/main/README_EN.md).

License: MIT. Please cite the version you used (CITATION.cff); Zenodo DOI (all versions): 10.5281/zenodo.25515521.
