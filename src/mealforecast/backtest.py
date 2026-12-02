"""Haftalik kayan-pencere (rolling-origin) geriye donuk test.

Her test haftasi M icin yalniz kesim tarihine (Cuma - gap hafta) kadar bilinen veri kullanilir.
Egitim satirlarinin seviye ozellikleri de kendi kesim tarihlerinden hesaplandigi icin
egitim ve tahmin kosulu aynidir (sizinti yok).
"""
import time

import numpy as np
import pandas as pd

from .asof import level_features
from .config import MIN_OPEN
from .models.registry import ALL_MODELS as MODELS

MIN_TRAIN_ROWS = 150


def cutoff_for_week(M, gap_weeks):
    """M (Pazartesi) haftasi icin son bilinen gun: onceki Cuma'dan gap hafta once."""
    return pd.Timestamp(M) - pd.Timedelta(days=3) - pd.Timedelta(weeks=gap_weeks)


def subset_flags(test, target):
    f = pd.DataFrame(index=test.index)
    f["normal"] = (~test["anom"]) & (test["y"] > MIN_OPEN[target])
    f["tl_strict"] = (test["Donem"] == "Güz") & (test["SonDers"] == 1)
    f["tl_broad"] = (test["Donem"] == "Güz") & test["SonDers"].isin([0, 1, 2]) & (test["DonemHaftasi"] >= 11)
    return f


def run_backtest(model_name, target, gap_weeks, df_raw, first_test="2024-02-26", last_test=None, max_folds=None,
                 verbose=False):
    df = level_features(df_raw, target, gap_weeks)
    weeks = sorted(df.loc[df["rule_open"] & df["y"].notna(), "week"].unique())
    weeks = [w for w in weeks if pd.Timestamp(w) >= pd.Timestamp(first_test)
             and (last_test is None or pd.Timestamp(w) <= pd.Timestamp(last_test))]
    if max_folds:
        weeks = weeks[-max_folds:]
    out = []
    t0 = time.time()
    for M in weeks:
        cutoff = cutoff_for_week(M, gap_weeks)
        train = df[(df["date"] <= cutoff) & df["train_ok"] & df["LC"].notna()]
        test = df[(df["week"] == M) & df["rule_open"] & df["y"].notna() & df["LC"].notna()]
        if len(train) < MIN_TRAIN_ROWS or test.empty:
            continue
        model = MODELS[model_name]().fit(train, target)
        p = model.predict(test)
        res = test[["date", "week", "dow", "y", "Donem", "SonDers", "DonemHaftasi"]].copy()
        res["pred"] = p
        res = pd.concat([res, subset_flags(test, target)], axis=1)
        res["model"], res["target"], res["gap"], res["n_train"] = model_name, target, gap_weeks, len(train)
        out.append(res)
    if verbose:
        print(f"{model_name} {target} gap={gap_weeks}: {len(out)} hafta, {time.time() - t0:.0f}s", flush=True)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()
