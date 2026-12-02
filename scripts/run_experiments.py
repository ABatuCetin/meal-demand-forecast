#!/usr/bin/env python
"""20 modeli (+ opsiyoneller ve topluluklar) calistirir, performans raporu uretir.

VARSAYILAN: SIRALI (n-jobs=1), dusuk oncelikli (nice) -> sunucuyu yormaz. Gorevler ucuzdan pahaliya siralanir,
her gorev runs/<kosu>/parts/ altina yazilir; kosu kesilirse ayni --out ile tekrar baslatinca biten gorevler atlanir.

Ornekler (proje kokunden):
  python scripts/run_experiments.py                          # 20 model x ogle+aksam x gap 3 ve 0, sirali
  python scripts/run_experiments.py --n-jobs 2               # 2 surec paralel (ihtiyac halinde)
  python scripts/run_experiments.py --gap-weeks 3 --out runs/ana        # yalniz yarisma kosulu
  python scripts/run_experiments.py --include-optional       # TabPFN (kuruluysa)
  python scripts/run_experiments.py --models m05_lgbm_raw,m06_lgbm_ratio --targets ogle --max-folds 8   # duman testi
  python scripts/run_experiments.py --out runs/ana --report-only            # yalniz rapor/ensemble yeniden uret
Cikti: runs/<zaman>/  (parts/, predictions.csv, metrics_long.csv, report.md, plots/, config.json)
"""
import os

# Her surecte kutuphane is parcacigi sayisini 1'e sabitle (sunucuyu yormamak icin)
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import json  # noqa: E402
import platform  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from datetime import datetime  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd  # noqa: E402

from mealforecast.backtest import run_backtest  # noqa: E402
from mealforecast.config import RUNS_DIR  # noqa: E402
from mealforecast.data import load_table  # noqa: E402
from mealforecast.evaluation import add_ensembles, restrict_common  # noqa: E402
from mealforecast.models.registry import ALL_MODELS, MODELS, ORDER  # noqa: E402
from mealforecast.report import build_report  # noqa: E402


def _task(args):
    model, target, gap, first_test, max_folds, part, nice = args
    if nice and hasattr(os, "nice"):
        try:
            os.nice(nice)
        except OSError:
            pass
    df = load_table()
    r = run_backtest(model, target, gap, df, first_test=first_test, max_folds=max_folds, verbose=True)
    if len(r):
        r.to_csv(part, index=False)
    return model, target, gap, len(r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="all", help="all | virgullu model adlari")
    ap.add_argument("--include-optional", action="store_true", help="opsiyonel modeller (TabPFN) dahil")
    ap.add_argument("--targets", default="ogle,aksam")
    ap.add_argument("--gap-weeks", default="3,0", help="3=yarisma kosulu, 0=son hafta verisi eklenirse")
    ap.add_argument("--first-test", default="2024-02-26")
    ap.add_argument("--max-folds", type=int, default=None, help="yalniz son N test haftasi (duman testi)")
    ap.add_argument("--n-jobs", type=int, default=1, help="paralel surec sayisi (varsayilan 1 = sirali)")
    ap.add_argument("--nice", type=int, default=10, help="Linux oncelik degeri (yuksek = daha az CPU baskisi)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--report-only", action="store_true")
    a = ap.parse_args()

    if a.models == "all":
        models = [m for m in ORDER if m in (ALL_MODELS if a.include_optional else MODELS)]
    else:
        models = a.models.split(",")
    targets = a.targets.split(",")
    gaps = [int(x) for x in a.gap_weeks.split(",")]
    out = Path(a.out) if a.out else RUNS_DIR / datetime.now().strftime("%Y%m%d-%H%M%S")
    parts_dir = out / "parts"
    parts_dir.mkdir(parents=True, exist_ok=True)

    tasks = []
    for g in gaps:
        for m in models:
            for t in targets:
                part = parts_dir / f"{m}__{t}__gap{g}.csv"
                if not part.exists():
                    tasks.append((m, t, g, a.first_test, a.max_folds, str(part), a.nice))
    t0 = time.time()
    if not a.report_only:
        print(f"{len(tasks)} gorev kaldi, n_jobs={a.n_jobs} -> {out}", flush=True)
        if a.n_jobs <= 1:
            for t in tasks:
                try:
                    print("tamam:", _task(t), flush=True)
                except Exception as e:
                    print("HATA", t[:3], repr(e), flush=True)
        else:
            with ProcessPoolExecutor(max_workers=a.n_jobs) as ex:
                futs = {ex.submit(_task, t): t for t in tasks}
                for f in as_completed(futs):
                    try:
                        print("tamam:", f.result(), flush=True)
                    except Exception as e:
                        print("HATA", futs[f][:3], repr(e), flush=True)

    files = sorted(parts_dir.glob("*.csv"))
    if not files:
        sys.exit("hic sonuc uretilmedi")
    pred = pd.concat([pd.read_csv(f, parse_dates=["date", "week"]) for f in files], ignore_index=True)
    pred = restrict_common(add_ensembles(pred))
    pred.to_csv(out / "predictions.csv", index=False)
    try:
        commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=Path(__file__).resolve().parents[1],
                                         text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        commit = "bilinmiyor"
    meta = dict(zaman=datetime.now().isoformat(timespec="seconds"), commit=commit,
                n_model=pred.loc[~pred["model"].str.startswith("ens_"), "model"].nunique(),
                models=",".join(sorted(pred["model"].unique())), targets=a.targets, gap_weeks=a.gap_weeks,
                first_test=a.first_test, max_folds=a.max_folds, n_jobs=a.n_jobs,
                sure_sn=round(time.time() - t0), python=platform.python_version(), host=platform.node())
    (out / "config.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    build_report(pred, out, meta)
    print(f"bitti: {meta['sure_sn']} sn. Rapor: {out / 'report.md'}")


if __name__ == "__main__":
    main()
