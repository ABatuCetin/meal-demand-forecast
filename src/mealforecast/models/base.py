"""Model taban sinifi ve ortak yardimcilar."""
import numpy as np
import pandas as pd

from ..config import (CAL_FEATURES, ENROLL_FEATURES, LEVEL_FEATURES, PRICE_FEATURES, WEEK_FEATURES,
                      WX_FEATURES)
from ..data import menu_columns


def feature_list(df, target, weather=True, price=True, menu=True, enroll=True, level=True, week=True):
    f = list(CAL_FEATURES)
    if week:
        f += WEEK_FEATURES
    if weather:
        f += WX_FEATURES
    if price:
        f += PRICE_FEATURES
    if enroll:
        f += ENROLL_FEATURES
    if menu:
        f += menu_columns(df, target)
    if level:
        f += LEVEL_FEATURES
    return [c for c in f if c in df.columns]


def dow_dummies(df):
    d = pd.get_dummies(df["dow"].astype(int), prefix="dow").reindex(columns=[f"dow_{i}" for i in range(5)], fill_value=0)
    return d.astype(float)


class Imputer:
    """Medyan ile doldurur (egitim medyani), eksik bayragi eklemez."""

    def fit(self, X):
        self.med = X.median(numeric_only=True)
        return self

    def transform(self, X):
        return X.fillna(self.med).fillna(0.0)


class BaseModel:
    name = "base"
    uses_ratio = False  # hedef y/LC mi

    def __init__(self, seed=42):
        self.seed = seed

    # alt siniflar: _fit(train, y), _predict(test)
    def fit(self, train, target):
        self.target = target
        self.feats = feature_list(train, target)
        y = train["y"].to_numpy(float)
        self._fit(train, y)
        return self

    def predict(self, test):
        p = np.asarray(self._predict(test), float)
        return np.clip(p, 0, None)

    def _fit(self, train, y):
        raise NotImplementedError

    def _predict(self, test):
        raise NotImplementedError

    # ortak: oran hedefi
    @staticmethod
    def ratio(train):
        return (train["y"] / train["LC"]).to_numpy(float)
