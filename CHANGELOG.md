# Değişiklik günlüğü / Changelog

Bu dosya [Keep a Changelog](https://keepachangelog.com/tr-TR/1.1.0/) biçimini,
sürüm numaraları [Anlamsal Sürümleme](https://semver.org/lang/tr/) kurallarını izler.

## [Yayımlanmamış]

## [0.5.0] - 2026-12-21

Bağımsız hakem raporundaki (21 Aralık 2026) bulgulara göre esaslı düzeltme.
Her bulgu önce başarısız bir regresyon testiyle kaydedildi
(`tests/test_hakem_raporu.py`). Aritmetik çekirdek değişmedi.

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

[Yayımlanmamış]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.5.0...HEAD
[0.5.0]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/kcdilber-spec/osmanli-tarih/releases/tag/v0.1.0
