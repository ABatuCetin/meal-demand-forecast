"""'Cuma itibariyla bilinen' seviye ozellikleri (sizinti olmadan).

Hedef hafta M icin son bilinen hafta: M - (gap+1) hafta. gap = son bilinen veri ile hedef
hafta arasindaki tam bos hafta sayisi. Her satirin seviye ozellikleri YALNIZ kendi
kesim tarihine kadar olan veriden hesaplanir; boylece egitim ve tahmin ayni kosulda olur.
"""
import numpy as np
import pandas as pd


def weekly_table(df, target):
    """Hafta basina: normal gunlerin ortalamasi, normal gun sayisi, 'temiz hafta' bayragi."""
    y, ok = f"y_{target}", f"train_ok_{target}"
    d = df[df[ok]]
    g = d.groupby("week")[y].agg(["mean", "count"]).rename(columns={"mean": "wmean", "count": "n"})
    flags = df.groupby("week").agg(fhz=("FHZ", "max"), sinav=("SinavProxy", "max"), tatil=("HaftaTatilGunu", "max"))
    w = g.join(flags, how="left")
    w["clean"] = (w["n"] >= 4) & (w["fhz"] == 0) & (w["sinav"] == 0) & (w["tatil"] == 0)
    return w.sort_index()


def level_features(df, target, gap_weeks):
    """Her hafta (Pazartesi) icin L1, L4, LC, AGE; satirlara map edilir."""
    w = weekly_table(df, target)
    w = w[w["n"] >= 2]
    weeks = sorted(df["week"].unique())
    rows = {}
    for M in weeks:
        M = pd.Timestamp(M)
        last_known = M - pd.Timedelta(weeks=gap_weeks + 1)
        k = w[w.index <= last_known]
        if k.empty:
            rows[M] = (np.nan, np.nan, np.nan, np.nan)
            continue
        l1 = k["wmean"].iloc[-1]
        l4 = k["wmean"].iloc[-4:].mean()
        kc = k[k["clean"]]
        lc = kc["wmean"].iloc[-4:].mean() if len(kc) else l4
        age = (M - k.index[-1]).days / 7.0
        rows[M] = (l1, l4, lc, age)
    lv = pd.DataFrame.from_dict(rows, orient="index", columns=["L1", "L4", "LC", "AGE"])
    out = df.copy()
    for c in lv.columns:
        out[c] = out["week"].map(lv[c])
    out["y"] = out[f"y_{target}"]
    out["train_ok"] = out[f"train_ok_{target}"]
    return out
