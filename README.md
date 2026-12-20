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

# Belgede haftanın günü yazıyorsa, aritmetik sonucu ona göre daralt:
ot.hafta_gunuyle_esle(1300, "Rebîülevvel", 12, "Cuma")
```

Komut satırı:

```bash
osmanli-tarih hicri "12 Rebîülevvel 1300" --gun Cuma
osmanli-tarih rumi "15 Şubat 1332"
osmanli-tarih miladi 1917-03-01
```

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

**Henüz kapsanmayanlar:** 1840 öncesi Malî takvim (sıvış yılları), Rumî tarihlerin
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
