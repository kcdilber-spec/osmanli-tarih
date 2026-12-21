# Güvenlik politikası / Security policy

## Desteklenen sürümler

| Sürüm | Destek |
|---|---|
| 0.5.x | Evet |
| < 0.5 | Hayır (0.4.0 ve öncesinde aynı dosyaya yazınca veri kaybı hatası vardır) |

## Bildirim

Güvenlik açığını herkese açık bir konu (issue) olarak yazmayın. GitHub
deposundaki **Security > Report a vulnerability** (özel bildirim) yolunu
kullanın. Bildirime etkilenen sürümü, yeniden üretme adımlarını ve mümkünse
küçük bir örnek dosyayı ekleyin. Gizli ya da kişisel veri içeren arşiv
kayıtlarını paylaşmayın; benzer bir örnek kurun.

## Kapsam ve bilinen sınırlar

- Paket ağ isteği yapmaz, kod çalıştırmaz (eval/exec, subprocess yok) ve
  yalnız Python standart kütüphanesini kullanır.
- `toplu` komutu girdi CSV'sindeki hücreleri olduğu gibi taşır. Çıktıyı Excel
  ya da LibreOffice'te açacaksanız `--tablo-guvenli` kullanın; `=`, `+`, `-`,
  `@` ile başlayan hücreler formül olarak yorumlanmaz.
- Çıktı dosyaları geçici dosyaya yazılıp sonra yerine konur; çıktı girdiyle
  aynı dosyaysa (sembolik ya da sert bağlantı dahil) iş reddedilir.
- Bu belge bir güvenlik sertifikası değildir.

## English

Please report vulnerabilities privately through GitHub's "Report a
vulnerability" feature, not as a public issue. Only 0.5.x is supported. The
package makes no network calls and runs no external code; use
`--tablo-guvenli` when opening batch output in a spreadsheet.
