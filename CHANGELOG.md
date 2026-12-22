# Değişiklik günlüğü / Changelog

Bu dosya [Keep a Changelog](https://keepachangelog.com/tr-TR/1.1.0/) biçimini,
sürüm numaraları [Anlamsal Sürümleme](https://semver.org/lang/tr/) kurallarını izler.

## [Yayımlanmamış]

### Eklenenler
- Yazarın ORCID kimliği (0000-0003-0975-176X) CITATION.cff ve .zenodo.json'a
  eklendi; sonraki Zenodo sürümleri bunu kendiliğinden alır.

### Düzeltilenler
- Deneme sayfası: PyPI'ın "son sürüm" yanıtı önbellekte eski kaldığında
  (15 dakikaya kadar) sayfa hata vermek yerine gereken en düşük sürümü (0.6.0)
  doğrudan yükler; PyPI ve `demo.py` istekleri önbelleği yeniden doğrular.

## [0.6.0] - 2026-12-22

Araştırmacıya açılım: kolay dosya çevirisi, takvimin ay adından bulunması,
İngilizce belgeler ve tarayıcıda çalışan deneme sayfası. Var olan işlevlerin ve
komutların (`toplu` dahil) sonuçları değişmedi.

### Eklenenler
- `osmanli-tarih dosya katalog.xlsx|csv`: tarih sütunu ve takvim verilmezse
  kendiliğinden bulunur, çıktı girdinin yanına `<ad>-cevrilmis.<uzantı>` olarak
  yazılır. Okunması kolay sütun takımı (`--tum-sutunlar` ile bütün kaynak
  sütunları), Excel çıktısında açıklama sayfası, CSV çıktısında UTF-8 BOM ve
  varsayılan formül koruması (`--ham` ile kapatılır).
- Excel (.xlsx) okuma ve yazma, isteğe bağlı `openpyxl` ile:
  `pip install "osmanli-tarih[excel]"`. Paketin kendisi bağımlılıksız kaldı.
- `osmanli-tarih cevir "..."`: tek bir tarihin takvimini ay adından bulup çevirir.
- Python API: `dosya_cevir`, `hucre_cevir`, `otomatik_sonuc`, `csv_metni_cevir`,
  `DosyaOzet`. Otomatik takvimde 1256 öncesi Jülyen ay adlı tarihler Malî
  varsayılır ve `belirsiz` işaretlenir; ay adı olmayan hücreler `gecersiz` olur.
- `README_EN.md`: README'nin İngilizce karşılığı ve terimler sözlüğü.
- `docs/`: tarayıcıda (Pyodide ile) çalışan deneme sayfası; tek tarih, metindeki
  tarihler ve CSV dosyası. Paketi PyPI'dan yükler, SHA-256 özetini denetler;
  veriler tarayıcıdan çıkmaz.
- `tests/test_dosya.py`: 30 yeni test (Excel testleri openpyxl kuruluysa çalışır).
- Zenodo DOI'leri README'ye (rozet ve atıf örneği) ve CITATION.cff'e eklendi:
  bütün sürümler için 10.5281/zenodo.25515521, 0.5.3 için 10.5281/zenodo.25515522.
- README'de PyPI rozeti.

### Değişenler
- README'deki İngilizce bölüm kısaltıldı ve `README_EN.md`'ye bağlandı.
- README'deki Malî yıl etiketleri açıklaması CHANGELOG'daki ifadeyle aynı hale
  getirildi; kaynak ve doğrulama bilgileri değişmedi.

## [0.5.3] - 2026-12-21

Belge ve veri temizliği. Kod davranışı 0.5.2 ile aynıdır.

### Değişenler
- Regresyon test dosyaları yeniden adlandırıldı: `tests/test_regresyon_1.py`
  ve `tests/test_regresyon_2.py`.
- README, CHANGELOG, test açıklamaları ve veri dosyalarındaki inceleme ve
  derleme araçlarına ilişkin ifadeler sadeleştirildi. Kaynak bilgileri,
  doğrulama durumları ve "tarihçi denetimi değildir" kaydı aynen korundu.

## [0.5.2] - 2026-12-21

İlk herkese açık sürüm adayı. Kod davranışı 0.5.1 ile aynıdır.

### Eklenenler
- Yayın iş akışı (`.github/workflows/yayin.yml`): yalnız GitHub'da sürüm
  yayımlanınca çalışır; testler, etiket-sürüm eşitliği, `twine check`,
  SHA-256 özetleri ve onay kapılı `pypi` ortamından PyPI "trusted publisher"
  yüklemesi. `YAYIN.md`: adım adım yayın rehberi.
- GitHub eylemleri sürüm etiketi yerine commit SHA'larına sabitlendi.
- `veri/mali_yil_etiketleri.csv` ve `tests/test_mali_yil_etiketleri.py`: 13 Malî
  yıl için kaynaklı yılbaşı ya da sıvış kaydı; her satırda doğrulama durumu
  (dogrulandi, kismen, celiskili, dogrulanamadi). Satırlar bir karşılaştırma
  formundan alındı ve her kaynak ayrıca açılıp denetlendi; tarihçi denetimi
  değildir. 8 doğrulanmış ya da kısmen doğrulanmış
  satır varsayılan modelle uyuşuyor; çelişkili 4 satır pakette zaten belirsiz
  işaretli.
- `veri/dogrulama.csv`'ye 7 kaynağı denetlenmiş satır (toplam 26): 1 Mart 1254
  = 13 Mart 1839 (darphane defteri, 1840 öncesi ilk Malî gün eşleşmesi),
  1 Muharrem 1100 ve 1255, 29 Safer 1300 ile 1 Rebîülevvel 1300, Kānûn-ı Esâsî
  için BOA atfı ve TTK kılavuzunun haftanın günüyle düzeltilmiş 1580 örneği.

## [0.5.1] - 2026-12-21

İkinci dış kod incelemesindeki
(21 Aralık 2026) 0.5.1 kabul kapısı (bölüm
7.2), OT-R2-01 ... OT-R2-06 ve README iddialarının daraltılması (bölüm 6.1).
Karşı örnekler önce başarısız regresyon testi olarak kaydedildi
(`tests/test_regresyon_2.py`, 0.5.0'da 28 testin 26'sı başarısız); testler
beklenen durumu ve alanları doğrular.

### Eklenenler
- Yeni durum `cozulemedi`: tarih yapısal olarak geçerli, hiçbir model bir gün
  vermiyor ve kaynaklar çelişiyor (Malî 1255) (OT-R2-01).
- `MaliProfil.ozet` (sıvış listesinin SHA-256 özeti) ve `parametreler()`;
  `sivis=` ile verilen listeler `mali-ozel-<özet>` kimliğini alır (OT-R2-02).
- `Sonuc`: `rejim`, `model_turu`, `model_parametreleri`, `aday_durumu`
  (var, tek-sonuc, uygulanmaz, yok-hicbir-model, yok-gecersiz), `json_sozluk()`;
  `Aday.modeller` her aday için model kimliği, türü ve liste özeti.
  `sozluk()` ve CSV artık kaynak, tarih türü, belgesel doğrulama, rejim, model
  türü ve parametreleri, yapılandırılmış adaylar (`adaylar_json`) ve paket
  sürümünü taşır (OT-R2-03).
- `miladi_sonuc(tarih)`: ters yön için yapılandırılmış sonuç; bütün Malî
  modellerin etiketi, durum ve uyarılar. 1839-1840 kaynak çelişkisi etiketler
  aynı olsa da gösterilir; 1926 sonrası ve 1677 öncesi için doğru kapsam
  iletisi (OT-R2-06).
- Komut satırı: tek tarih komutlarında ve `bul`'da `--json`; `toplu --kati` ve
  `--reddedilen`; `profiller` duyarlılık profillerini ve liste özetlerini de
  listeler.
- `toplu`: `ham_alanlar` sütunu; `TopluOzet.reddedilen`, `TopluOzet.temiz_mi`.

### Düzeltilenler
- Malî tarihlerde ay ve gün model kapsamından önce denetlenir: 1255/0/0,
  1255/3/32, 1255/2/31 ve 1154/2/31 artık `gecersiz`, sıvış iletisi vermez
  (OT-R2-01).
- Paketin ayrılmış bir kimliğini farklı bir sıvış listesiyle taşıyan özel profil
  reddedilir; 1256 sonrası tek model yolda da profil denetlenir (OT-R2-02).
- Başlıktan fazla ya da **eksik** alanı olan CSV satırları kayıpsız korunur: ham
  alanlar JSON listesi olarak ana çıktıda, istenirse ayrı reddedilen dosyasında
  olduğu gibi (OT-05 kalan kısmı).
- `toplu` çıkış kodu: geçersiz ya da bozuk satır varsa 1 (önce 0); `--kati` ile
  belirsiz satırlar da 1 (OT-R2-03).
- `tarihleri_bul`: "/" ya da "." ile ayrılmış katalog kısaltmaları büyük-küçük
  harf duyarsız (29/za/1306, 29/ZA/1306); 3 basamaklı günler (100 Safer 1300)
  `gecersiz` bulgu olarak döner; ay adından sonra iki tanınmayan sözcük de
  uyarıyla bulunur; bulgu her satırda model kimliğini yazar (OT-R2-04, OT-06).
- Hicrî 9666 Rebîülâhir 2 (= 31.12.9999) varsayılan ±2 gün toleransla da
  çevrilir; aralık Python tarih sınırında kırpılır ve uyarı verilir. `sapma`
  0-30 ile sınırlı; taşan değerler `OverflowError` yerine `ValueError` verir
  (OT-R2-05, OT-08).
- `--tablo-guvenli`: tam genişlik `＝ ＋ － ＠` ve yeni satırla başlayan hücreler
  de korunur (OT-13).

### Değişenler
- Malî 1255 `profil-disi` yerine `cozulemedi` döner.
- CSV çıktısına yeni sütunlar eklendi (yukarıda); `toplu` geçersiz satırda 1 ile
  çıkar.
- README: "her sonuç" iddiası yapılandırılmış API'ye daraltıldı; Hicrî üst sınır,
  1256 sonrası eşitliğin kapsamı, çıkarım sınırları, CSV koruma kapsamı,
  1255 durumu ve 157/6/4/1 dağılımının anlamı açıkça yazıldı.

## [0.5.0] - 2026-12-21

İlk dış kod incelemesindeki (21 Aralık 2026) bulgulara göre esaslı düzeltme.
Her bulgu önce başarısız bir regresyon testiyle kaydedildi
(`tests/test_regresyon_1.py`). Aritmetik çekirdek değişmedi.

### Eklenenler
- Tek tip sonuç şeması `Sonuc` ve `cevir_sonuc` / `metinden_sonuc`: Miladî ve
  Jülyen karşılık, `durum` (kural, aritmetik, model, belirsiz, profil-disi,
  gecersiz), model kimliği, adaylar, olası aralık, uyarılar, kaynak, tarih türü,
  belgesel doğrulama durumu. API, `tarihleri_bul`, CSV ve komut satırı aynı
  şemayı kullanır (OT-04).
- Malî profiller (`mali.PROFILLER`, `MaliProfil`): kimlik, tür, kaynak ve
  açıklama. Varsayılan `mali-akgur-kural`; `mali-sahillioglu-hibrit` açıkça
  "model" olarak etiketlendi; Hicrî ay başlarının ±2 gün kaymasına karşı
  duyarlılık profilleri. Sonuçlar bütün profillerle birlikte hesaplanır;
  farklıysa `belirsiz` ya da `profil-disi` döner. 1839-1840 geçişi (1254, 1255)
  her zaman işaretlenir (OT-01).
- Tablo profilinde 29 çeken ayın 30. günü reddedilmez: `profil-disi` ve
  "29. günün ertesi" adayı; 31. gün gibi olanaksız girdiler `gecersiz` (OT-03).
- `donustur` (takvimden takvime doğrudan çeviri), `miladi_to_mali_adaylari`;
  `miladi` komutu Malî karşılığı (bütün modeller) ve Jülyen tarihi de yazar;
  `profiller` komutu (OT-10).
- Jülyen/Gregoryen gösterimi: `Sonuc.julyen`, `Sonuc.rejim`, `Sonuc.gosterim`
  ("öncül Gregoryen" etiketi); toplu çıktıda `julyen` sütunu.
- `toplu --onek`, `--tablo-guvenli` (elektronik tablo için formül güvenli çıktı,
  OT-13), `--profil`.
- `veri/dogrulama.csv`'ye eser, sayfa, belge numarası, URL/DOI, tarih rejimi,
  transkripsiyon ve kaynak türü sütunları; 698 sayılı Kanun'dan 3, Akgür'den 3
  yeni kaynaklı satır (toplam 19) (OT-07, OT-12).
- `SECURITY.md`, `CONTRIBUTING.md`, belgeye dayalı hata bildirimi şablonu,
  `requirements-dev.txt` (convertdate ve pymeeus sürümleri sabit).
- CI'da Windows ve macOS (Python 3.12) ve UTF-8 kipi.

### Düzeltilenler
- **Veri kaybı:** `toplu` ve `tablo` çıktısı girdiyle aynı dosyaysa (sembolik ya da
  sert bağlantı dahil) iş reddedilir; çıktı geçici dosyaya yazılıp atomik olarak
  taşınır, hata olursa eski çıktı korunur (OT-02).
- `toplu`: eklenen sütun girdide varsa veri ezilmez, iş reddedilir; yinelenen
  başlık reddedilir; başlıktan fazla alanı olan satır işi kesmez, `hata`
  sütununa yazılır; özet `TopluOzet(cevrilen, belirsiz, hatali, toplam)` (OT-05).
- `tarihleri_bul`: ay adından sonraki tanınmayan sözcük sessizce silinmez,
  uyarıyla `belirsiz` döner; 3 basamaklı yıllar (ör. 1 Muharrem 999) ve geçersiz
  günler (ör. 40 Safer) bulunur; modern ay adları ve Malî varsayımı uyarılır (OT-06).
- Negatif `sapma`, kesirli ya da bool gün/ay/yıl, Python tarih sınırını aşan
  Hicrî yıl ve ters tablo aralığı açık hata verir (OT-08).
- Özel sıvış listeleri denetlenir (yinelenen, aralık dışı, 1256 ve sonrası);
  önbellekler sınırlı (OT-09).
- 1917 düzeltme mesajı: atlanan günler 16-28 Şubat 1332 (13 gün) (OT-11).
- `dev/capraz_kontrol.py` sahte `pymeeus` modülü eklemiyor (OT-07).

### Değişenler (geriye uyumsuz)
- `csv_cevir` artık `TopluOzet` döndürür (önce `(iyi, kotu)`); toplu çıktıya
  `julyen`, `durum`, `model`, `adaylar`, `uyari` sütunları eklendi.
- `tarihleri_bul`: tablo profilinde 29 çeken ayın 30. günü `hata` yerine
  `durum="profil-disi"` ve aday ile döner.
- `osmanli-tarih mali "1 Mart 1154"` artık hata vermez; `profil-disi` ve başka
  modeldeki adayı yazar. Tek model işlevi `mali_to_miladi` eskisi gibi
  `GecersizTarih` fırlatır.
- README: "neden" bölümü benzer araçlarla (TTK, Grallert, convertdate) yeniden
  yazıldı; sınırlar ve tarihçi denetimi gereken noktalar açıkça yazıldı.
- Geliştirme durumu sınıflandırıcısı "3 - Alpha" oldu.

## [0.4.0] - 2026-12-21

İlk herkese açık sürüm için hazırlık.

### Eklenenler
- `veri/dogrulama.csv`: kaynaklarda Hicrî, Rumî ve Malî karşılığı verilmiş 13 tarih
  ve `tests/test_dogrulama.py` ile bunların sınanması. Rumî ve Malî tarihler tam
  tutar; Hicrî tarihlerde kaynaktaki gün `olasi_aralik` içinde kalmalıdır.
- `dev/dogrulama_tablosu.py`: doğrulama tablosunu Markdown olarak üretir.
- GitHub Actions: Python 3.10-3.14 testleri, convertdate ile 1700-1950 çapraz
  denetimi, paket derleme ve `twine check`.
- `CHANGELOG.md`, `.zenodo.json`, `MANIFEST.in`; PyPI için proje bağlantıları ve
  sınıflandırıcılar.
- README'ye İngilizce bölüm, doğrulama tablosu, kaynaklar ve bilinen belirsizlikler.

### Değişenler
- Derleme için `setuptools>=77` (SPDX lisans ifadesi).
- En düşük Python sürümü 3.10 oldu (3.9 Ekim 2025'te destek dışı kaldı ve GitHub'ın
  güncel Ubuntu çalıştırıcısında bulunmuyor).

## [0.3.0] - 2026-12-20

### Eklenenler
- 1840 öncesi Malî takvim (1088-1255 / 1677-1840): `mali_to_miladi`,
  `miladi_to_mali`, `mali` komutu.
- Sıvış yılları: Akgür'ün kuralına göre 1121, 1154, 1188, 1221, 1255; 1288 (1872)
  atlaması. Sahillioğlu'nun listesi `sivis=` parametresiyle seçilebilir; sıvışa
  yakın yıllar için `mali.uyari()`.

## [0.2.0] - 2026-12-20

### Eklenenler
- Devlet Arşivleri katalog kısaltmaları (M, S, Ra, R, Ca, C, B, Ş, N, L, Za, Z) ve
  `29/Za/1306` biçimi; "fî ... sene ..." kalıbı.
- `tarihleri_bul`: metindeki bütün tarih ifadelerini bulup çevirir.
- `csv_cevir` ve `toplu` komutu: CSV dosyasını toplu çevirir.
- `muharrem_tablosu` ve `veri/muharrem_1_1500.csv` karşılaştırma tablosu.
- Alt komutlu komut satırı.

## [0.1.0] - 2026-12-20

### Eklenenler
- Aritmetik Hicrî ↔ Miladî çeviri, `olasi_aralik`, `hafta_gunuyle_esle`.
- Rumî (1840-1925) ↔ Miladî çeviri, 1917 düzeltmesi dahil.
- Ay adlarında yazım farklarına dayanıklı çözümleme, `metinden_cevir`.

[Yayımlanmamış]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.5.2...HEAD
[0.5.2]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.5.1...v0.5.2
[0.5.1]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/kcdilber-spec/osmanli-tarih/releases/tag/v0.1.0
