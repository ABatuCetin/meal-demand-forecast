#!/usr/bin/env python
"""Hedef hafta icin tahmin uretir (yarisma ciktisi: her gun icin ogle ve aksam).

Once guncel girdileri yenileyin (Cuma gunu):
  python -m mealforecast.collect.fetch_weather ; python -m mealforecast.collect.fetch_menu
  python -m mealforecast.build_features
Sonra:
  python scripts/predict_week.py --week 2026-12-07
  python scripts/predict_week.py --week 2026-12-07 --final ens_top3 --weights-from runs/<kosu>/metrics_long.csv

Bosluk (gap) otomatik: son hedef verisi ile hedef hafta arasindaki tam bos hafta sayisi.
Kapali gunler (hafta sonu, resmi tatil, kural-disi gun tipleri) 0 yazilir.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from mealforecast.asof import level_features  # noqa: E402
from mealforecast.backtest import cutoff_for_week  # noqa: E402
from mealforecast.config import OUTPUTS_DIR, TARGETS  # noqa: E402
from mealforecast.data import last_data_date, load_table  # noqa: E402
from mealforecast.models.registry import ALL_MODELS as MODELS  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--week", required=True, help="hedef haftanin Pazartesi'si, ornek 2026-12-07")
    ap.add_argument("--models", default="all")
    ap.add_argument("--gap-weeks", default="auto")
    ap.add_argument("--final", default="ens_mean", help="ens_mean | ens_top3 | model adi")
    ap.add_argument("--weights-from", default=None, help="ens_top3 icin runs/<kosu>/metrics_long.csv")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    df = load_table()
    M = pd.Timestamp(a.week)
    if M.weekday() != 0:
        sys.exit("--week Pazartesi olmali")
    last = last_data_date(df)
    last_week = last - pd.Timedelta(days=last.weekday())
    gap = max(0, (M - last_week).days // 7 - 1) if a.gap_weeks == "auto" else int(a.gap_weeks)
    print(f"son veri: {last.date()}  hedef hafta: {M.date()}  gap: {gap} hafta")
    models = list(MODELS) if a.models == "all" else a.models.split(",")

    long = []
    for target in TARGETS:
        d = level_features(df, target, gap)
        train = d[(d["date"] <= last) & d["train_ok"] & d["LC"].notna()]
        test = d[(d["week"] == M) & d["rule_open"]]
        if test.empty:
            print(f"{target}: hedef hafta icin acik gun yok")
            continue
        if test["LC"].isna().any():
            sys.exit("seviye ozellikleri bos: egitim verisi yetersiz")
        for name in models:
            p = MODELS[name]().fit(train, target).predict(test)
            long += [dict(date=dt.date(), target=target, model=name, pred=float(v)) for dt, v in zip(test["date"], p)]
    long = pd.DataFrame(long)
    if long.empty:
        sys.exit("tahmin uretilemedi")

    def pick(target):
        g = long[long["target"] == target]
        piv = g.pivot(index="date", columns="model", values="pred")
        if a.final == "ens_mean":
            return piv.mean(axis=1)
        if a.final == "ens_top3":
            if not a.weights_from:
                sys.exit("--final ens_top3 icin --weights-from gerekli")
            m = pd.read_csv(a.weights_from)
            m = m[(m["target"] == target) & (m["gap"] == gap) & (m["subset"] == "normal")
                  & (~m["model"].str.startswith("ens_")) & m["model"].isin(piv.columns)].sort_values("rmse")
            if m.empty:
                sys.exit(f"{a.weights_from} icinde gap={gap} sonucu yok")
            return piv[list(m["model"].head(3))].mean(axis=1)
        return piv[a.final]

    days = pd.date_range(M, M + pd.Timedelta(days=6))
    out = pd.DataFrame({"Tarih": days.strftime("%Y-%m-%d")})
    for target, col in (("ogle", "OgleYemegi"), ("aksam", "AksamYemegi")):
        s = pick(target)
        out[col] = [int(round(s[d.date()])) if d.date() in s.index else 0 for d in days]
    out_dir = Path(a.out) if a.out else OUTPUTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_dir / f"tahmin_{M.date()}.csv", index=False)
    long.to_csv(out_dir / f"tahmin_{M.date()}_tum_modeller.csv", index=False)
    print(out.to_string(index=False))
    print(f"yazildi: {out_dir / f'tahmin_{M.date()}.csv'} (+ tum modeller)")


if __name__ == "__main__":
    main()
