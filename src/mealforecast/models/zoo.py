"""10 model fikri. Hepsi ayni arayuzu kullanir: fit(train, target) / predict(test).

train/test: asof.level_features() ciktisi (y, train_ok, L1, L4, LC, AGE ... sutunlari).
Seviye olcegi LC ("temiz hafta" ortalamasi, yalniz Cuma itibariyla bilinen veriden) kullanilir.
Oran modelleri y/LC ogrenir; boylece donemler arasi seviye farki (ogrenci sayisi, fiyat) azalir.
"""
import warnings

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import PoissonRegressor, RidgeCV
from sklearn.neighbors import KNeighborsRegressor
from sklearn.preprocessing import StandardScaler

from ..data import menu_columns
from .base import BaseModel, Imputer, dow_dummies, feature_list

warnings.filterwarnings("ignore")


def design(df, feats, ratio):
    """Sayisal tasarim matrisi. ratio=True ise seviye sutunlari goreli hale getirilir."""
    X = df[[f for f in feats if f != "dow"]].copy()
    if ratio:
        for c in ("L1", "L4"):
            if c in X:
                X[c] = df[c] / df["LC"]
        if "LC" in X:
            X = X.drop(columns=["LC"])
    return pd.concat([X, dow_dummies(df)], axis=1)


def lgbm(objective="regression", **kw):
    p = dict(objective=objective, n_estimators=300, learning_rate=0.03, num_leaves=8, min_child_samples=15,
             subsample=0.8, subsample_freq=1, colsample_bytree=0.8, reg_lambda=5.0, n_jobs=1, verbose=-1,
             random_state=42)
    p.update(kw)
    return lgb.LGBMRegressor(**p)


# ---------------------------------------------------------------- M01
class AnalogSeasonal(BaseModel):
    """Onceki yillarin ayni donem/'son ders haftasina kalan hafta'/gun oranlarinin ortalamasi x guncel seviye."""
    name = "m01_analog_seasonal"

    def _fit(self, train, y):
        t = train.copy()
        t["r"] = t["y"] / t["LC"]
        self.t = t[["Donem", "SonDers", "dow", "FHZ", "SinavProxy", "r", "date"]].dropna(subset=["r"])

    def _predict(self, test):
        out = []
        for _, row in test.iterrows():
            c = self.t[(self.t.Donem == row.Donem) & (self.t.SonDers == row.SonDers) & (self.t.dow == row.dow)]
            c = c[(row.date - c.date).dt.days > 200]  # onceki akademik yillar
            if len(c):
                c2 = c[(c.FHZ == row.FHZ) & (c.SinavProxy == row.SinavProxy)]
                r = (c2 if len(c2) else c).r.mean()
            else:
                c = self.t[(self.t.dow == row.dow) & (self.t.FHZ == row.FHZ) & (self.t.SinavProxy == row.SinavProxy)]
                r = c.r.mean() if len(c) else self.t[self.t.dow == row.dow].r.mean()
            out.append(row.LC * r)
        return out


# ---------------------------------------------------------------- M02
class PersistenceDow(BaseModel):
    """Son iki bilinen haftanin ayni gun ortalamasi (saf devamlilik, taban cizgisi)."""
    name = "m02_persistence_dow"

    def _fit(self, train, y):
        self.t = train[["date", "dow", "y"]]

    def _predict(self, test):
        out = []
        for _, row in test.iterrows():
            c = self.t[self.t.dow == row.dow].sort_values("date").tail(2)
            out.append(c["y"].mean() if len(c) else self.t["y"].mean())
        return out


# ---------------------------------------------------------------- M03
class RidgeRatio(BaseModel):
    """Oran hedefi uzerinde standartlastirilmis Ridge regresyonu."""
    name = "m03_ridge_ratio"

    def _fit(self, train, y):
        X = design(train, self.feats, True)
        self.cols = X.columns
        self.imp = Imputer().fit(X)
        Xs = self.imp.transform(X)
        self.sc = StandardScaler().fit(Xs)
        self.m = RidgeCV(alphas=[0.3, 1, 3, 10, 30, 100, 300]).fit(self.sc.transform(Xs), self.ratio(train))

    def _predict(self, test):
        X = design(test, self.feats, True).reindex(columns=self.cols, fill_value=0)
        r = self.m.predict(self.sc.transform(self.imp.transform(X)))
        return r * test["LC"].to_numpy()


# ---------------------------------------------------------------- M04
class PoissonGLM(BaseModel):
    """Poisson GLM: oran hedefi, agirlik = LC (offset esdegeri), log-link."""
    name = "m04_poisson_glm"

    def _fit(self, train, y):
        X = design(train, self.feats, True)
        self.cols = X.columns
        self.imp = Imputer().fit(X)
        Xs = self.imp.transform(X)
        self.sc = StandardScaler().fit(Xs)
        self.m = PoissonRegressor(alpha=1.0, max_iter=2000).fit(
            self.sc.transform(Xs), self.ratio(train), sample_weight=train["LC"].to_numpy())

    def _predict(self, test):
        X = design(test, self.feats, True).reindex(columns=self.cols, fill_value=0)
        return self.m.predict(self.sc.transform(self.imp.transform(X))) * test["LC"].to_numpy()


# ---------------------------------------------------------------- M05
class LGBMRaw(BaseModel):
    """LightGBM, ham hedef (seviye ozellikleri L1/L4/LC girdi olarak)."""
    name = "m05_lgbm_raw"

    def _fit(self, train, y):
        self.m = lgbm().fit(train[self.feats], y)

    def _predict(self, test):
        return self.m.predict(test[self.feats])


# ---------------------------------------------------------------- M06
class LGBMRatio(BaseModel):
    """LightGBM, oran hedefi (y/LC), tahmin LC ile carpilir."""
    name = "m06_lgbm_ratio"
    uses_ratio = True

    def _fit(self, train, y):
        X = design(train, self.feats, True)
        self.cols = X.columns
        self.m = lgbm().fit(X, self.ratio(train))

    def _predict(self, test):
        X = design(test, self.feats, True).reindex(columns=self.cols, fill_value=0)
        return self.m.predict(X) * test["LC"].to_numpy()


# ---------------------------------------------------------------- M07
class LGBMPoisson(BaseModel):
    """LightGBM, Poisson amac fonksiyonu (sayim verisi), ham hedef."""
    name = "m07_lgbm_poisson"

    def _fit(self, train, y):
        self.m = lgbm("poisson").fit(train[self.feats], y)

    def _predict(self, test):
        return self.m.predict(test[self.feats])


# ---------------------------------------------------------------- M08
class ExtraTreesRatio(BaseModel):
    """ExtraTrees (rastgele agaclar), oran hedefi; kucuk veride daha kararli olabilir."""
    name = "m08_extratrees_ratio"

    def _fit(self, train, y):
        X = design(train, self.feats, True)
        self.cols = X.columns
        self.imp = Imputer().fit(X)
        self.m = ExtraTreesRegressor(n_estimators=400, min_samples_leaf=3, max_features=0.6, n_jobs=1,
                                     random_state=self.seed).fit(self.imp.transform(X), self.ratio(train))

    def _predict(self, test):
        X = design(test, self.feats, True).reindex(columns=self.cols, fill_value=0)
        return self.m.predict(self.imp.transform(X)) * test["LC"].to_numpy()


# ---------------------------------------------------------------- M09
WEEK_COLS = ["SonDers", "DonemHaftasi", "FHZ", "SinavProxy", "HaftaTatilGunu", "HaftaHamleMax",
             "HaftaYagisToplam", "HaftaTMaxOrt", "Fiyat_Evre", "is_guz", "AraSinavGirdi", "FinalSinavGirdi"]


class TwoStage(BaseModel):
    """Iki asamali: (1) hafta seviyesi orani (Ridge) x (2) hafta ici gun sekli (LightGBM)."""
    name = "m09_two_stage"

    def _wk(self, df):
        g = df.groupby("week")
        w = g[WEEK_COLS].mean()
        w["L1r"] = g["L1"].first() / g["LC"].first()
        w["L4r"] = g["L4"].first() / g["LC"].first()
        w["AGE"] = g["AGE"].first()
        w["LC"] = g["LC"].first()
        return w

    def _fit(self, train, y):
        w = self._wk(train)
        g = train.groupby("week")["y"]
        w["wmean"] = g.mean()
        w["n"] = g.size()
        w = w[w["n"] >= 3]
        self.wcols = [c for c in w.columns if c not in ("wmean", "n", "LC")]
        self.imp = Imputer().fit(w[self.wcols])
        self.sc = StandardScaler().fit(self.imp.transform(w[self.wcols]))
        self.w_model = RidgeCV(alphas=[1, 3, 10, 30, 100, 300]).fit(
            self.sc.transform(self.imp.transform(w[self.wcols])), (w["wmean"] / w["LC"]).to_numpy())
        # gun sekli
        t = train.copy()
        t["wmean"] = t["week"].map(w["wmean"])
        t = t[t["wmean"].notna()]
        self.shape_feats = [c for c in ["KopruGunu", "TatilSonrasiIlkGun", "TatilOncesiSonGun", "FHZ", "SinavProxy",
                                        "Hava_TMax", "Hava_Yagis_mm", "Hava_Hamle", "Hava_Kar_cm"] if c in t.columns] \
            + menu_columns(t, self.target)
        Xs = pd.concat([t[self.shape_feats], dow_dummies(t)], axis=1)
        self.scols = Xs.columns
        self.s_model = lgbm(n_estimators=200, num_leaves=6).fit(Xs, (t["y"] / t["wmean"]).to_numpy())

    def _predict(self, test):
        w = self._wk(test)
        what = pd.Series(self.w_model.predict(self.sc.transform(self.imp.transform(w[self.wcols]))), index=w.index) * w["LC"]
        Xs = pd.concat([test[self.shape_feats], dow_dummies(test)], axis=1).reindex(columns=self.scols, fill_value=0)
        s = pd.Series(self.s_model.predict(Xs), index=test.index)
        s = s / s.groupby(test["week"]).transform("mean")
        return (test["week"].map(what) * s).to_numpy()


# ---------------------------------------------------------------- M10
class KNNAnalog(BaseModel):
    """Benzer gunler (takvim + hava) uzerinden k-en yakin komsu, oran hedefi."""
    name = "m10_knn_analog"

    SEL = ["SonDers", "DonemHaftasi", "FHZ", "SinavProxy", "Hava_Hamle", "Hava_Yagis_mm", "Hava_TMax", "KopruGunu"]
    W = {"FHZ": 2.0, "SinavProxy": 2.0, "SonDers": 1.5}

    def _mat(self, df):
        X = df[[c for c in self.SEL if c in df.columns]].copy()
        X = pd.concat([X, dow_dummies(df) * 1.0], axis=1)
        return X

    def _fit(self, train, y):
        X = self._mat(train)
        self.cols = X.columns
        self.imp = Imputer().fit(X)
        self.sc = StandardScaler().fit(self.imp.transform(X))
        self.w = np.array([self.W.get(c, 1.0) * (2.5 if c.startswith("dow_") else 1.0) for c in self.cols])
        self.m = KNeighborsRegressor(n_neighbors=8, weights="distance").fit(
            self.sc.transform(self.imp.transform(X)) * self.w, self.ratio(train))

    def _predict(self, test):
        X = self._mat(test).reindex(columns=self.cols, fill_value=0)
        return self.m.predict(self.sc.transform(self.imp.transform(X)) * self.w) * test["LC"].to_numpy()


MODELS = {c.name: c for c in [AnalogSeasonal, PersistenceDow, RidgeRatio, PoissonGLM, LGBMRaw, LGBMRatio,
                              LGBMPoisson, ExtraTreesRatio, TwoStage, KNNAnalog]}
