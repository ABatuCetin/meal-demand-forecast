# meal-demand-forecast

GSÜ Öğrenci Yemekhanesi günlük öğle/akşam öğün sayısı tahmini (yarışma metriği: RMSE).
Hedef hafta: 7–11 Aralık 2026.

**Önemli:** Yarışma verisi bu repoda YOKTUR ve olmamalıdır (`.gitignore`). Ayrıntılı bağlam için **[CLAUDE.md](CLAUDE.md)** dosyasını okuyun.

```bash
bash scripts/server_setup.sh                       # venv + bağımlılıklar (veri data/ altına elle aktarılır)
export PYTHONPATH=src
python -m mealforecast.build_features              # özellik tablosu
python scripts/run_experiments.py                  # 20 model + topluluklar, sıralı/düşük öncelik; rapor: runs/<zaman>/report.md
python scripts/predict_week.py --week 2026-12-07   # yarışma çıktısı
```

Yapı: `src/mealforecast/` (veri, özellik, geri-test, 20 model, değerlendirme), `scripts/`, `tests/`, `docs/`.
