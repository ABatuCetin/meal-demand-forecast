"""Opsiyonel ileri modeller. Kutuphane/agirliklar yoksa model fit sirasinda hata verir ve kosu o gorevi atlar.

m21_tabpfn_ratio: TabPFN (kucuk tablolar icin onceden egitilmis tablo transformeri). Kurulum: pip install tabpfn
(torch gerekir; agirliklar ilk kullanimda indirilir, lisans/kimlik dogrulamasi gerekebilir). DENENMEDI (yerelde torch yok);
sunucuda calisiyorsa raporda gorunur, calismiyorsa gorev 'HATA' olarak loglanir ve diger modeller etkilenmez.
"""
import numpy as np

from .base import BaseModel, Imputer
from .zoo import design


class TabPFNRatio(BaseModel):
    name = "m21_tabpfn_ratio"

    def _fit(self, train, y):
        from tabpfn import TabPFNRegressor  # noqa
        X = design(train, self.feats, True)
        self.cols = X.columns
        self.imp = Imputer().fit(X)
        self.m = TabPFNRegressor()
        self.m.fit(self.imp.transform(X).to_numpy(float), self.ratio(train))

    def _predict(self, test):
        X = design(test, self.feats, True).reindex(columns=self.cols, fill_value=0)
        return np.asarray(self.m.predict(self.imp.transform(X).to_numpy(float))) * test["LC"].to_numpy()


OPTIONAL = {TabPFNRatio.name: TabPFNRatio}
