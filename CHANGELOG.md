# Değişiklik günlüğü / Changelog

Bu dosya [Keep a Changelog](https://keepachangelog.com/tr-TR/1.1.0/) biçimini,
sürüm numaraları [Anlamsal Sürümleme](https://semver.org/lang/tr/) kurallarını izler.

## [Yayımlanmamış]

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

[Yayımlanmamış]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.4.0...HEAD
[0.4.0]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/kcdilber-spec/osmanli-tarih/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/kcdilber-spec/osmanli-tarih/releases/tag/v0.1.0
