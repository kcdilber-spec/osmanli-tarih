# osmanli-tarih

Osmanlı dönemi **Hicrî** ve **Rumî (Malî)** tarihlerini **Miladî** takvime ve
birbirine çeviren, bağımlılığı olmayan küçük bir Python paketi.

*Converts Ottoman-era Hijri and Rumi (fiscal) dates to the Gregorian calendar and back.
Pure Python, no dependencies.*

## Neden?

Yaygın Hicrî paketler yalnız 1924 sonrasını (Ümmü'l-Kurâ takvimi) kapsıyor ve Rumî
takvimi hiç tanımıyor. Arşivle çalışan tarihçi, edebiyatçı ve kütüphaneciler için
Osmanlı dönemini kapsayan bir araç gerekiyor.

## Kurulum

```bash
pip install osmanli-tarih   # PyPI'ye henüz yüklenmedi; şimdilik: pip install .
```

## Kullanım

```python
from datetime import date
import osmanli_tarih as ot

ot.hicri_to_miladi(1300, "Rebîülevvel", 12)    # date(1883, 1, 21)
ot.rumi_to_miladi(1332, "Şubat", 15)           # date(1917, 2, 28)
ot.metinden_cevir("1 Mart 1256", "rumi")       # date(1840, 3, 13)
str(ot.miladi_to_rumi(date(1917, 3, 1)))      # "1 Mart 1333"
str(ot.miladi_to_hicri(date(1876, 8, 31)))    # "10 Şâban 1293"

# 1840 öncesi Malî takvim (1677-1840); 1256 ve sonrası Rumî ile aynıdır:
ot.mali_to_miladi(1200, "Mart", 1)            # date(1786, 3, 12)
str(ot.miladi_to_mali(date(1800, 6, 1)))      # "20 Mayıs 1214"

# Belgede haftanın günü yazıyorsa, aritmetik sonucu ona göre daralt:
ot.hafta_gunuyle_esle(1300, "Rebîülevvel", 12, "Cuma")

# Devlet Arşivleri katalog biçimi ve kısaltmaları (M, S, Ra, R, Ca, C, B, Ş, N, L, Za, Z):
ot.metinden_cevir("29/Za/1306", "hicri")
ot.metinden_cevir("fî 12 Rebîülevvel sene 1300", "hicri")

# Bir belge metnindeki bütün tarih ifadelerini bul ve çevir:
for b in ot.tarihleri_bul("... fî 12 Rebîülevvel sene 1300 ... 15 Şubat 1332 ..."):
    print(b.metin, b.takvim, b.miladi, b.hata)
```

Komut satırı:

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
Miladî ve Jülyen tarih, haftanın günü ve artık yıl bilgisiyle verir. Unat'ın kılavuzu
gibi basılı tablolarla satır satır karşılaştırmak için hazırlanmıştır.

Ay adları yazım farklarına dayanıklıdır: `Rebiülevvel`, `rebiulevvel`, `3`;
`Teşrin-i Evvel`, `tesrinievvel`, `Ekim` aynı ayı verir.

## Yöntem ve sınırlar

**Hicrî:** Aritmetik (tablo) Hicrî takvim kullanılır: 30 yıllık döngüde 2, 5, 7,
10, 13, 16, 18, 21, 24, 26 ve 29. yıllar artıktır; 1 Muharrem 1 = Jülyen
16 Temmuz 622. Osmanlı belgelerindeki aylar hilalin gözlemiyle başladığı için
gerçek tarih **±1-2 gün** sapabilir. `olasi_aralik` bu aralığı, `hafta_gunuyle_esle`
belgedeki gün adına uyan adayları verir.

**Rumî (Malî), 1840-1925:**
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
- Kaynaklar: kural, başlangıç, 1255 ve 1288 sıvışları için A. Necati Akgür,
  "Takvim", *TDV İslâm Ansiklopedisi*; 1 Mart 1256 = 9 Muharrem 1256 = 13 Mart 1840
  için Özsaray (2019), *Hazine-i Evrak* I.

**Belirsiz olan:** Halil Sahillioğlu ("Sıvış Yılı Buhranları") sıvış yıllarını
1121, 1155, 1189, 1222, 1256 olarak verir; kuralla hesaplanan 1154, 1188 ve 1221'den
birer fazla. İki liste yalnızca 1742, 1775 ve 1807 yılbaşlarında ayrışır. Farkın
nedeni (aritmetik Hicrî sapması, atlamanın uygulanma tarihi ya da etiketleme)
belgelerle doğrulanmadı. Sahillioğlu'nun sırasını kullanmak için:
`ot.mali_to_miladi(1154, 3, 1, sivis=mali.SAHILLIOGLU_SIVIS[:-1])`. Komşu yıllar
için `mali.uyari(yil)` açıklama döndürür. Ayrıca 1709, 1774 ve 1807'de 1 Muharrem,
1 Mart'a 1-2 gün yakın olduğundan aritmetik Hicrî takvim yılı kaydırabilir.

**Henüz kapsanmayanlar:** Rumî tarihlerin
Hicrî yıl numaralarıyla karıştırıldığı belgeler, Ümmü'l-Kurâ ya da gözleme dayalı
Hicrî tablolar.

Kurallar akademik bir kaynakla (ör. Faik Reşit Unat, *Hicrî Tarihleri Milâdî Tarihe
Çevirme Kılavuzu*) karşılaştırılarak doğrulanmalıdır; uzman katkısına açığız.

## Test

```bash
PYTHONPATH=src python -m unittest discover -s tests
PYTHONPATH=src python dev/capraz_kontrol.py   # convertdate ile 1700-1950 arası her gün
```

## Atıf ve lisans

Atıf bilgisi `CITATION.cff` dosyasındadır. Lisans: MIT.
