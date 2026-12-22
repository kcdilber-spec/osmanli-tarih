# Yayın rehberi / Release guide

Bu rehber osmanli-tarih'in herkese açık yayınını adım adım anlatır. Her adım
depo sahibinin kararıdır; hiçbiri kendiliğinden yapılmaz.

## 0. Yayından önce denetim (ilk kez 0.5.2 için yapıldı)

- [x] Lisans (MIT), README, CHANGELOG, CITATION.cff, .zenodo.json, SECURITY.md,
      CONTRIBUTING.md ve konu şablonları sürüm 0.5.2 ile tutarlı.
- [x] Git geçmişi tarandı: yazar adresleri yalnız GitHub'ın `noreply` adresleri;
      e-posta, parola, belirteç ya da kişisel veri yok.
- [x] Testler (3.10-3.14, Windows, macOS), convertdate çapraz denetimi ve
      paket derlemesi GitHub Actions'ta geçiyor; eylemler commit SHA'larına sabit.
- [x] Wheel ve sdist ayrı sanal ortamlara kurulup komut satırı denendi.

## 1. Depoyu herkese açmak

GitHub'da **Settings > General > Danger Zone > Change repository visibility >
Public**. Açılınca kod ve bütün geçmiş herkese görünür; depo sonradan yeniden
özel yapılabilir, ama bu arada kopyalanan içerik geri alınamaz.

Hemen ardından:

- **Settings > Code security > Private vulnerability reporting: Enable**
  (SECURITY.md bu yolu anlatır).
- **Settings > Environments > New environment: `pypi`**; "Required reviewers"
  kısmına kendi hesabınızı ekleyin. PyPI'ya yükleme sizin onayınızı bekler.
- İsteğe bağlı: depo açıklaması ve konu etiketleri (ottoman, hijri, rumi,
  calendar, digital-humanities).

## 2. PyPI (isteğe bağlı)

1. PyPI'da hesap açın ve iki aşamalı doğrulamayı açın (hesap ve şartlar sizin).
2. **Your account > Publishing > Add a new pending publisher**:
   - PyPI project name: `osmanli-tarih`
   - Owner: `kcdilber-spec`, Repository: `osmanli-tarih`
   - Workflow name: `yayin.yml`, Environment: `pypi`
3. Bu ayar yapılmadan GitHub'da sürüm yayımlanırsa yükleme işi hata verir;
   başka bir şey bozulmaz.

İsterseniz önce TestPyPI'da deneyebilirsiniz; bunun için iş akışına ayrıca
`repository-url: https://test.pypi.org/legacy/` eklemek gerekir.

## 3. Sürüm (release) ve etiket

**Releases > Draft a new release**:
- Tag: `vX.Y.Z`, pyproject.toml'daki sürümle aynı (yeni etiket, `main` üzerinde)
- Title: `osmanli-tarih X.Y.Z`
- Açıklama: CHANGELOG.md'deki ilgili sürüm bölümü.
- **Publish release**: `yayin.yml` çalışır; testler, etiket-sürüm denetimi ve
  derleme geçerse `pypi` ortamı onayınızı bekler.

## 4. Zenodo DOI (isteğe bağlı)

1. Zenodo'ya GitHub hesabınızla girin (hesap ve şartlar sizin).
2. **GitHub** sekmesinde `kcdilber-spec/osmanli-tarih` için anahtarı açın.
   Bu, 3. adımdan **önce** yapılmalı; Zenodo yalnız açıldıktan sonraki
   sürümleri arşivler.
3. Sürüm yayımlanınca Zenodo `.zenodo.json`'daki bilgilerle bir DOI verir.
4. DOI'yi CITATION.cff'e (`doi:`) ve README'ye ekleyin; bu küçük bir sonraki
   sürümle yapılır. DOI alınmadan README'de DOI yazılmaz.

## 4a. Deneme sayfası (GitHub Pages, isteğe bağlı)

**Settings > Pages > Build and deployment > Source: Deploy from a branch**,
Branch: `main`, klasör: `/docs`, **Save**. Birkaç dakika sonra sayfa
`https://kcdilber-spec.github.io/osmanli-tarih/` adresinde açılır. Sayfa paketin
PyPI'daki son sürümünü yüklediği için 0.6.0 ya da sonrası PyPI'da olmalıdır;
daha eski bir sürüm görürse bunu ekranda söyler. README bu adrese bağlantı
verdiği için sayfanın sürümden önce açılması önerilir.

## 5. Duyuru

Duyuru metninde ölçülmüş olanı yazın: 1840 öncesi Malî yıl etiketlerinin
tarihçi denetiminden geçmediği, Hicrî sonuçların tablo takvimi olduğu ve
"ilk/tek" iddiasının desteklenmediği README'de açıkça yazılı.

---

## English (short)

All steps are the repository owner's decision. 1) Make the repository public,
enable private vulnerability reporting and create a `pypi` environment with
yourself as required reviewer. 2) Optionally add a pending trusted publisher on
PyPI (project `osmanli-tarih`, workflow `yayin.yml`, environment `pypi`).
3) Enable the repository in Zenodo before releasing if you want a DOI.
4) Publish a GitHub release tagged `vX.Y.Z` (the version in pyproject.toml); the workflow tests, checks the
tag against the package version, builds and waits for your approval before
uploading to PyPI. 5) Add the DOI to CITATION.cff and README in a follow-up
release.
