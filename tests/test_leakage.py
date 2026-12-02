"""Sizinti testi: kesim tarihinden SONRAKI hedef degerleri degisince seviye ozellikleri degismemeli.

Calistirma:  python tests/test_leakage.py   (veya pytest)  -- data/features tablosu gerekir.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from mealforecast.asof import level_features  # noqa: E402
from mealforecast.backtest import cutoff_for_week  # noqa: E402
from mealforecast.config import FEATURES_CSV  # noqa: E402
from mealforecast.data import load_table  # noqa: E402


def test_level_features_do_not_use_future():
    if not FEATURES_CSV.exists():
        print("tablo yok, test atlandi")
        return
    df = load_table()
    for gap in (0, 3):
        for M in ("2025-12-15", "2026-11-09", "2024-11-11"):
            M = pd.Timestamp(M)
            cutoff = cutoff_for_week(M, gap)
            base = level_features(df, "ogle", gap)
            df2 = df.copy()
            fut = df2["date"] > cutoff
            df2.loc[fut, "y_ogle"] = df2.loc[fut, "y_ogle"] * 3 + 1000
            alt = level_features(df2, "ogle", gap)
            a = base[base["week"] == M][["L1", "L4", "LC", "AGE"]].to_numpy()
            b = alt[alt["week"] == M][["L1", "L4", "LC", "AGE"]].to_numpy()
            assert np.allclose(a, b, equal_nan=True), f"SIZINTI: gap={gap} hafta={M.date()}"
    print("sizinti testi gecti")


if __name__ == "__main__":
    test_level_features_do_not_use_future()
