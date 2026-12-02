"""Markdown rapor ve (varsa) grafikler."""
from pathlib import Path

import pandas as pd

from .evaluation import metrics_table

KEY_SUBSETS = ["tum", "normal", "hedef_benzeri_siki", "hedef_benzeri_genis", "hedef_benzeri_genis_normal"]


def fmt_table(df, nd=1):
    """Bagimliliksiz markdown tablo (tabulate gerektirmez)."""
    cols = [str(c) for c in df.columns]
    rows = []
    for _, r in df.iterrows():
        cells = []
        for v in r:
            if isinstance(v, float):
                cells.append("" if v != v else f"{v:.{nd}f}")
            else:
                cells.append(str(v))
        rows.append("| " + " | ".join(cells) + " |")
    nl = chr(10)
    head = "| " + " | ".join(cols) + " |" + nl + "|" + "|".join(["---"] * len(cols)) + "|"
    return head + nl + nl.join(rows)


def build_report(pred, out_dir, meta=None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    m = metrics_table(pred)
    m.to_csv(out_dir / "metrics_long.csv", index=False)
    lines = ["# Model performans raporu", ""]
    if meta:
        lines += ["```", *[f"{k}: {v}" for k, v in meta.items()], "```", ""]
    lines += [
        "Tum modeller ayni satirlar uzerinde karsilastirilir (ortak tahmin edilen gunler).",
        "- `tum`: geriye donuk testteki tum yemekhane-acik-kural gunleri (kapanis/ariza gunleri dahil)",
        "- `normal`: kapanis, kart kesintisi, boykot ve hedef<esik gunleri haric",
        "- `hedef_benzeri_siki`: Guz, son ders haftasina 1 hafta kala (hedef hafta tipi; yilda 1 hafta -> az ornek!)",
        "- `hedef_benzeri_genis`: Guz, son ders haftasina 0-2 hafta kala ve donem haftasi >= 11",
        "",
    ]
    for (target, gap), g in m.groupby(["target", "gap"]):
        piv = g.pivot(index="model", columns="subset", values="rmse")
        cols = [c for c in KEY_SUBSETS if c in piv.columns]
        piv = piv[cols].sort_values("normal" if "normal" in cols else cols[0])
        nn = g.groupby("subset")[["n", "n_weeks"]].first()
        lines += [f"## Hedef: {target} | bosluk (gap) = {gap} hafta", "", "### RMSE", "",
                  fmt_table(piv.reset_index()), "", "Ornek sayilari (satir / hafta): " +
                  ", ".join(f"{s}: {int(nn.loc[s, 'n'])}/{int(nn.loc[s, 'n_weeks'])}" for s in cols if s in nn.index), ""]
        extra = g[g["subset"].isin(["normal", "hedef_benzeri_genis"])].pivot(index="model", columns="subset",
                                                                               values=["mae", "bias"])
        extra.columns = [f"{a}_{b}" for a, b in extra.columns]
        lines += ["### MAE ve sapma (bias = tahmin - gercek)", "", fmt_table(extra.reset_index()), ""]
        # hedef-benzeri haftalarin gun gun dokumu
        ts = pred[(pred["target"] == target) & (pred["gap"] == gap) & pred["tl_strict"]]
        if not ts.empty:
            d = ts.pivot_table(index=["date", "y"], columns="model", values="pred").reset_index()
            d["date"] = d["date"].dt.strftime("%Y-%m-%d")
            lines += ["### Hedef-benzeri (siki) haftalar: gun gun tahminler", "", fmt_table(d.round(0)), ""]
    (out_dir / "report.md").write_text("\n".join(lines), encoding="utf-8")
    try:
        _plots(pred, m, out_dir)
    except Exception as e:  # grafik opsiyonel
        print("grafik atlandi:", e)
    return m


def _plots(pred, m, out_dir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    pdir = Path(out_dir) / "plots"
    pdir.mkdir(exist_ok=True)
    for (target, gap), g in pred.groupby(["target", "gap"]):
        sc = m[(m["target"] == target) & (m["gap"] == gap) & (m["subset"] == "normal")].sort_values("rmse")
        best = list(sc["model"].head(4))
        s = g[g["tl_broad"] & g["model"].isin(best + ["ens_mean"])]
        truth = g[g["model"] == best[0]].sort_values("date") if best else None
        fig, ax = plt.subplots(figsize=(11, 4))
        for mod, gg in s.groupby("model"):
            gg = gg.sort_values("date")
            ax.plot(gg["date"], gg["pred"], marker="o", ms=3, lw=0.8, label=mod)
        t = g[g["tl_broad"]].drop_duplicates("date").sort_values("date")
        ax.plot(t["date"], t["y"], "k-", lw=1.5, label="gercek")
        ax.set_title(f"{target} gap={gap}: hedef benzeri haftalar")
        ax.legend(fontsize=7)
        fig.tight_layout()
        fig.savefig(pdir / f"hedef_benzeri_{target}_gap{gap}.png", dpi=120)
        plt.close(fig)
