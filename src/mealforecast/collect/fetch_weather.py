"""Open-Meteo'dan kampus (41.047 K, 29.025 D) hava verilerini indirir.

Uc dosya (data/external/):
  hava_open_meteo_arsiv.csv            gerceklesen hava (archive API; bugunden ~1 gun once biter)
  hava_open_meteo_tahminarsiv.csv      o gunler icin yayimlanmis TAHMIN (Historical Forecast API) -> modelde kullanilan
  hava_open_meteo_tahmin_<bugun>.csv   guncel 16 gunluk tahmin (hedef hafta icin; Cuma gunu yenileyin)
Yalnizca koordinat gonderilir. Model bazli tahmindir, istasyon olcumu degil (yarisma duyurusunda belirtilmeli).
"""
import csv
import datetime as dt
import json
import urllib.request

from ..config import DATA

LAT, LON = 41.047, 29.025
VARS = ("temperature_2m_max,temperature_2m_min,temperature_2m_mean,apparent_temperature_max,apparent_temperature_min,"
        "precipitation_sum,rain_sum,snowfall_sum,precipitation_hours,wind_speed_10m_max,wind_gusts_10m_max,"
        "wind_direction_10m_dominant,weather_code,daylight_duration,sunshine_duration,shortwave_radiation_sum")


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "meal-demand-forecast/1.0"})
    return json.loads(urllib.request.urlopen(req, timeout=120).read().decode())["daily"]


def _write(path, daily):
    keys = [k for k in daily if k != "time"]
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Tarih"] + keys)
        for i, t in enumerate(daily["time"]):
            w.writerow([t] + [daily[k][i] for k in keys])
    print("yazildi:", path, len(daily["time"]), "gun")


def main(start="2023-08-01"):
    today = dt.date.today()
    base = f"latitude={LAT}&longitude={LON}&daily={VARS}&timezone=Europe%2FIstanbul"
    ext = DATA / "external"
    ext.mkdir(parents=True, exist_ok=True)
    _write(ext / "hava_open_meteo_arsiv.csv", _get(
        f"https://archive-api.open-meteo.com/v1/archive?{base}&start_date={start}&end_date={today - dt.timedelta(days=1)}"))
    _write(ext / "hava_open_meteo_tahminarsiv.csv", _get(
        f"https://historical-forecast-api.open-meteo.com/v1/forecast?{base}&start_date={start}&end_date={today}"))
    for old in ext.glob("hava_open_meteo_tahmin_20*.csv"):
        old.unlink()
    _write(ext / f"hava_open_meteo_tahmin_{today}.csv", _get(f"https://api.open-meteo.com/v1/forecast?{base}&forecast_days=16"))


if __name__ == "__main__":
    main()
