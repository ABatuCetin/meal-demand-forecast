"""Metrikler ve topluluk (ensemble) modelleri."""
import numpy as np
import pandas as pd

SUBSETS = {
    "tum": lambda d: np.ones(len(d), bool),
    "normal": lambda d: d["normal"].to_numpy(),
    "hedef_benzeri_siki": lambda d: d["tl_strict"].to_numpy(),
    "hedef_benzeri_genis": lambda d: d["tl_broad"].to_numpy(),
    "hedef_benzeri_genis_normal": lambda d: (d["tl_broad"] & d["normal"]).to_numpy(),
}


def rmse(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float)
    return float(np.sqrt(np.mean((y - p) ** 2))) if len(y) else np.nan


def metrics_table(pred):
    rows = []
    for (target, gap, model), g in pred.groupby(["target", "gap", "model"]):
        for name, f in SUBSETS.items():
            s = g[f(g)]
            if s.empty:
                continue
            err = s["pred"] - s["y"]
            rows.append(dict(target=target, gap=gap, model=model, subset=name, n=len(s),
                             n_weeks=s["week"].nunique(), rmse=rmse(s["y"], s["pred"]),
                             mae=float(np.mean(np.abs(err))), bias=float(np.mean(err)),
                             mape=float(np.mean(np.abs(err) / s["y"].clip(lower=1)) * 100)))
    return pd.DataFrame(rows)


def add_ensembles(pred, min_prev_folds=8, top_k=3):
    """Taban modellerin tahminlerinden topluluk tahminleri uretir.

    ens_mean: tum modellerin ortalamasi.
    ens_top3_trailing / ens_invmse_trailing: AĞIRLIKLAR yalniz o haftadan ONCEKI haftalarin hatasindan hesaplanir.
    """
    base = pred[~pred["model"].str.startswith("ens_")]
    outs = []
    for (target, gap), g in base.groupby(["target", "gap"]):
        key = ["date", "week", "dow", "y", "Donem", "SonDers", "DonemHaftasi", "normal", "tl_strict", "tl_broad"]
        P = g.pivot_table(index=key, columns="model", values="pred", aggfunc="first").reset_index()
        models = [c for c in P.columns if c not in key]
        P = P.dropna(subset=models, how="any").sort_values("date").reset_index(drop=True)
        if P.empty:
            continue
        weeks = sorted(P["week"].unique())
        e_mean, e_top, e_inv = [], [], []
        for M in weeks:
            cur = P["week"] == M
            prev = P[P["week"] < M]
            x = P.loc[cur, models].to_numpy()
            mean = x.mean(axis=1)
            if prev["week"].nunique() >= min_prev_folds:
                mse = ((prev[models].to_numpy() - prev[["y"]].to_numpy()) ** 2).mean(axis=0)
                top = np.argsort(mse)[:top_k]
                w = 1.0 / np.maximum(mse, 1e-9)
                top_p = x[:, top].mean(axis=1)
                inv_p = (x * (w / w.sum())).sum(axis=1)
            else:
                top_p = inv_p = mean
            e_mean.append(pd.Series(mean, index=P.index[cur]))
            e_top.append(pd.Series(top_p, index=P.index[cur]))
            e_inv.append(pd.Series(inv_p, index=P.index[cur]))
        for name, parts in (("ens_mean", e_mean), ("ens_top3_trailing", e_top), ("ens_invmse_trailing", e_inv)):
            r = P[key].copy()
            r["pred"] = pd.concat(parts).reindex(P.index).to_numpy()
            r["model"], r["target"], r["gap"], r["n_train"] = name, target, gap, np.nan
            outs.append(r)
    return pd.concat([pred] + outs, ignore_index=True) if outs else pred


def restrict_common(pred):
    """Tum modellerin (topluluklar dahil) ortak tahmin ettigi satirlarla sinirlar -> adil karsilastirma."""
    n_models = pred.groupby(["target", "gap"])["model"].nunique().rename("nm")
    cnt = pred.groupby(["target", "gap", "date"])["model"].nunique().rename("c").reset_index()
    cnt = cnt.merge(n_models.reset_index(), on=["target", "gap"])
    ok = cnt[cnt["c"] == cnt["nm"]][["target", "gap", "date"]]
    return pred.merge(ok, on=["target", "gap", "date"], how="inner")
