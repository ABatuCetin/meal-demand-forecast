# CLAUDE.md — meal-demand-forecast (GSÜ Yemekhane Tahmin Yarışması)

Bu dosya, projeyi başka bir bilgisayarda/sunucuda (Claude Code ile) sıfırdan devralacak biri için **tam bağlamı** içerir:
amaç, veri kaynakları ve yapıları, şimdiye kadar bulunanlar, kod mimarisi, çalıştırma ve açık işler.
Önce bölüm 0 ve 1'i oku. Dil: Türkçe (kod yorumları ve raporlar da Türkçe).

---------------------------------------------------------------------------
## 0. KIRMIZI ÇİZGİLER (her zaman uy)

0. **Bu repo HERKESE AÇIK (public).** Burada yalnız kod ve genel dokümantasyon bulunur. Veriye dayalı sayısal bulgular, veri sözlüğü ve
   kaynak ayrıntıları `data/VERI_BAGLAMI.md` içindedir (gitignore'lu). Yeni dokümana/koda veri değeri, günlük sayı, kişi/hoca adı,
   e-posta veya erişim bilgisi YAZMA. `.githooks/pre-commit` veri dosyası commit'ini engeller (`git config core.hooksPath .githooks`).
1. **Veri GitHub'a girmez.** Yarışma verisi (GSÜ Bilgi İşlem / SKS) yalnızca bu yarışma için verilmiştir, üçüncü kişilerle
   paylaşılamaz. `data/` ve tüm `*.csv, *.xlsx, *.pdf` dosyaları `.gitignore`'dadır. Veri sunucuya yalnızca
   scp/rsync ile (kendi sunucumuza) taşınır. `runs/` ve `outputs/` da commit edilmez (gerçek günlük değerleri içerir).
2. Kişisel veri yok ve eklenmez (veri setinde kişiye ulaştıran alan yoktur; 1–4 arası değerler zaten gizlidir).
   Anket/yoklama formu yanıtları, ders programındaki öğretim elemanı adları vb. repo dışında kalır.
3. Commit/push yapmadan önce `git status` ve `git diff --stat` ile veri dosyası olmadığını doğrula. Şüphede commit etme.
4. Tahmin çıktıları yarışma dışında paylaşılmaz. Raporlara ham günlük değerleri kopyalayıp başka yere yapıştırma;
   özetlerde yalnızca toplulaştırılmış metrikleri (RMSE, MAE) kullan.
5. Bu bir insan denetimli tahmin projesidir: son sayıları yarışmaya göndermeden önce kullanıcı inceler.

---------------------------------------------------------------------------
## 1. AMAÇ ve YARIŞMA KURALLARI

- **Görev:** Galatasaray Üniversitesi (GSÜ) **Öğrenci Yemekhanesi** için günlük **öğle** ve **akşam** öğün sayısını
  (kart okutma sayısı) tahmin etmek.
- **Hedef dönem:** **7–11 Aralık 2026 haftası** (Pzt–Cum; yarışma "her gün için birer sayı" ister; hafta sonu/kapalı günler 0).
  Bu hafta 2026-27 Güz döneminin **13. haftası**; son ders haftası 14–18 Aralık, final 21 Aralık 2026 – 3 Ocak 2027.
  Yani hedef hafta **finalden 2 hafta önce** (son ders haftasından bir önceki hafta). İlk varsayım ("finalden hemen önce") YANLIŞTI.
  Geçmiş analog haftalar: 15–19 Aralık 2025, 16–20 Aralık 2024, 25–29 Aralık 2023 (Yılbaşı etkili, en az güvenilir).
- **Metrik:** RMSE (yarışma kuralı). Model çalıştırılabilir olmalı ve indirilmiş (yerel) verilerden çalışmalı.
- **Tahmin zamanı:** Cuma (4 Aralık 2026) itibarıyla; hedef hafta için o güne kadar bilinenler: hava tahmini, ders programı,
  menü, takvim, (Cuma kesinleşen) ders iptalleri.
- **Veri gecikmesi:** Verilen yemekhane/turnike verisi **13.11.2026'da bitiyor ve yenilenmeyecek**. Kullanıcı, yarışmadan önceki
  son haftanın (muhtemelen 30 Kasım–4 Aralık) öğle/akşam sayılarını ve bulabildiği turnike verisini **elle ekleyecek**
  (`data/raw/ek_yemekhane_*.csv`, bkz. bölüm 6). Bu durumda gap=0 senaryosu geçerli olur. 16–27 Kasım arası boşluk kalabilir.
- Kullanıcının en çok önemsediği senaryo: **Güz dönemi finalinden önceki haftaları Cuma günü tahmin etmek** (hedef-benzeri haftalar).
- Tarih bağlamı: oturumlar Aralık 2026 başında yapıldı (bugün ≈ 3 Aralık 2026).

---------------------------------------------------------------------------
## 2. VERİ (kısa özet — ayrıntılar özel dosyada)

**Veri ve sayısal bulgular herkese açık repoya konmaz.** Tam veri envanteri (kaynaklar, sütunlar, tuzaklar, keşif bulguları, fiyat geçmişi,
öğrenci sayıları) `data/VERI_BAGLAMI.md` dosyasındadır; bu dosya `data/` ile birlikte scp ile aktarılır ve aşağıdaki satırla otomatik yüklenir.
Dosya yoksa kullanıcıdan veri klasörünü (data/ + VERI_BAGLAMI.md) iste, veriyi internetten bulmaya çalışma.

@data/VERI_BAGLAMI.md

Genel özet (sayısız):
- `data/raw/`: yarışma verisi (günlük yemekhane/turnike dosyası — **hedefler `OgleYemegi`, `AksamYemegi`**; haftalık dosya; akademik takvim; menü; personel yemekhanesi; örnek ay; resmî rapor PDF'leri).
- `data/external/`: toplanan yardımcı veriler (olaylar/etkinlikler, hava arşivi + tahmin arşivi + güncel tahmin, hazırlık çalışma haftaları, sınav programları, kontenjan/öğrenci sayıları, fiyat geçmişi, ulaşım, hedef hafta menüsü).
- `data/features/`: `build_features` çıktısı (otomatik).
- Dosya adları ve beklenen yerleşim: `data/README.md`. Elle eklenen yemekhane haftaları: `data/raw/ek_yemekhane_*.csv` (bölüm 5.1).
- Sayımlar kart okutmadır (kişi değil); 1–4 arası değerler gizli (boş), 0 gerçektir; kapalı günler 0; bazı günler anormaldir (kapanış, kart kesintisi, boykot) ve eğitimden maskelenir.
- Turnike/saat dilimi/GirenVeOgleYiyen/haftalık dosya tahmin anında bilinmez → özellik OLARAK KULLANILMAZ (sızıntı).
- **Dönem haftasına hizala, takvim ayına değil**; hazırlık (FHZ) çalışma haftaları ve sınav haftaları belirgin düşüş yaratır; hedef hafta dönemin 13. haftasıdır.

---------------------------------------------------------------------------
## 4. MİMARİ ve KOD

```
src/mealforecast/
  config.py            yollar, sabitler, özellik grupları, açık gün tipleri
  build_features.py    ham+harici veriler -> data/features/model_ozellik_tablosu_gunluk.csv (1.218 gün x 70 sütun)
  data.py              tabloyu yükler; rule_open, anom, train_ok_<hedef>, hafta toplulaştırmaları
  asof.py              "Cuma itibarıyla bilinen" seviye özellikleri L1, L4, LC, AGE (SIZINTISIZ)
  backtest.py          haftalık kayan-pencere geriye dönük test
  models/zoo.py, zoo2.py  20 model (aşağıda); optional.py (TabPFN); registry.py; base.py ortak yardımcılar
  evaluation.py        metrikler, alt kümeler, topluluk (ensemble) modelleri
  report.py            markdown rapor + grafikler
  collect/             fetch_weather.py, fetch_menu.py (Cuma yenilemesi için)
scripts/
  run_experiments.py   20 modeli SIRALI (varsayılan, nice) ya da --n-jobs ile paralel çalıştırır; parts/ ile devam edilebilir; rapor üretir
  predict_week.py      hedef hafta için yarışma çıktısı (her gün öğle+akşam)
  server_setup.sh      sunucu kurulumu
tests/test_leakage.py  sızıntı testi
```

### 4.1 Özellik tablosu (`build_features.py`)
Takvim (HaftaninGunu, dönem, gün tipi, tatil, arefe, Ramazan), dönem haftası (`DonemHaftasi`), `FinaleKalanHafta`, **`SonDersHaftasinaKalanHafta`**
(hedef hafta=1; geçmiş yıllarla en tutarlı analog), `FHZ_CalismaHaftasi`, sınav yoğunluğu (`AraSinavGirdi/FinalSinavGirdi/ButunlemeGirdi/SinavHaftasiProxy`),
köprü/tatil komşuluğu, olay bayrakları (kampüs kapanışı, Valilik, boykot, vapur iptali, AHS; **yalnız geçmişi bilir**),
hava (tahmin arşivi; gerçekleşen yalnız analiz), fiyat evresi, öğrenci sayısı, menü anahtar-kelime bayrakları (tavuk, et/köfte, balık, makarna, börek/pizza,
baklagil, pilav, tatlı…; öğle ve akşam ayrı), kütüphane saatleri, hedefler (`HEDEF_*`). Ayrıntılı sütun açıklaması: `docs/OZELLIK_TABLOSU.md`.
2026-27 Güz için ders sonu 18 Aralık, final 21 Aralık kodlanmıştır. Kullanıcı ek haftaları `data/raw/ek_yemekhane_*.csv` ile ekler (ana veriyi günceller).

### 4.2 Sızıntı kuralları (KRİTİK)
- **Gap (bosluk):** son bilinen veri ile hedef hafta arasındaki tam boş hafta sayısı. Yarışma koşulu 3 (veri 13 Kasım, hedef 7 Aralık);
  son hafta eklenirse 0. `cutoff = Cuma(önceki hafta) − gap hafta`.
- Her satırın seviye özellikleri (L1,L4,LC,AGE) **yalnız kendi kesim tarihine kadar** olan hedeflerden hesaplanır (`asof.level_features`).
  Böylece eğitim ve tahmin aynı koşulda olur. `tests/test_leakage.py` bunu doğrular; modelleme koduna dokunursan testi çalıştır.
- Yalnız tahmin anında bilinebilenler özellik olur: **turnike/saat dilimi/GirenVeOgleYiyen/haftalık dosya KULLANILMAZ**.
  Gerçekleşen hava (`Hava_Gerceklesen_*`) modele girmez, tahmin arşivi girer.
- Olay bayrakları (kapanış/Valilik/boykot) modele özellik OLMAZ; yalnız anormal günleri **eğitimden maskelemek** için kullanılır.
- Topluluk ağırlıkları yalnız o haftadan **önceki** haftaların hatasından hesaplanır.

### 4.3 Etiket/örnek kuralları (`data.py`)
- `rule_open`: Pzt–Cum, resmî tatil/arefe değil, `AkademikGunTipi ∈ {Ders, Yarıyıl sonu sınavı}` (diğer tipler: bütünleme, yarıyıl tatili, dönem dışı → modellenmez, 0).
- `train_ok_<hedef>`: rule_open & hedef>eşik (öğle 150, akşam 30) & anormal değil (VeriUyarisi, kampüs kapanışı, Valilik, boykot) & ≥ 1 Ekim 2023.
- Değerlendirme satırları: rule_open ∧ hedef dolu (anormal günler DAHİL → "tüm"; hariç → "normal").

### 4.4 Seviye ölçeği
`LC` = son 4 **temiz** haftanın (≥4 normal gün, FHZ/sınav/tatil yok) ortalaması; `L4` son 4 bilinen hafta; `L1` son bilinen hafta; `AGE` son bilinen veri yaşı (hafta).
Oran modelleri `y/LC` öğrenir ve `LC` ile çarpar (dönemler arası seviye kaymasını azaltır).

### 4.5 Modeller (20 çekirdek + opsiyonel; hepsi aynı arayüz: `fit(train, target)` / `predict(test)`)
Amaç **belirli bir haftayı** (finalden 2 hafta önceki Güz haftası) iyi tahmin etmek olduğu için model ailesi bilinçli olarak geniş tutuldu:
analog/mevsimsel, zaman serisi ayrışımı, doğrusal/GLM, ağaç toplulukları, güçlendirilmiş ağaçlar, çekirdek/sinir ağı/GP, yığma ve **hedef-hafta ağırlıklı** modeller.

| # | Ad | Fikir |
|---|---|---|
| 1 | `m01_analog_seasonal` | Önceki yıllarda aynı dönem/“son ders haftasına kalan hafta”/gün oranlarının ortalaması × güncel LC |
| 2 | `m02_persistence_dow` | Son 2 bilinen haftanın aynı gün ortalaması (taban çizgisi) |
| 3 | `m03_ridge_ratio` | Oran hedefi, standartlaştırılmış RidgeCV |
| 4 | `m04_poisson_glm` | Poisson GLM, oran hedefi, ağırlık=LC (offset eşdeğeri) |
| 5 | `m05_lgbm_raw` | LightGBM, ham hedef (seviye özellikleri girdi) |
| 6 | `m06_lgbm_ratio` | LightGBM, oran hedefi |
| 7 | `m07_lgbm_poisson` | LightGBM Poisson amaç fonksiyonu |
| 8 | `m08_extratrees_ratio` | ExtraTrees, oran hedefi |
| 9 | `m09_two_stage` | (1) hafta seviyesi oranı (Ridge) × (2) hafta içi gün şekli (LightGBM) |
| 10 | `m10_knn_analog` | Benzer gün (takvim+hava) k-NN, oran hedefi |
| 11 | `m11_catboost_ratio` | CatBoost (simetrik ağaçlar), oran hedefi |
| 12 | `m12_gaussian_process_ratio` | Gauss süreci regresyonu (RBF+gürültü), oran hedefi |
| 13 | `m13_lgbm_targetweek_weighted` | LightGBM oran; eğitim örnekleri test haftasına (dönem, son ders haftasına kalan hafta) benzerliğe göre 1x/2x/5x ağırlıklı, tahmin anında yeniden eğitir |
| 14 | `m14_ridge_targetweek_weighted` | Aynı hedef-hafta ağırlıklandırması, Ridge |
| 15 | `m15_svr_rbf_ratio` | Destek vektör regresyonu (RBF) |
| 16 | `m16_mlp_ensemble_ratio` | Küçük sinir ağı, 5 tohum ortalaması |
| 17 | `m17_lgbm_quantile_median` | LightGBM medyan (kuantil 0.5) regresyonu: aykırı günlere dayanıklı |
| 18 | `m18_kernel_nw_ratio` | Nadaraya–Watson çekirdek regresyonu (uyarlanabilir bant genişliği) |
| 19 | `m19_stacking_ts` | Zaman sıralı yığma: 5 taban model, kronolojik OOF, negatif olmayan doğrusal meta model |
| 20 | `m20_ets_level_dow` | Klasik ayrışım: temiz hafta seviyesi için Holt (sönümlü trend) ETS × hafta-bayrak etkisi × gün çarpanı |
| opt | `m21_tabpfn_ratio` | TabPFN (önceden eğitilmiş tablo transformeri). `--include-optional`; `pip install -r requirements-optional.txt`. **Denenmedi** (yerelde torch yok): sunucuda çalışmazsa görev HATA olarak loglanır, diğerleri etkilenmez |
| + | `ens_mean`, `ens_top3_trailing`, `ens_invmse_trailing` | topluluklar: tüm ortalama; geçmiş haftalara göre en iyi 3; ters-MSE ağırlıklı (yalnız önceki haftaların hatasıyla) |

Hedefler: `ogle`, `aksam` ayrı ayrı. Kapalı günler 0. Yeni model eklemek: `models/zoo.py` veya `zoo2.py`'ye sınıf, `MODELS` ve `registry.ORDER`'a kayıt.

### 4.6 Değerlendirme
Haftalık kayan-pencere (rolling-origin): ilk test haftası 2024-02-26; her hafta için yalnız kesim tarihine kadarki veriyle eğit, o haftayı tahmin et.
**İki senaryo:** gap=3 (yarışma koşulu) ve gap=0 (son hafta verisi eklenirse). Alt kümeler (rapor):
- `tum`, `normal` (anormal günler hariç)
- **`hedef_benzeri_siki`**: Güz, son ders haftasına 1 hafta kala (hedef hafta tipi) — yılda 1 hafta, **çok az örnek** (2024-12-16, 2025-12-15 haftaları)
- **`hedef_benzeri_genis`**: Güz, son ders haftasına 0–2 hafta kala ve dönem haftası ≥ 11 (+ `_normal`)
Sonuçları yorumlarken örnek sayısını (`n`, `n_weeks`) mutlaka belirt; hedef-benzeri kümelerde fark gürültü olabilir.

---------------------------------------------------------------------------
## 5. ÇALIŞTIRMA

```bash
# Kurulum (sunucu)
git clone https://github.com/ABatuCetin/meal-demand-forecast.git && cd meal-demand-forecast
bash scripts/server_setup.sh            # venv + bağımlılıklar (+ veri varsa özellik tablosu ve sızıntı testi)
# Veri: kendi bilgisayardan scp ile data/ klasörünü aktar (bkz. data/README.md)

source .venv/bin/activate && export PYTHONPATH=src
python -m mealforecast.build_features   # özellik tablosunu yeniden üret
python tests/test_leakage.py
python scripts/run_experiments.py                       # 20 model x 2 hedef x gap 3 ve 0 (80 görev), SIRALI ve düşük öncelikli (sunucuyu yormaz)
python scripts/run_experiments.py --n-jobs 2            # gerekirse 2 süreç paralel
python scripts/run_experiments.py --out runs/ana        # kesilirse AYNI --out ile tekrar çalıştır: biten görevler atlanır (parts/)
python scripts/run_experiments.py --models m05_lgbm_raw,m06_lgbm_ratio --targets ogle --max-folds 8   # duman testi
# Çıktı: runs/<zaman>/report.md, metrics_long.csv, predictions.csv, plots/, config.json
python scripts/predict_week.py --week 2026-12-07        # yarışma çıktısı (outputs/tahmin_2026-12-07.csv)
```
Süre: 10 temel model yerelde tüm geri-testte ~1 dk sürdü (12 çekirdek, paralel); 20 modelde yığma (m19), GP (m12), CatBoost (m11) ve ExtraTrees en yavaşlardır — sıralı koşuda yaklaşık bir-iki saat beklenir. Süreçler tek iş parçacığı (OMP/OPENBLAS=1) ve `nice` ile çalışır. Python ≥3.10 önerilir; Windows'ta `-X utf8` ekle.

**Cuma günü yenileme akışı:**
```bash
python -m mealforecast.collect.fetch_weather
python -m mealforecast.collect.fetch_menu --start 2026-11-30 --weeks 3 --name yemek_menusu_2026_11_30_guncel
# (ek_yemekhane_*.csv'yi data/raw'a koy) -> özellik tablosu -> tahmin
python -m mealforecast.build_features
python scripts/predict_week.py --week 2026-12-07 --final ens_mean
```
`fetch_weather`, eski `hava_open_meteo_tahmin_*.csv` dosyalarını siler ve bugünün tahminini yazar. `fetch_menu` gsu.edu.tr sayfasından (`?tarih=`) çeker.

### 5.1 `ek_yemekhane_*.csv` formatı
`Tarih,OgleYemegi,AksamYemegi[,TurnikeGiris]` (Tarih=YYYY-MM-DD). Aynı tarihler ana veriyi günceller; yeni tarihler tabloya eklenir.
Aynı sayım biçimi kullanılmalı (kart okutma, gizli 1–4 kuralı). `build_features` sonrası `last_data_date` otomatik ilerler ve `predict_week.py` gap'i otomatik hesaplar.

---------------------------------------------------------------------------
## 6. SUNUCUDA CLAUDE İÇİN İŞ TALİMATI

1. `CLAUDE.md`'yi oku, `tests/test_leakage.py`'yi çalıştır, `data/` içeriğini kontrol et (yoksa kullanıcıdan scp iste, VERİYİ İNTERNETTEN İNDİRMEYE ÇALIŞMA).
2. `scripts/run_experiments.py` ile 20 modeli sırayla çalıştır (arka planda; `parts/` sayesinde kesilirse devam eder); `runs/<zaman>/report.md`'yi oku.
3. Raporu **iki senaryo (gap 3 / gap 0) ve üç bakış** için yorumla: genel (`normal`), hedef-benzeri geniş, hedef-benzeri sıkı. Hangi model neden iyi/kötü?
   Topluluk tek modellerden iyi mi? Sapma (bias) var mı? Örnek sayısına dikkat.
4. Sonuçları kullanıcıya **toplulaştırılmış** metriklerle özetle (RMSE/MAE/bias). Ham günlük tahminleri commit etme.
5. İyileştirme önerileri (aşağıdaki liste) için önce kullanıcıyla konuş; yeni model eklemek = `models/zoo.py`'ye sınıf + `MODELS` kaydı.
6. Kod değişikliğini commit etmeden önce: `git status`, `git diff --stat`, veri dosyası yok kontrolü, sızıntı testi.

---------------------------------------------------------------------------
## 7. AÇIK İŞLER / FİKİRLER

**Veri eksikleri**
- Kullanıcının ekleyeceği son hafta yemekhane/turnike verisi (30 Kasım–4 Aralık) ve mümkünse 16–27 Kasım.
- Ders programı özellikleri (`GSU_tum_ders_programlari_v8.csv`): gün başına ders saati/yoğunluk, devam zorunluluğu (yalnız 2026 Güz var), **Cuma kesinleşen iptal dersler** (kullanıcı verecek; eğitimde yaklaşık/bulanık kullan ki dağılım uyuşsun). 2025 Güz Mühendislik programı eksik.
- MTF eski sınav programları (taranmış PDF → OCR), İİBF/FEF ara sınav tarihleri, FHZ Ocak/Haziran 2027 tekrar haftaları.
- Beşiktaş maç günleri (Wikipedia sezon sayfalarından yalnız Avrupa maçları çıktı; TFF fikstürü gerekir), kamu idari izin günleri (yalnız Kerem listesi var), TÜİK gıda enflasyonu/öğrenci harçlığı vekilleri.
- Fiyat evre tarihlerinin kesinleştirilmesi (özellikle 2024-09 ve 2025-02, ve 2025-02 sonrası).
- Kütüphane geçmiş saatleri (resmî kayıt yok); etkinlik verisi (2023–2025 sistematik yok; yalnız 2026 Nisan'dan sonra salon rezervasyonu).

**Model fikirleri**
- Zaman serisi CV ile hiperparametre araması; yakın döneme (2025–2026) örnek ağırlığı; kuantil/aralık tahminleri (RMSE için ortalamaya yakın, keskin olmayan tahmin tercih).
- Akşam hedefini öğleye göre koşullu modelleme (akşam/öğle oranı); hiyerarşik (hafta → gün) uzlaştırma; Cuma için ayrı düzeltme.
- Ders iptali ve hava için etkileşimler (rüzgâr hamlesi × vapur hattı); menü kategorisi etkilerinin ayrı test edilmesi.
- Hedef-benzeri örnek azlığı nedeniyle: manuel kalibrasyon / analog-hafta ayarı ve ensembling ağırlıklarının sağlamlaştırılması.

---------------------------------------------------------------------------
## 8. KAYNAK LİNKLERİ

- GSÜ akademik takvim: `https://gsu.edu.tr/tr/egitim/akademik-takvim/<YYYY-YYYY>-akademik-takvimi`
- GSÜ yemek menüsü (haftalık, `?tarih=`): `https://gsu.edu.tr/tr/kesfet/kampuste-yasam/yemek-menusu`
- GSÜ İdare Faaliyet Raporları: `https://strateji.gsu.edu.tr/tr/raporlar/idare-faaliyet-raporu`
- GSÜ Suna Kıraç Kütüphanesi çalışma saatleri: `https://kutuphane.gsu.edu.tr/tr/genel-bilgiler/calisma-saatleri`
- Fakülte sınav programları: `https://<fakulte>.gsu.edu.tr/tr/duyurular/etiket/sınav programları` (iibf, fef, hukuk, iletisim, mtf)
- Open-Meteo: archive-api / historical-forecast-api / api.open-meteo.com (ücretsiz, anahtarsız; model tabanlı, istasyon ölçümü değil)
- İBB açık veri: `https://data.ibb.gov.tr` (saatlik toplu ulaşım veri seti 2020–Ekim 2024; raylı istasyon bazlı günlük yolcu 2021–2025)

---------------------------------------------------------------------------
## 9. GIT / ÇALIŞMA KURALLARI

- Repo: `https://github.com/ABatuCetin/meal-demand-forecast` (ana dal: `main`). Commit mesajı Türkçe/İngilizce olabilir; kısa ve açıklayıcı.
- Büyük/gizli/ham veri, `runs/`, `outputs/`, `.venv/` commit edilmez (bkz. `.gitignore`).
- Yeni kod için sızıntı kurallarını (4.2) koru; yeni özellik eklerken "tahmin anında bilinir mi?" sorusunu sor.
