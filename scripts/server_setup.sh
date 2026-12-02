#!/usr/bin/env bash
# Sunucuda ilk kurulum: sanal ortam, bagimliliklar, veri/sizinti kontrolleri.
# Kullanim:  git clone https://github.com/ABatuCetin/meal-demand-forecast.git && cd meal-demand-forecast
#            bash scripts/server_setup.sh
set -euo pipefail
cd "$(dirname "$0")/.."

python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

git config core.hooksPath .githooks   # veri commit korumasi (repo public)
echo "CPU cekirdek sayisi: $(nproc 2>/dev/null || python -c 'import os;print(os.cpu_count())')"

if [ ! -f data/raw/yemekhane_kapi_gunluk_2023_2026.xlsx ]; then
  echo "UYARI: data/raw altinda veri yok. Veriyi kendi bilgisayarinizdan scp ile aktarin (bkz. data/README.md)."
  exit 0
fi

export PYTHONPATH=src
python -m mealforecast.build_features
python tests/test_leakage.py
echo "Hazir. Calistirmak icin:  python scripts/run_experiments.py   (varsayilan: sirali, dusuk oncelik)"
