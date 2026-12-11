# Model performans raporu

```
zaman: 2026-12-03T01:44:21
commit: 4fa1a8c
n_model: 20
models: ens_invmse_trailing,ens_mean,ens_top3_trailing,m01_analog_seasonal,m02_persistence_dow,m03_ridge_ratio,m04_poisson_glm,m05_lgbm_raw,m06_lgbm_ratio,m07_lgbm_poisson,m08_extratrees_ratio,m09_two_stage,m10_knn_analog,m11_catboost_ratio,m12_gaussian_process_ratio,m13_lgbm_targetweek_weighted,m14_ridge_targetweek_weighted,m15_svr_rbf_ratio,m16_mlp_ensemble_ratio,m17_lgbm_quantile_median,m18_kernel_nw_ratio,m19_stacking_ts,m20_ets_level_dow
targets: ogle,aksam
gap_weeks: 3,0
first_test: 2024-02-26
max_folds: None
n_jobs: 1
sure_sn: 2312
python: 3.12.3
host: ubuntu-8gb-fsn1-2
```

Tum modeller ayni satirlar uzerinde karsilastirilir (ortak tahmin edilen gunler).
- `tum`: geriye donuk testteki tum yemekhane-acik-kural gunleri (kapanis/ariza gunleri dahil)
- `normal`: kapanis, kart kesintisi, boykot ve hedef<esik gunleri haric
- `hedef_benzeri_siki`: Guz, son ders haftasina 1 hafta kala (hedef hafta tipi; yilda 1 hafta -> az ornek!)
- `hedef_benzeri_genis`: Guz, son ders haftasina 0-2 hafta kala ve donem haftasi >= 11

## Hedef: aksam | bosluk (gap) = 0 hafta

### RMSE

| model | tum | normal | hedef_benzeri_siki | hedef_benzeri_genis | hedef_benzeri_genis_normal |
|---|---|---|---|---|---|
| m08_extratrees_ratio | 81.4 | 65.6 | 56.0 | 45.3 | 45.3 |
| ens_invmse_trailing | 81.9 | 65.9 | 58.1 | 46.8 | 46.8 |
| ens_mean | 82.2 | 65.9 | 57.9 | 46.6 | 46.6 |
| m13_lgbm_targetweek_weighted | 81.5 | 66.9 | 60.6 | 49.4 | 49.4 |
| ens_top3_trailing | 82.0 | 67.1 | 60.0 | 50.9 | 50.9 |
| m06_lgbm_ratio | 81.5 | 67.4 | 59.5 | 48.9 | 48.9 |
| m19_stacking_ts | 81.8 | 67.5 | 69.3 | 57.2 | 57.2 |
| m17_lgbm_quantile_median | 83.1 | 68.6 | 63.4 | 51.9 | 51.9 |
| m11_catboost_ratio | 83.8 | 68.7 | 59.1 | 46.2 | 46.2 |
| m12_gaussian_process_ratio | 86.4 | 69.5 | 58.6 | 49.1 | 49.1 |
| m10_knn_analog | 84.9 | 71.3 | 69.5 | 57.6 | 57.6 |
| m07_lgbm_poisson | 88.8 | 71.6 | 53.7 | 49.6 | 49.6 |
| m15_svr_rbf_ratio | 86.4 | 71.6 | 61.3 | 46.4 | 46.4 |
| m05_lgbm_raw | 89.6 | 72.1 | 54.1 | 50.1 | 50.1 |
| m09_two_stage | 89.3 | 73.6 | 59.7 | 48.3 | 48.3 |
| m01_analog_seasonal | 87.1 | 74.7 | 68.7 | 59.7 | 59.7 |
| m04_poisson_glm | 90.4 | 74.7 | 69.0 | 53.6 | 53.6 |
| m20_ets_level_dow | 91.3 | 76.9 | 52.4 | 49.9 | 49.9 |
| m18_kernel_nw_ratio | 89.6 | 77.2 | 61.7 | 48.6 | 48.6 |
| m14_ridge_targetweek_weighted | 97.3 | 80.7 | 58.1 | 49.6 | 49.6 |
| m02_persistence_dow | 96.2 | 82.3 | 53.2 | 57.7 | 57.7 |
| m16_mlp_ensemble_ratio | 101.3 | 84.8 | 77.5 | 57.9 | 57.9 |
| m03_ridge_ratio | 105.2 | 90.6 | 58.1 | 53.9 | 53.9 |

Ornek sayilari (satir / hafta): tum: 357/75, normal: 334/73, hedef_benzeri_siki: 10/2, hedef_benzeri_genis: 30/6, hedef_benzeri_genis_normal: 30/6

### MAE ve sapma (bias = tahmin - gercek)

| model | mae_hedef_benzeri_genis | mae_normal | bias_hedef_benzeri_genis | bias_normal |
|---|---|---|---|---|
| ens_invmse_trailing | 40.1 | 51.5 | -8.2 | 1.7 |
| ens_mean | 39.9 | 51.6 | -8.3 | 1.9 |
| ens_top3_trailing | 44.8 | 52.5 | -8.5 | -0.1 |
| m01_analog_seasonal | 51.4 | 59.6 | -4.9 | -4.2 |
| m02_persistence_dow | 50.0 | 65.2 | 4.6 | -0.9 |
| m03_ridge_ratio | 43.5 | 63.5 | -26.6 | 7.6 |
| m04_poisson_glm | 44.7 | 59.4 | -15.9 | -0.2 |
| m05_lgbm_raw | 42.1 | 56.0 | 11.9 | 6.8 |
| m06_lgbm_ratio | 41.6 | 52.1 | -4.2 | 1.7 |
| m07_lgbm_poisson | 42.4 | 56.0 | 8.7 | 5.1 |
| m08_extratrees_ratio | 39.8 | 52.2 | -10.5 | 2.9 |
| m09_two_stage | 40.9 | 55.9 | -10.2 | -3.8 |
| m10_knn_analog | 47.5 | 55.5 | -20.5 | 2.7 |
| m11_catboost_ratio | 38.3 | 53.4 | -9.0 | -0.1 |
| m12_gaussian_process_ratio | 41.4 | 54.9 | -18.0 | 7.3 |
| m13_lgbm_targetweek_weighted | 40.8 | 51.8 | -3.7 | 1.0 |
| m14_ridge_targetweek_weighted | 42.1 | 58.9 | -12.1 | 2.5 |
| m15_svr_rbf_ratio | 38.2 | 56.1 | -14.6 | 5.7 |
| m16_mlp_ensemble_ratio | 47.0 | 63.0 | -12.6 | -1.0 |
| m17_lgbm_quantile_median | 42.7 | 53.4 | -10.8 | -1.8 |
| m18_kernel_nw_ratio | 41.9 | 60.4 | -5.7 | 5.3 |
| m19_stacking_ts | 49.7 | 54.1 | -21.5 | -1.5 |
| m20_ets_level_dow | 41.1 | 58.7 | 9.3 | 2.9 |

### Hedef-benzeri (siki) haftalar: gun gun tahminler

| date | y | ens_invmse_trailing | ens_mean | ens_top3_trailing | m01_analog_seasonal | m02_persistence_dow | m03_ridge_ratio | m04_poisson_glm | m05_lgbm_raw | m06_lgbm_ratio | m07_lgbm_poisson | m08_extratrees_ratio | m09_two_stage | m10_knn_analog | m11_catboost_ratio | m12_gaussian_process_ratio | m13_lgbm_targetweek_weighted | m14_ridge_targetweek_weighted | m15_svr_rbf_ratio | m16_mlp_ensemble_ratio | m17_lgbm_quantile_median | m18_kernel_nw_ratio | m19_stacking_ts | m20_ets_level_dow |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2024-12-16 | 283.0 | 272.0 | 271.0 | 268.0 | 247.0 | 314.0 | 272.0 | 245.0 | 301.0 | 292.0 | 302.0 | 273.0 | 285.0 | 265.0 | 284.0 | 258.0 | 284.0 | 275.0 | 227.0 | 195.0 | 285.0 | 280.0 | 240.0 | 303.0 |
| 2024-12-17 | 356.0 | 276.0 | 275.0 | 282.0 | 303.0 | 289.0 | 280.0 | 263.0 | 293.0 | 266.0 | 291.0 | 266.0 | 272.0 | 286.0 | 264.0 | 274.0 | 276.0 | 281.0 | 264.0 | 220.0 | 267.0 | 279.0 | 270.0 | 297.0 |
| 2024-12-18 | 319.0 | 279.0 | 278.0 | 276.0 | 287.0 | 282.0 | 289.0 | 274.0 | 296.0 | 275.0 | 292.0 | 267.0 | 286.0 | 273.0 | 286.0 | 281.0 | 273.0 | 280.0 | 277.0 | 224.0 | 278.0 | 281.0 | 261.0 | 306.0 |
| 2024-12-19 | 367.0 | 271.0 | 273.0 | 262.0 | 231.0 | 304.0 | 277.0 | 271.0 | 291.0 | 277.0 | 293.0 | 286.0 | 273.0 | 253.0 | 275.0 | 277.0 | 268.0 | 275.0 | 259.0 | 276.0 | 268.0 | 277.0 | 236.0 | 293.0 |
| 2024-12-20 | 174.0 | 190.0 | 191.0 | 177.0 | 150.0 | 214.0 | 188.0 | 216.0 | 233.0 | 190.0 | 232.0 | 199.0 | 189.0 | 173.0 | 177.0 | 186.0 | 184.0 | 186.0 | 182.0 | 156.0 | 194.0 | 226.0 | 158.0 | 190.0 |
| 2025-12-15 | 407.0 | 363.0 | 365.0 | 361.0 | 293.0 | 436.0 | 359.0 | 342.0 | 387.0 | 392.0 | 385.0 | 362.0 | 364.0 | 303.0 | 387.0 | 374.0 | 390.0 | 377.0 | 375.0 | 375.0 | 369.0 | 335.0 | 323.0 | 369.0 |
| 2025-12-16 | 344.0 | 325.0 | 325.0 | 328.0 | 365.0 | 320.0 | 295.0 | 311.0 | 341.0 | 324.0 | 343.0 | 323.0 | 333.0 | 293.0 | 328.0 | 295.0 | 323.0 | 309.0 | 315.0 | 360.0 | 336.0 | 316.0 | 325.0 | 346.0 |
| 2025-12-17 | 257.0 | 334.0 | 334.0 | 339.0 | 335.0 | 334.0 | 322.0 | 322.0 | 339.0 | 340.0 | 338.0 | 317.0 | 346.0 | 341.0 | 333.0 | 332.0 | 346.0 | 341.0 | 310.0 | 327.0 | 349.0 | 320.0 | 321.0 | 364.0 |
| 2025-12-18 | 389.0 | 322.0 | 321.0 | 322.0 | 331.0 | 337.0 | 296.0 | 309.0 | 321.0 | 323.0 | 325.0 | 322.0 | 315.0 | 309.0 | 313.0 | 316.0 | 323.0 | 313.0 | 331.0 | 326.0 | 328.0 | 319.0 | 315.0 | 357.0 |
| 2025-12-19 | 168.0 | 227.0 | 227.0 | 230.0 | 179.0 | 245.0 | 201.0 | 259.0 | 228.0 | 240.0 | 227.0 | 220.0 | 222.0 | 202.0 | 236.0 | 221.0 | 242.0 | 222.0 | 234.0 | 246.0 | 250.0 | 238.0 | 197.0 | 230.0 |

## Hedef: aksam | bosluk (gap) = 3 hafta

### RMSE

| model | tum | normal | hedef_benzeri_siki | hedef_benzeri_genis | hedef_benzeri_genis_normal |
|---|---|---|---|---|---|
| m06_lgbm_ratio | 82.5 | 67.9 | 61.5 | 55.3 | 55.3 |
| m11_catboost_ratio | 83.4 | 68.6 | 60.4 | 53.3 | 53.3 |
| m13_lgbm_targetweek_weighted | 82.8 | 69.2 | 59.0 | 57.6 | 57.6 |
| m19_stacking_ts | 81.6 | 69.3 | 63.5 | 56.5 | 56.5 |
| m08_extratrees_ratio | 84.0 | 70.5 | 63.3 | 56.9 | 56.9 |
| ens_invmse_trailing | 83.8 | 70.5 | 59.5 | 54.5 | 54.5 |
| ens_mean | 83.9 | 70.8 | 59.2 | 54.3 | 54.3 |
| ens_top3_trailing | 84.2 | 70.9 | 60.3 | 57.4 | 57.4 |
| m17_lgbm_quantile_median | 85.7 | 71.4 | 64.7 | 57.5 | 57.5 |
| m10_knn_analog | 86.2 | 73.1 | 63.0 | 60.4 | 60.4 |
| m01_analog_seasonal | 89.7 | 76.4 | 66.5 | 65.4 | 65.4 |
| m09_two_stage | 87.9 | 76.5 | 65.3 | 60.8 | 60.8 |
| m04_poisson_glm | 91.2 | 80.7 | 67.8 | 60.4 | 60.4 |
| m12_gaussian_process_ratio | 91.6 | 81.0 | 72.2 | 70.9 | 70.9 |
| m05_lgbm_raw | 100.8 | 81.2 | 67.6 | 63.0 | 63.0 |
| m16_mlp_ensemble_ratio | 95.1 | 81.4 | 84.4 | 69.8 | 69.8 |
| m07_lgbm_poisson | 99.5 | 81.6 | 65.5 | 63.9 | 63.9 |
| m18_kernel_nw_ratio | 92.3 | 82.0 | 71.6 | 65.6 | 65.6 |
| m15_svr_rbf_ratio | 93.0 | 82.6 | 83.2 | 80.7 | 80.7 |
| m20_ets_level_dow | 99.1 | 90.0 | 89.0 | 88.5 | 88.5 |
| m02_persistence_dow | 110.9 | 102.9 | 71.5 | 71.1 | 71.1 |
| m14_ridge_targetweek_weighted | 110.2 | 104.5 | 58.2 | 62.8 | 62.8 |
| m03_ridge_ratio | 113.4 | 107.4 | 62.3 | 71.4 | 71.4 |

Ornek sayilari (satir / hafta): tum: 329/69, normal: 306/67, hedef_benzeri_siki: 10/2, hedef_benzeri_genis: 30/6, hedef_benzeri_genis_normal: 30/6

### MAE ve sapma (bias = tahmin - gercek)

| model | mae_hedef_benzeri_genis | mae_normal | bias_hedef_benzeri_genis | bias_normal |
|---|---|---|---|---|
| ens_invmse_trailing | 45.1 | 56.3 | 3.2 | -1.6 |
| ens_mean | 44.8 | 56.5 | 3.1 | -2.0 |
| ens_top3_trailing | 46.8 | 57.4 | 0.3 | 0.4 |
| m01_analog_seasonal | 50.3 | 60.6 | -5.5 | -6.8 |
| m02_persistence_dow | 59.5 | 82.8 | 15.6 | -1.5 |
| m03_ridge_ratio | 56.0 | 79.4 | -28.0 | -20.3 |
| m04_poisson_glm | 50.2 | 64.8 | 20.8 | -0.0 |
| m05_lgbm_raw | 52.4 | 64.0 | 3.9 | 6.5 |
| m06_lgbm_ratio | 45.1 | 54.6 | 2.5 | 0.5 |
| m07_lgbm_poisson | 53.6 | 64.8 | 4.4 | 5.4 |
| m08_extratrees_ratio | 46.5 | 56.3 | -8.3 | -0.6 |
| m09_two_stage | 51.2 | 60.3 | 20.2 | 1.1 |
| m10_knn_analog | 47.1 | 57.3 | -5.0 | -0.4 |
| m11_catboost_ratio | 42.7 | 55.1 | -8.0 | -0.9 |
| m12_gaussian_process_ratio | 58.6 | 65.6 | -6.7 | 1.7 |
| m13_lgbm_targetweek_weighted | 46.5 | 55.7 | -2.6 | -0.2 |
| m14_ridge_targetweek_weighted | 48.3 | 75.5 | -20.0 | -25.2 |
| m15_svr_rbf_ratio | 66.4 | 65.5 | -10.7 | 0.5 |
| m16_mlp_ensemble_ratio | 57.6 | 63.7 | 22.5 | 6.6 |
| m17_lgbm_quantile_median | 44.8 | 57.2 | 0.1 | -2.8 |
| m18_kernel_nw_ratio | 55.9 | 65.9 | 35.3 | 2.2 |
| m19_stacking_ts | 42.0 | 55.8 | -15.6 | -4.6 |
| m20_ets_level_dow | 75.8 | 70.7 | 46.5 | -1.7 |

### Hedef-benzeri (siki) haftalar: gun gun tahminler

| date | y | ens_invmse_trailing | ens_mean | ens_top3_trailing | m01_analog_seasonal | m02_persistence_dow | m03_ridge_ratio | m04_poisson_glm | m05_lgbm_raw | m06_lgbm_ratio | m07_lgbm_poisson | m08_extratrees_ratio | m09_two_stage | m10_knn_analog | m11_catboost_ratio | m12_gaussian_process_ratio | m13_lgbm_targetweek_weighted | m14_ridge_targetweek_weighted | m15_svr_rbf_ratio | m16_mlp_ensemble_ratio | m17_lgbm_quantile_median | m18_kernel_nw_ratio | m19_stacking_ts | m20_ets_level_dow |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2024-12-16 | 283.0 | 354.0 | 354.0 | 354.0 | 283.0 | 306.0 | 332.0 | 344.0 | 385.0 | 380.0 | 374.0 | 333.0 | 394.0 | 355.0 | 340.0 | 359.0 | 367.0 | 318.0 | 348.0 | 406.0 | 376.0 | 365.0 | 290.0 | 436.0 |
| 2024-12-17 | 356.0 | 353.0 | 353.0 | 353.0 | 348.0 | 291.0 | 332.0 | 352.0 | 374.0 | 344.0 | 363.0 | 314.0 | 371.0 | 352.0 | 324.0 | 377.0 | 336.0 | 323.0 | 380.0 | 406.0 | 354.0 | 363.0 | 324.0 | 434.0 |
| 2024-12-18 | 319.0 | 350.0 | 350.0 | 350.0 | 330.0 | 283.0 | 349.0 | 373.0 | 357.0 | 340.0 | 348.0 | 305.0 | 380.0 | 355.0 | 330.0 | 380.0 | 319.0 | 326.0 | 377.0 | 353.0 | 350.0 | 367.0 | 316.0 | 454.0 |
| 2024-12-19 | 367.0 | 333.0 | 333.0 | 333.0 | 265.0 | 242.0 | 325.0 | 372.0 | 345.0 | 339.0 | 344.0 | 334.0 | 354.0 | 310.0 | 322.0 | 358.0 | 322.0 | 310.0 | 345.0 | 380.0 | 349.0 | 360.0 | 266.0 | 420.0 |
| 2024-12-20 | 174.0 | 246.0 | 246.0 | 246.0 | 172.0 | 190.0 | 197.0 | 292.0 | 267.0 | 240.0 | 265.0 | 257.0 | 246.0 | 207.0 | 231.0 | 267.0 | 232.0 | 197.0 | 296.0 | 341.0 | 260.0 | 318.0 | 173.0 | 276.0 |
| 2025-12-15 | 407.0 | 322.0 | 327.0 | 311.0 | 260.0 | 469.0 | 331.0 | 341.0 | 323.0 | 325.0 | 316.0 | 301.0 | 351.0 | 280.0 | 330.0 | 320.0 | 326.0 | 344.0 | 266.0 | 350.0 | 322.0 | 340.0 | 282.0 | 360.0 |
| 2025-12-16 | 344.0 | 300.0 | 299.0 | 302.0 | 323.0 | 293.0 | 268.0 | 314.0 | 301.0 | 301.0 | 294.0 | 285.0 | 315.0 | 303.0 | 281.0 | 258.0 | 299.0 | 276.0 | 273.0 | 330.0 | 291.0 | 334.0 | 305.0 | 345.0 |
| 2025-12-17 | 257.0 | 312.0 | 313.0 | 305.0 | 298.0 | 352.0 | 287.0 | 324.0 | 317.0 | 305.0 | 300.0 | 300.0 | 344.0 | 304.0 | 306.0 | 298.0 | 309.0 | 302.0 | 303.0 | 308.0 | 302.0 | 336.0 | 300.0 | 363.0 |
| 2025-12-18 | 389.0 | 290.0 | 289.0 | 290.0 | 290.0 | 326.0 | 248.0 | 306.0 | 289.0 | 288.0 | 286.0 | 292.0 | 305.0 | 295.0 | 274.0 | 260.0 | 291.0 | 258.0 | 253.0 | 258.0 | 290.0 | 331.0 | 289.0 | 355.0 |
| 2025-12-19 | 168.0 | 201.0 | 201.0 | 195.0 | 159.0 | 266.0 | 153.0 | 262.0 | 212.0 | 209.0 | 209.0 | 209.0 | 217.0 | 171.0 | 200.0 | 162.0 | 202.0 | 166.0 | 147.0 | 206.0 | 220.0 | 254.0 | 175.0 | 229.0 |

## Hedef: ogle | bosluk (gap) = 0 hafta

### RMSE

| model | tum | normal | hedef_benzeri_siki | hedef_benzeri_genis | hedef_benzeri_genis_normal |
|---|---|---|---|---|---|
| m05_lgbm_raw | 172.6 | 133.5 | 65.6 | 80.9 | 80.9 |
| ens_mean | 163.9 | 134.0 | 78.6 | 79.7 | 79.7 |
| ens_invmse_trailing | 164.1 | 134.1 | 78.3 | 79.6 | 79.6 |
| m07_lgbm_poisson | 175.1 | 136.1 | 61.2 | 79.7 | 79.7 |
| m11_catboost_ratio | 167.2 | 138.0 | 82.5 | 81.9 | 81.9 |
| m13_lgbm_targetweek_weighted | 165.5 | 138.1 | 79.7 | 80.6 | 80.6 |
| ens_top3_trailing | 169.6 | 140.4 | 81.2 | 87.0 | 87.0 |
| m06_lgbm_ratio | 168.0 | 141.6 | 90.2 | 80.5 | 80.5 |
| m12_gaussian_process_ratio | 170.4 | 141.8 | 80.8 | 89.6 | 89.6 |
| m08_extratrees_ratio | 167.2 | 142.3 | 72.2 | 82.6 | 82.6 |
| m17_lgbm_quantile_median | 171.5 | 143.7 | 81.3 | 79.4 | 79.4 |
| m09_two_stage | 174.7 | 146.2 | 94.2 | 87.0 | 87.0 |
| m19_stacking_ts | 169.6 | 146.2 | 103.8 | 91.5 | 91.5 |
| m04_poisson_glm | 177.0 | 147.6 | 88.3 | 80.6 | 80.6 |
| m15_svr_rbf_ratio | 177.8 | 150.4 | 79.7 | 89.2 | 89.2 |
| m01_analog_seasonal | 174.9 | 151.8 | 102.8 | 94.2 | 94.2 |
| m10_knn_analog | 177.7 | 152.0 | 89.0 | 85.5 | 85.5 |
| m16_mlp_ensemble_ratio | 192.9 | 154.8 | 102.5 | 112.1 | 112.1 |
| m14_ridge_targetweek_weighted | 187.0 | 159.1 | 96.9 | 89.8 | 89.8 |
| m20_ets_level_dow | 180.3 | 159.4 | 64.8 | 105.6 | 105.6 |
| m03_ridge_ratio | 192.5 | 167.0 | 104.6 | 86.0 | 86.0 |
| m18_kernel_nw_ratio | 197.9 | 169.6 | 88.1 | 88.6 | 88.6 |
| m02_persistence_dow | 203.6 | 185.6 | 80.9 | 113.6 | 113.6 |

Ornek sayilari (satir / hafta): tum: 356/75, normal: 335/73, hedef_benzeri_siki: 10/2, hedef_benzeri_genis: 30/6, hedef_benzeri_genis_normal: 30/6

### MAE ve sapma (bias = tahmin - gercek)

| model | mae_hedef_benzeri_genis | mae_normal | bias_hedef_benzeri_genis | bias_normal |
|---|---|---|---|---|
| ens_invmse_trailing | 61.2 | 102.3 | 9.5 | 1.7 |
| ens_mean | 61.3 | 102.3 | 9.0 | 1.5 |
| ens_top3_trailing | 68.2 | 106.5 | 10.0 | 7.8 |
| m01_analog_seasonal | 80.6 | 120.4 | -14.0 | -22.9 |
| m02_persistence_dow | 88.7 | 143.0 | 51.4 | -2.7 |
| m03_ridge_ratio | 67.5 | 120.6 | -26.6 | 10.1 |
| m04_poisson_glm | 62.9 | 113.8 | -1.0 | 6.3 |
| m05_lgbm_raw | 64.6 | 102.9 | 32.9 | 18.5 |
| m06_lgbm_ratio | 61.7 | 109.8 | -4.6 | -2.6 |
| m07_lgbm_poisson | 62.6 | 105.9 | 29.5 | 16.3 |
| m08_extratrees_ratio | 61.7 | 110.7 | 19.7 | 15.5 |
| m09_two_stage | 63.6 | 111.4 | 10.2 | -10.0 |
| m10_knn_analog | 64.2 | 119.5 | -3.4 | -14.1 |
| m11_catboost_ratio | 64.5 | 107.4 | 6.9 | 6.2 |
| m12_gaussian_process_ratio | 68.6 | 109.7 | 4.7 | 11.6 |
| m13_lgbm_targetweek_weighted | 60.6 | 106.4 | 6.3 | 0.5 |
| m14_ridge_targetweek_weighted | 68.7 | 115.2 | -1.5 | 8.2 |
| m15_svr_rbf_ratio | 68.4 | 115.6 | 4.4 | 2.6 |
| m16_mlp_ensemble_ratio | 87.3 | 119.2 | 14.6 | 11.0 |
| m17_lgbm_quantile_median | 58.9 | 111.0 | 9.0 | -3.6 |
| m18_kernel_nw_ratio | 73.7 | 135.5 | 3.6 | 2.2 |
| m19_stacking_ts | 77.2 | 113.3 | -16.5 | -9.5 |
| m20_ets_level_dow | 79.6 | 123.4 | 54.9 | -14.1 |

### Hedef-benzeri (siki) haftalar: gun gun tahminler

| date | y | ens_invmse_trailing | ens_mean | ens_top3_trailing | m01_analog_seasonal | m02_persistence_dow | m03_ridge_ratio | m04_poisson_glm | m05_lgbm_raw | m06_lgbm_ratio | m07_lgbm_poisson | m08_extratrees_ratio | m09_two_stage | m10_knn_analog | m11_catboost_ratio | m12_gaussian_process_ratio | m13_lgbm_targetweek_weighted | m14_ridge_targetweek_weighted | m15_svr_rbf_ratio | m16_mlp_ensemble_ratio | m17_lgbm_quantile_median | m18_kernel_nw_ratio | m19_stacking_ts | m20_ets_level_dow |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2024-12-16 | 784.0 | 795.0 | 795.0 | 823.0 | 800.0 | 900.0 | 788.0 | 769.0 | 841.0 | 775.0 | 829.0 | 800.0 | 793.0 | 777.0 | 760.0 | 795.0 | 752.0 | 784.0 | 769.0 | 796.0 | 772.0 | 770.0 | 801.0 | 822.0 |
| 2024-12-17 | 829.0 | 799.0 | 797.0 | 813.0 | 714.0 | 865.0 | 775.0 | 782.0 | 871.0 | 809.0 | 853.0 | 812.0 | 804.0 | 800.0 | 784.0 | 800.0 | 812.0 | 786.0 | 801.0 | 732.0 | 823.0 | 772.0 | 723.0 | 825.0 |
| 2024-12-18 | 855.0 | 825.0 | 825.0 | 834.0 | 770.0 | 872.0 | 821.0 | 803.0 | 879.0 | 817.0 | 853.0 | 807.0 | 824.0 | 779.0 | 813.0 | 862.0 | 813.0 | 820.0 | 826.0 | 929.0 | 811.0 | 782.0 | 773.0 | 850.0 |
| 2024-12-19 | 886.0 | 793.0 | 791.0 | 812.0 | 766.0 | 847.0 | 765.0 | 786.0 | 836.0 | 789.0 | 835.0 | 799.0 | 778.0 | 775.0 | 780.0 | 798.0 | 785.0 | 775.0 | 800.0 | 772.0 | 799.0 | 766.0 | 769.0 | 801.0 |
| 2024-12-20 | 631.0 | 620.0 | 620.0 | 621.0 | 544.0 | 662.0 | 616.0 | 682.0 | 667.0 | 609.0 | 653.0 | 563.0 | 631.0 | 612.0 | 622.0 | 608.0 | 623.0 | 613.0 | 606.0 | 571.0 | 631.0 | 686.0 | 550.0 | 656.0 |
| 2025-12-15 | 955.0 | 763.0 | 764.0 | 751.0 | 750.0 | 822.0 | 721.0 | 746.0 | 810.0 | 746.0 | 808.0 | 814.0 | 730.0 | 739.0 | 766.0 | 771.0 | 755.0 | 727.0 | 780.0 | 740.0 | 742.0 | 763.0 | 739.0 | 804.0 |
| 2025-12-16 | 723.0 | 766.0 | 767.0 | 742.0 | 731.0 | 886.0 | 697.0 | 741.0 | 822.0 | 730.0 | 807.0 | 813.0 | 722.0 | 741.0 | 747.0 | 796.0 | 765.0 | 721.0 | 804.0 | 790.0 | 764.0 | 746.0 | 724.0 | 787.0 |
| 2025-12-17 | 794.0 | 765.0 | 765.0 | 753.0 | 770.0 | 809.0 | 702.0 | 731.0 | 801.0 | 729.0 | 791.0 | 815.0 | 743.0 | 761.0 | 732.0 | 752.0 | 761.0 | 710.0 | 767.0 | 831.0 | 766.0 | 760.0 | 755.0 | 818.0 |
| 2025-12-18 | 836.0 | 748.0 | 747.0 | 753.0 | 783.0 | 780.0 | 691.0 | 730.0 | 793.0 | 719.0 | 790.0 | 800.0 | 706.0 | 755.0 | 741.0 | 717.0 | 759.0 | 705.0 | 712.0 | 708.0 | 760.0 | 736.0 | 762.0 | 784.0 |
| 2025-12-19 | 690.0 | 631.0 | 633.0 | 603.0 | 557.0 | 706.0 | 617.0 | 662.0 | 658.0 | 600.0 | 659.0 | 603.0 | 617.0 | 616.0 | 635.0 | 662.0 | 653.0 | 648.0 | 670.0 | 620.0 | 638.0 | 636.0 | 567.0 | 641.0 |

## Hedef: ogle | bosluk (gap) = 3 hafta

### RMSE

| model | tum | normal | hedef_benzeri_siki | hedef_benzeri_genis | hedef_benzeri_genis_normal |
|---|---|---|---|---|---|
| m05_lgbm_raw | 190.5 | 146.1 | 80.3 | 82.9 | 82.9 |
| m07_lgbm_poisson | 194.9 | 150.1 | 67.4 | 76.4 | 76.4 |
| m01_analog_seasonal | 181.0 | 153.9 | 101.3 | 88.6 | 88.6 |
| ens_top3_trailing | 187.9 | 158.0 | 95.3 | 83.2 | 83.2 |
| ens_invmse_trailing | 192.9 | 162.6 | 88.6 | 83.4 | 83.4 |
| ens_mean | 193.9 | 163.7 | 88.4 | 84.0 | 84.0 |
| m14_ridge_targetweek_weighted | 191.1 | 168.3 | 126.7 | 124.3 | 124.3 |
| m11_catboost_ratio | 204.4 | 170.1 | 98.2 | 89.2 | 89.2 |
| m17_lgbm_quantile_median | 205.5 | 175.3 | 96.4 | 94.8 | 94.8 |
| m19_stacking_ts | 198.7 | 179.3 | 98.9 | 89.2 | 89.2 |
| m12_gaussian_process_ratio | 203.7 | 181.3 | 150.1 | 113.1 | 113.1 |
| m03_ridge_ratio | 201.3 | 182.2 | 145.4 | 114.3 | 114.3 |
| m09_two_stage | 208.2 | 183.0 | 110.5 | 102.5 | 102.5 |
| m13_lgbm_targetweek_weighted | 209.8 | 183.2 | 96.1 | 88.7 | 88.7 |
| m10_knn_analog | 218.2 | 184.0 | 85.5 | 78.7 | 78.7 |
| m04_poisson_glm | 211.0 | 184.2 | 117.9 | 125.4 | 125.4 |
| m08_extratrees_ratio | 222.9 | 196.1 | 141.8 | 119.2 | 119.2 |
| m20_ets_level_dow | 223.1 | 196.2 | 146.2 | 170.4 | 170.4 |
| m15_svr_rbf_ratio | 219.7 | 197.1 | 158.1 | 122.8 | 122.8 |
| m06_lgbm_ratio | 226.9 | 197.4 | 83.8 | 94.9 | 94.9 |
| m18_kernel_nw_ratio | 233.5 | 203.5 | 88.4 | 109.8 | 109.8 |
| m16_mlp_ensemble_ratio | 236.0 | 204.9 | 171.4 | 162.5 | 162.5 |
| m02_persistence_dow | 266.0 | 242.5 | 169.5 | 136.0 | 136.0 |

Ornek sayilari (satir / hafta): tum: 328/69, normal: 307/67, hedef_benzeri_siki: 10/2, hedef_benzeri_genis: 30/6, hedef_benzeri_genis_normal: 30/6

### MAE ve sapma (bias = tahmin - gercek)

| model | mae_hedef_benzeri_genis | mae_normal | bias_hedef_benzeri_genis | bias_normal |
|---|---|---|---|---|
| ens_invmse_trailing | 65.2 | 128.6 | 23.1 | 13.6 |
| ens_mean | 65.4 | 129.6 | 24.3 | 13.5 |
| ens_top3_trailing | 66.5 | 123.7 | 12.9 | 15.8 |
| m01_analog_seasonal | 74.7 | 121.6 | -12.4 | -13.2 |
| m02_persistence_dow | 112.5 | 189.9 | -39.7 | -17.5 |
| m03_ridge_ratio | 94.2 | 145.8 | -64.5 | 0.3 |
| m04_poisson_glm | 107.7 | 150.3 | 96.1 | 16.4 |
| m05_lgbm_raw | 68.4 | 114.0 | 17.4 | 39.6 |
| m06_lgbm_ratio | 78.5 | 152.3 | 37.6 | 41.1 |
| m07_lgbm_poisson | 61.9 | 118.7 | 15.7 | 32.0 |
| m08_extratrees_ratio | 98.4 | 150.9 | 47.7 | 48.5 |
| m09_two_stage | 88.0 | 148.1 | 37.0 | -13.1 |
| m10_knn_analog | 60.4 | 145.2 | 13.4 | -7.9 |
| m11_catboost_ratio | 73.8 | 134.6 | 42.7 | 25.8 |
| m12_gaussian_process_ratio | 89.1 | 144.4 | -6.5 | 14.9 |
| m13_lgbm_targetweek_weighted | 74.8 | 139.7 | 23.7 | 34.5 |
| m14_ridge_targetweek_weighted | 105.5 | 134.3 | -50.0 | 12.3 |
| m15_svr_rbf_ratio | 97.8 | 157.8 | 24.9 | 10.0 |
| m16_mlp_ensemble_ratio | 131.5 | 161.5 | 65.3 | 12.8 |
| m17_lgbm_quantile_median | 76.0 | 140.1 | 48.8 | 23.1 |
| m18_kernel_nw_ratio | 87.4 | 164.0 | 71.4 | 14.3 |
| m19_stacking_ts | 72.2 | 139.8 | 6.0 | 9.6 |
| m20_ets_level_dow | 145.7 | 159.9 | 110.5 | -13.3 |

### Hedef-benzeri (siki) haftalar: gun gun tahminler

| date | y | ens_invmse_trailing | ens_mean | ens_top3_trailing | m01_analog_seasonal | m02_persistence_dow | m03_ridge_ratio | m04_poisson_glm | m05_lgbm_raw | m06_lgbm_ratio | m07_lgbm_poisson | m08_extratrees_ratio | m09_two_stage | m10_knn_analog | m11_catboost_ratio | m12_gaussian_process_ratio | m13_lgbm_targetweek_weighted | m14_ridge_targetweek_weighted | m15_svr_rbf_ratio | m16_mlp_ensemble_ratio | m17_lgbm_quantile_median | m18_kernel_nw_ratio | m19_stacking_ts | m20_ets_level_dow |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2024-12-16 | 784.0 | 882.0 | 882.0 | 882.0 | 837.0 | 640.0 | 683.0 | 948.0 | 891.0 | 871.0 | 867.0 | 978.0 | 915.0 | 890.0 | 925.0 | 942.0 | 891.0 | 699.0 | 978.0 | 1075.0 | 920.0 | 884.0 | 799.0 | 1013.0 |
| 2024-12-17 | 829.0 | 878.0 | 878.0 | 878.0 | 747.0 | 691.0 | 670.0 | 968.0 | 899.0 | 893.0 | 879.0 | 977.0 | 936.0 | 858.0 | 946.0 | 925.0 | 937.0 | 705.0 | 970.0 | 982.0 | 935.0 | 884.0 | 745.0 | 1016.0 |
| 2024-12-18 | 855.0 | 894.0 | 894.0 | 894.0 | 805.0 | 655.0 | 719.0 | 984.0 | 866.0 | 884.0 | 859.0 | 993.0 | 918.0 | 864.0 | 956.0 | 975.0 | 912.0 | 748.0 | 985.0 | 1100.0 | 925.0 | 894.0 | 801.0 | 1045.0 |
| 2024-12-19 | 886.0 | 845.0 | 845.0 | 845.0 | 801.0 | 618.0 | 655.0 | 969.0 | 826.0 | 832.0 | 842.0 | 975.0 | 858.0 | 835.0 | 896.0 | 876.0 | 869.0 | 709.0 | 911.0 | 932.0 | 880.0 | 875.0 | 766.0 | 967.0 |
| 2024-12-20 | 631.0 | 679.0 | 679.0 | 679.0 | 570.0 | 477.0 | 471.0 | 828.0 | 665.0 | 678.0 | 666.0 | 800.0 | 710.0 | 626.0 | 740.0 | 688.0 | 675.0 | 506.0 | 752.0 | 820.0 | 745.0 | 818.0 | 547.0 | 801.0 |
| 2025-12-15 | 955.0 | 751.0 | 753.0 | 734.0 | 731.0 | 808.0 | 735.0 | 819.0 | 778.0 | 761.0 | 803.0 | 725.0 | 719.0 | 739.0 | 795.0 | 668.0 | 753.0 | 727.0 | 672.0 | 740.0 | 765.0 | 814.0 | 745.0 | 760.0 |
| 2025-12-16 | 723.0 | 737.0 | 736.0 | 712.0 | 711.0 | 669.0 | 703.0 | 812.0 | 792.0 | 765.0 | 805.0 | 706.0 | 718.0 | 735.0 | 776.0 | 672.0 | 761.0 | 706.0 | 694.0 | 657.0 | 783.0 | 800.0 | 719.0 | 743.0 |
| 2025-12-17 | 794.0 | 743.0 | 741.0 | 736.0 | 749.0 | 600.0 | 713.0 | 807.0 | 780.0 | 775.0 | 791.0 | 690.0 | 747.0 | 760.0 | 750.0 | 661.0 | 758.0 | 711.0 | 669.0 | 729.0 | 788.0 | 818.0 | 747.0 | 776.0 |
| 2025-12-18 | 836.0 | 728.0 | 725.0 | 741.0 | 761.0 | 614.0 | 702.0 | 809.0 | 768.0 | 756.0 | 790.0 | 694.0 | 702.0 | 772.0 | 739.0 | 614.0 | 745.0 | 710.0 | 594.0 | 673.0 | 772.0 | 788.0 | 751.0 | 741.0 |
| 2025-12-19 | 690.0 | 621.0 | 625.0 | 581.0 | 542.0 | 658.0 | 614.0 | 743.0 | 644.0 | 611.0 | 659.0 | 645.0 | 609.0 | 611.0 | 659.0 | 544.0 | 580.0 | 622.0 | 619.0 | 609.0 | 652.0 | 693.0 | 578.0 | 605.0 |
