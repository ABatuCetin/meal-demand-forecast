"""GSU yemek menusu sayfasindan (haftalik gorunum) menuleri ceker.

Kaynak: https://gsu.edu.tr/tr/kesfet/kampuste-yasam/yemek-menusu?tarih=YYYY-MM-DD  (ileri haftalar yayimli)
Cikti: data/external/yemek_menusu_<bas>_<bit>_gunluk.csv ve _kalem.csv. build_features bu dosyalari
'yemek_menusu_2026_11_16_2026_12_18_gunluk.csv' adiyla okur; baska aralik kullanirsaniz build_features.py'deki
dosya adini guncelleyin ya da --name ile ayni adi verin.
Kullanim: python -m mealforecast.collect.fetch_menu --start 2026-11-16 --weeks 5
"""
import argparse
import csv
import datetime as dt
import html
import re
import urllib.request
from collections import OrderedDict

from ..config import DATA

URL = "https://gsu.edu.tr/tr/kesfet/kampuste-yasam/yemek-menusu?tarih={}"


def fetch_week(day):
    req = urllib.request.Request(URL.format(day), headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")


def parse(page):
    days = {}
    for sec in re.split(r'<section class="ym-pano-gun', page)[1:]:
        sec = sec.split("</section>")[0]
        m = re.search(r'datetime="(\d{4}-\d{2}-\d{2})"', sec)
        if not m:
            continue
        d = m.group(1)
        for og in re.split(r'<div class="ym-pano-ogun">', sec)[1:]:
            ogun = re.search(r'ym-pano-ogun-baslik">([^<]+)<', og).group(1).strip()
            for mn in re.split(r'<div class="ym-h-menu', og)[1:]:
                tip = "Vegan" if "ym-h-menu--vegan" in mn[:40] else "Standart"
                for g in re.split(r'<div class="ym-grup', mn)[1:]:
                    gad = re.search(r'ym-grup-ad">([^<]+)<', g)
                    items = [html.unescape(x).strip() for x in re.findall(r"<li>([^<]+)</li>", g)]
                    for k, it in enumerate(items):
                        days.setdefault(d, []).append((ogun, tip, gad.group(1) if gad else "", k + 1, it))
    return days


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", required=True, help="ilk hafta icinde bir tarih")
    ap.add_argument("--weeks", type=int, default=5)
    ap.add_argument("--name", default=None, help="dosya adi govdesi (varsayilan: yemek_menusu_<bas>_<bit>)")
    a = ap.parse_args()
    s = dt.date.fromisoformat(a.start)
    days = {}
    for i in range(a.weeks):
        days.update(parse(fetch_week((s + dt.timedelta(weeks=i)).isoformat())))
    if not days:
        raise SystemExit("menu bulunamadi (sayfa yapisi degismis olabilir)")
    ks = sorted(days)
    name = a.name or f"yemek_menusu_{ks[0].replace('-', '_')}_{ks[-1].replace('-', '_')}"
    ext = DATA / "external"
    with open(ext / f"{name}_kalem.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Tarih", "Ogun", "MenuTipi", "Grup", "Sira", "Yemek", "Kaynak"])
        for d in ks:
            for r in days[d]:
                w.writerow([d, *r, URL.format("YYYY-MM-DD")])
    keys = [("Öğle yemeği", "Standart"), ("Akşam yemeği", "Standart"), ("Öğle yemeği", "Vegan"), ("Akşam yemeği", "Vegan")]
    with open(ext / f"{name}_gunluk.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Tarih", "OgleMenu", "AksamMenu", "VeganOgleMenu", "VeganAksamMenu"])
        for d in ks:
            o = OrderedDict()
            for ogun, tip, g, _, it in days[d]:
                if g in ("Ana Yemek", "Tatlı / Meyve"):
                    o.setdefault((ogun, tip), []).append(it)
            w.writerow([d] + [" | ".join(o.get(k, [])) for k in keys])
    print("yazildi:", name, len(ks), "gun", ks[0], "->", ks[-1])


if __name__ == "__main__":
    main()
