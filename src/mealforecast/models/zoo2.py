"""Model fikirleri 11-20 (daha egzotik / ileri). Arayuz zoo.py ile ayni.

HEDEF HAFTA ODAKLI olanlar: m13, m14 (egitim orneklerini test haftasina benzerlige gore agirliklar),
m01/m09/m19/m20 (analog hafta, hafta duzeyi + gun sekli, yigma, zaman serisi ayrisimi).
Agir kutuphaneler (catboost, statsmodels) fonksiyon icinde ice aktarilir; yoksa model atlanir.
"""
import warnings

import numpy as np
import pandas as pd
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel, RBF, WhiteKernel
from sklearn.linear_model import LinearRegression, RidgeCV
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR

from .base import BaseModel, Imputer, dow_dummies
from .zoo import (AnalogSeasonal, ExtraTreesRatio, KNNAnalog, LGBMRatio, RidgeRatio, design, lgbm)

warnings.filterwarnings("ignore")


class _RatioMatrixModel(BaseModel):
    """Yardimci: oran hedefi + imputer + olcekleyici ortak iskeleti."""

    def _prep_fit(self, train):
        X = design(train, self.feats, True)
        self.cols = X.columns
        self.imp = Imputer().fit(X)
        Xi = self.imp.transform(X)
        self.sc = StandardScaler().fit(Xi)
        return self.sc.transform(Xi)

    def _prep(self, test):
        X = design(test, self.feats, True).reindex(columns=self.cols, fill_value=0)
        return self.sc.transform(self.imp.transform(X))


# ---------------------------------------------------------------- M11
class CatBoostRatio(BaseModel):
    """CatBoost (simetrik agaclar, kucuk veride guclu duzenleme), oran hedefi."""
    name = "m11_catboost_ratio"

    def _fit(self, train, y):
        from catboost import CatBoostRegressor
        X = design(train, self.feats, True)
        self.cols = X.columns
        self.m = CatBoostRegressor(iterations=400, depth=4, learning_rate=0.05, l2_leaf_reg=5, loss_function="RMSE",
                                   thread_count=1, verbose=0, random_seed=self.seed, allow_writing_files=False)
        self.m.fit(X, self.ratio(train))

    def _predict(self, test):
        X = design(test, self.feats, True).reindex(columns=self.cols, fill_value=0)
        return self.m.predict(X) * test["LC"].to_numpy()


# ---------------------------------------------------------------- M12
class GaussianProcessRatio(_RatioMatrixModel):
    """Gauss sureci regresyonu (RBF + gurultu), oran hedefi; belirsizligi kendi ogrenir."""
    name = "m12_gaussian_process_ratio"

    def _fit(self, train, y):
        Xs = self._prep_fit(train)
        r = self.ratio(train)
        self.mu = r.mean()
        k = ConstantKernel(0.1, (1e-3, 10)) * RBF(length_scale=8.0, length_scale_bounds=(1.0, 100.0)) \
            + WhiteKernel(0.01, (1e-5, 1.0))
        self.m = GaussianProcessRegressor(kernel=k, normalize_y=False, n_restarts_optimizer=0, random_state=self.seed)
        self.m.fit(Xs, r - self.mu)

    def _predict(self, test):
        return (self.m.predict(self._prep(test)) + self.mu) * test["LC"].to_numpy()


# ---------------------------------------------------------------- M13 / M14 (hedef hafta agirlikli)
def week_similarity_weights(train, test):
    """Egitim satirlarinin, test haftasina (Donem, son ders haftasina kalan hafta) benzerlik agirligi."""
    d0 = test["Donem"].iloc[0]
    s0 = test["SonDers"].iloc[0]
    same = (train["Donem"] == d0).to_numpy()
    close = same & (np.abs(train["SonDers"].to_numpy(float) - s0) <= 1)
    return 1.0 + 1.0 * same + 3.0 * close


class LGBMTargetWeekWeighted(BaseModel):
    """LightGBM (oran) - egitim orneklerini test haftasina benzerlige gore 1x/2x/5x agirliklar (tahmin aninda yeniden egitir)."""
    name = "m13_lgbm_targetweek_weighted"

    def _fit(self, train, y):
        self.train = train

    def _predict(self, test):
        tr = self.train
        X = design(tr, self.feats, True)
        m = lgbm().fit(X, self.ratio(tr), sample_weight=week_similarity_weights(tr, test))
        Xt = design(test, self.feats, True).reindex(columns=X.columns, fill_value=0)
        return m.predict(Xt) * test["LC"].to_numpy()


class RidgeTargetWeekWeighted(_RatioMatrixModel):
    """Ridge (oran) - hedef haftaya benzer donem/hafta orneklerine daha fazla agirlik."""
    name = "m14_ridge_targetweek_weighted"

    def _fit(self, train, y):
        self.train = train

    def _predict(self, test):
        tr = self.train
        Xs = self._prep_fit(tr)
        m = RidgeCV(alphas=[0.3, 1, 3, 10, 30, 100, 300]).fit(Xs, self.ratio(tr),
                                                             sample_weight=week_similarity_weights(tr, test))
        return m.predict(self._prep(test)) * test["LC"].to_numpy()


# ---------------------------------------------------------------- M15
class SVRRatio(_RatioMatrixModel):
    """Destek vektor regresyonu (RBF cekirdek), oran hedefi."""
    name = "m15_svr_rbf_ratio"

    def _fit(self, train, y):
        Xs = self._prep_fit(train)
        r = self.ratio(train)
        self.mu = r.mean()
        self.m = SVR(kernel="rbf", C=2.0, epsilon=0.03, gamma="scale").fit(Xs, r - self.mu)

    def _predict(self, test):
        return (self.m.predict(self._prep(test)) + self.mu) * test["LC"].to_numpy()


# ---------------------------------------------------------------- M16
class MLPEnsembleRatio(_RatioMatrixModel):
    """Kucuk sinir agi (5 tohum ortalamasi), oran hedefi, L2 duzenleme."""
    name = "m16_mlp_ensemble_ratio"

    def _fit(self, train, y):
        Xs = self._prep_fit(train)
        r = self.ratio(train)
        self.mu = r.mean()
        self.ms = [MLPRegressor(hidden_layer_sizes=(32, 16), alpha=1e-2, learning_rate_init=3e-3, max_iter=600,
                                random_state=self.seed + i).fit(Xs, r - self.mu) for i in range(5)]

    def _predict(self, test):
        Xs = self._prep(test)
        return (np.mean([m.predict(Xs) for m in self.ms], axis=0) + self.mu) * test["LC"].to_numpy()


# ---------------------------------------------------------------- M17
class LGBMQuantileMedian(BaseModel):
    """LightGBM medyan (kuantil 0.5) regresyonu, oran hedefi: aykiri gunlere dayanikli."""
    name = "m17_lgbm_quantile_median"

    def _fit(self, train, y):
        X = design(train, self.feats, True)
        self.cols = X.columns
        self.m = lgbm("quantile", alpha=0.5, n_estimators=400).fit(X, self.ratio(train))

    def _predict(self, test):
        X = design(test, self.feats, True).reindex(columns=self.cols, fill_value=0)
        return self.m.predict(X) * test["LC"].to_numpy()


# ---------------------------------------------------------------- M18
class KernelNW(_RatioMatrixModel):
    """Nadaraya-Watson cekirdek regresyonu; bant genisligi her test gunu icin 15. komsu mesafesi (uyarlanabilir)."""
    name = "m18_kernel_nw_ratio"
    SEL = ["SonDers", "DonemHaftasi", "FHZ", "SinavProxy", "Hava_Hamle", "Hava_Yagis_mm", "Hava_TMax", "KopruGunu",
           "HaftaTatilGunu"]

    def _mat(self, df):
        X = df[[c for c in self.SEL if c in df.columns]].copy()
        return pd.concat([X, dow_dummies(df) * 1.0], axis=1)

    def _fit(self, train, y):
        X = self._mat(train)
        self.cols = X.columns
        self.imp = Imputer().fit(X)
        self.sc = StandardScaler().fit(self.imp.transform(X))
        self.w = np.array([2.0 if c.startswith("dow_") else (2.0 if c in ("FHZ", "SinavProxy", "SonDers") else 1.0)
                           for c in self.cols])
        self.Xtr = self.sc.transform(self.imp.transform(X)) * self.w
        self.r = self.ratio(train)

    def _predict(self, test):
        X = self._mat(test).reindex(columns=self.cols, fill_value=0)
        Z = self.sc.transform(self.imp.transform(X)) * self.w
        out = []
        for z in Z:
            d2 = ((self.Xtr - z) ** 2).sum(axis=1)
            h2 = max(np.partition(d2, min(14, len(d2) - 1))[min(14, len(d2) - 1)], 1e-6)
            w = np.exp(-d2 / (2 * h2))
            out.append((w * self.r).sum() / w.sum())
        return np.array(out) * test["LC"].to_numpy()


# ---------------------------------------------------------------- M19
class StackingTS(BaseModel):
    """Zaman sirali yigma (stacking): 5 taban model, OOF tahminleri kronolojik bloklardan, meta = negatif olmayan dogrusal."""
    name = "m19_stacking_ts"
    K = 4

    def _bases(self):
        mk = [RidgeRatio, KNNAnalog, AnalogSeasonal, LGBMRatio, ExtraTreesRatio]
        return [c(self.seed) for c in mk]

    def _fit_bases(self, train):
        out = []
        for b in self._bases():
            if isinstance(b, LGBMRatio):
                b._small = True
            out.append(b.fit(train, self.target))
        return out

    def _fit(self, train, y):
        weeks = np.array(sorted(train["week"].unique()))
        self.fallback = False
        if len(weeks) < 3 * self.K:
            self.fallback = True
        else:
            chunks = np.array_split(weeks, self.K)
            P, T = [], []
            for k in range(1, self.K):
                tr = train[train["week"].isin(np.concatenate(chunks[:k]))]
                te = train[train["week"].isin(chunks[k])]
                if len(tr) < 60 or te.empty:
                    continue
                bs = self._fit_bases(tr)
                P.append(np.column_stack([b.predict(te) for b in bs]))
                T.append(te["y"].to_numpy(float))
            if not P:
                self.fallback = True
            else:
                P, T = np.vstack(P), np.concatenate(T)
                self.meta = LinearRegression(positive=True, fit_intercept=False).fit(P, T)
        self.bases = self._fit_bases(train)

    def _predict(self, test):
        P = np.column_stack([b.predict(test) for b in self.bases])
        if self.fallback:
            return P.mean(axis=1)
        w = self.meta.coef_
        if w.sum() <= 0:
            return P.mean(axis=1)
        return P @ w


# ---------------------------------------------------------------- M20
class ETSLevelDow(BaseModel):
    """Klasik zaman serisi ayrisimi: temiz hafta seviyesi icin Holt (sonumlenmis trend) ETS x hafta-bayrak etkisi x gun carpani."""
    name = "m20_ets_level_dow"

    def _fit(self, train, y):
        g = train.groupby("week")
        w = pd.DataFrame({"wmean": g["y"].mean(), "n": g.size(), "fhz": g["FHZ"].max(), "sinav": g["SinavProxy"].max(),
                          "tatil": g["HaftaTatilGunu"].max(), "LC": g["LC"].first()})
        clean = w[(w["n"] >= 4) & (w["fhz"] == 0) & (w["sinav"] == 0) & (w["tatil"] == 0)]
        self.last_clean = clean.index.max() if len(clean) else w.index.max()
        s = (clean if len(clean) >= 8 else w)["wmean"]
        s = s.reindex(pd.date_range(s.index.min(), s.index.max(), freq="7D")).interpolate()
        self.series = s
        # hafta bayrak etkisi: hafta ortalamasi / o haftanin LC'si (bayrak kombinasyonuna gore)
        w["rel"] = w["wmean"] / w["LC"]
        w["key"] = list(zip(w["fhz"], w["sinav"], (w["tatil"] > 0).astype(int)))
        self.wf = w.groupby("key")["rel"].mean().to_dict()
        # gun carpani: gun degeri / o haftanin ortalamasi
        t = train.copy()
        t["wm"] = t["week"].map(w["wmean"])
        t["sh"] = t["y"] / t["wm"]
        self.dowf = t.groupby("dow")["sh"].mean().to_dict()
        self.shape_key = t.groupby(["dow", "FHZ", "SinavProxy"])["sh"].mean().to_dict()
        self.LC_last = w["LC"].iloc[-1]

    def _level(self, M):
        from statsmodels.tsa.holtwinters import ExponentialSmoothing
        h = max(1, int(round((M - self.series.index[-1]).days / 7)))
        try:
            fit = ExponentialSmoothing(self.series.to_numpy(), trend="add", damped_trend=True,
                                       initialization_method="estimated").fit()
            return float(fit.forecast(h)[-1])
        except Exception:
            return float(self.series.iloc[-4:].mean())

    def _predict(self, test):
        out = []
        cache = {}
        for _, r in test.iterrows():
            M = r["week"]
            if M not in cache:
                cache[M] = self._level(M)
            key = (r["FHZ"], r["SinavProxy"], int(r["HaftaTatilGunu"] > 0))
            wf = self.wf.get(key, self.wf.get((0, 0, 0), 1.0))
            sh = self.shape_key.get((r["dow"], r["FHZ"], r["SinavProxy"]), self.dowf.get(r["dow"], 1.0))
            out.append(cache[M] * wf * sh)
        return out


MODELS = {c.name: c for c in [CatBoostRatio, GaussianProcessRatio, LGBMTargetWeekWeighted, RidgeTargetWeekWeighted,
                              SVRRatio, MLPEnsembleRatio, LGBMQuantileMedian, KernelNW, StackingTS, ETSLevelDow]}
