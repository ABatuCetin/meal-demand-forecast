"""Ozellik tablosunu yukler ve model icin turetilmis sutunlar ekler."""
import numpy as np
import pandas as pd

from .config import FEATURES_CSV, MIN_OPEN, OPEN_TYPES, TARGETS

RENAME = {
    "Tarih": "date",
    "SonDersHaftasinaKalanHafta": "SonDers",
    "FinaleKalanHafta": "FinaleKalan",
    "FHZ_CalismaHaftasi": "FHZ",
    "SinavHaftasiProxy": "SinavProxy",
}


def load_table(path=FEATURES_CSV):
    df = pd.read_csv(path, encoding="utf-8-sig", parse_dates=["Tarih"]).rename(columns=RENAME)
    df = df.sort_values("date").reset_index(drop=True)
    df["dow"] = df["date"].dt.weekday
    df["week"] = df["date"] - pd.to_timedelta(df["dow"], unit="D")
    df["is_guz"] = (df["Donem"] == "Güz").astype(int)
    df["VeriUyarisi"] = df["VeriUyarisi"].fillna("")

    # yemekhanenin acik olmasi beklenen gunler (kural: tahmin aninda bilinir)
    df["rule_open"] = (
        (df["dow"] < 5) & (df["ResmiTatil"] == 0) & (df["Arefe"] == 0)
        & df["AkademikGunTipi"].isin(OPEN_TYPES)
    )
    # anormal gunler: kart kesintisi, kampus kapanisi, Valilik, boykot (egitimden maskelenir)
    df["anom"] = (
        (df["VeriUyarisi"] != "")
        | (df["Olay_KampusKapanisi"] == 1) | (df["Olay_Valilik_AKOM"] == 1) | (df["Olay_Boykot_Eylem"] == 1)
    )
    for t, col in TARGETS.items():
        df[f"y_{t}"] = pd.to_numeric(df[col], errors="coerce")
        df[f"train_ok_{t}"] = (
            df["rule_open"] & df[f"y_{t}"].notna() & (df[f"y_{t}"] > MIN_OPEN[t]) & ~df["anom"]
            & (df["date"] >= "2023-10-01")
        )

    # hafta duzeyi toplulastirmalar (hafta ici bilinen ozellikler: tatil sayisi, hava)
    wk = df[df["dow"] < 5].groupby("week")
    df["HaftaTatilGunu"] = df["week"].map(wk.apply(lambda g: int(((g["ResmiTatil"] == 1) | (g["Arefe"] == 1)).sum())))
    df["HaftaHamleMax"] = df["week"].map(wk["Hava_Hamle"].max())
    df["HaftaYagisToplam"] = df["week"].map(wk["Hava_Yagis_mm"].sum(min_count=1))
    df["HaftaTMaxOrt"] = df["week"].map(wk["Hava_TMax"].mean())
    return df


def menu_columns(df, target):
    pre = "menu_ogle_" if target == "ogle" else "menu_aksam_"
    return [c for c in df.columns if c.startswith(pre)] + ["menu_vegan_var"]


def last_data_date(df):
    """Hedeflerden en az biri dolu olan son gun."""
    m = df["y_ogle"].notna() | df["y_aksam"].notna()
    return df.loc[m, "date"].max()
