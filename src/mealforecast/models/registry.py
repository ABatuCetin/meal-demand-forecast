"""Tum modellerin kaydi. Cekirdek 20 model + opsiyonel ileri modeller (kurulu degilse atlanir)."""
from .optional import OPTIONAL
from .zoo import MODELS as _A
from .zoo2 import MODELS as _B

MODELS = {**_A, **_B}          # 20 cekirdek model
ALL_MODELS = {**MODELS, **OPTIONAL}

# Yaklasik maliyet sirasi (ucuzdan pahaliya) - sirali kosuda bu siraya uyulur
ORDER = [
    "m02_persistence_dow", "m01_analog_seasonal", "m20_ets_level_dow", "m03_ridge_ratio", "m14_ridge_targetweek_weighted",
    "m10_knn_analog", "m18_kernel_nw_ratio", "m09_two_stage", "m04_poisson_glm", "m15_svr_rbf_ratio",
    "m05_lgbm_raw", "m06_lgbm_ratio", "m07_lgbm_poisson", "m17_lgbm_quantile_median", "m13_lgbm_targetweek_weighted",
    "m08_extratrees_ratio", "m11_catboost_ratio", "m16_mlp_ensemble_ratio", "m12_gaussian_process_ratio",
    "m19_stacking_ts", "m21_tabpfn_ratio",
]
