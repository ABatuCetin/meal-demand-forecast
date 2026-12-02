"""Gunluk model ozellik tablosu uretir (2023-09-01 .. 2026-12-31).

Calistirma (proje kokunden):  python -m mealforecast.build_features   (PYTHONPATH=src)
Girdiler data/raw ve data/external altindaki indirilmis dosyalardir (internet gerekmez).
Kullanicinin elle ekledigi yemekhane haftalari: data/raw/ek_yemekhane_*.csv
  sutunlar: Tarih,OgleYemegi,AksamYemegi  (opsiyonel: TurnikeGiris) - ana dosyayi gunceller/uzatir.
Cikti: data/features/model_ozellik_tablosu_gunluk.csv

Onemli: tablo yalnizca "tahmin gununden once bilinebilen" ozellikleri ve
hedefleri (OgleYemegi, AksamYemegi) icerir. Turnike sayilari bilerek konmadi.
"""
import csv
import datetime as dt
from collections import defaultdict
from pathlib import Path

import openpyxl

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data"
D = dt.date


def locate(name):
    for sub in ("raw", "external", "features"):
        p = DATA / sub / name
        if p.exists():
            return p
    raise FileNotFoundError(f"{name} data/raw, data/external veya data/features altinda yok")


def xl_rows(name, sheet=None):
    wb = openpyxl.load_workbook(locate(name), read_only=True, data_only=True)
    ws = wb[sheet] if sheet else wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    head = rows[0]
    return [dict(zip(head, r)) for r in rows[1:]]


def csv_rows(name):
    with open(locate(name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def iso(s):
    return D.fromisoformat(str(s)[:10])


START, END = D(2023, 9, 1), D(2026, 12, 31)
days = [START + dt.timedelta(n) for n in range((END - START).days + 1)]

# ---------------- takvim ----------------
cal = {iso(r["Tarih"]): r for r in xl_rows("akademik_takvim_ve_tatiller_2023_2026.xlsx", "gunluk_takvim")}


def cal_get(d):
    if d in cal:
        r = cal[d]
        return dict(yil=r["AkademikYil"], donem=r["Donem"], tip=r["AkademikGunTipi"],
                    tatil=int(r["ResmiTatil"] or 0), arefe=int(r["Arefe"] or 0), ramazan=int(r["Ramazan"] or 0))
    # 2026-27 Guz takvimi (gsu.edu.tr): ders 19 Aralik'a, final 21 Aralik 2026 - 3 Ocak 2027
    if d <= D(2026, 12, 19):
        tip = "Ders"
    elif d <= D(2027, 1, 3):
        tip = "Yarıyıl sonu sınavı"
    else:
        tip = "Yariyil tatili"
    return dict(yil="2026-2027", donem="Güz", tip=tip, tatil=1 if d == D(2027, 1, 1) else 0, arefe=0, ramazan=0)


# donem baslangiclari (ders haftasi 1) ve final baslangiclari
TERM_START = {("2023-2024", "Güz"): D(2023, 10, 2), ("2023-2024", "Bahar"): D(2024, 2, 12),
              ("2024-2025", "Güz"): D(2024, 9, 23), ("2024-2025", "Bahar"): D(2025, 2, 10),
              ("2025-2026", "Güz"): D(2025, 9, 22), ("2025-2026", "Bahar"): D(2026, 2, 9),
              ("2026-2027", "Güz"): D(2026, 9, 14)}
FINAL_START = {}
for d in sorted(cal):
    r = cal[d]
    if r["AkademikGunTipi"] == "Yarıyıl sonu sınavı":
        FINAL_START.setdefault((r["AkademikYil"], r["Donem"]), d)
FINAL_START[("2026-2027", "Güz")] = D(2026, 12, 21)
LAST_DERS = {}
for d in sorted(cal):
    r = cal[d]
    if r["AkademikGunTipi"] == "Ders":
        LAST_DERS[(r["AkademikYil"], r["Donem"])] = d
LAST_DERS[("2026-2027", "Güz")] = D(2026, 12, 18)


def monday(d):
    return d - dt.timedelta(d.weekday())


# ---------------- sinav programlari ----------------
sinav = defaultdict(lambda: defaultdict(int))
for r in csv_rows("sinav_programlari_gunluk_ham.csv"):
    sinav[iso(r["Tarih"])][r["Tur"]] += int(r["SinavGirdiSayisi"])

# ---------------- hazirlik calisma haftalari ----------------
fhz = set()
tekrar_tum = set()
for r in csv_rows("hazirlik_calisma_haftalari.csv"):
    a, b = iso(r["Baslangic"]), iso(r["Bitis"])
    for n in range((b - a).days + 1):
        x = a + dt.timedelta(n)
        if r["Kapsam"].startswith("FHZ"):
            fhz.add(x)
        if "Fakülteler" in r["Kapsam"]:
            tekrar_tum.add(x)

# ---------------- kampus olaylari (Kerem) ----------------
olay = defaultdict(set)
for r in xl_rows("kerem_dis_etkenler.xlsx", "olaylar"):
    olay[iso(r["Tarih"])].add(r["Tür"])

# ---------------- hava (tahmin arsivi + guncel tahmin) ----------------
hava = {}
tahmin_dosyalari = sorted(p.name for p in (DATA / "external").glob("hava_open_meteo_tahmin_20*.csv"))
for name in ["hava_open_meteo_tahminarsiv.csv"] + tahmin_dosyalari:
    for r in csv_rows(name):
        if r["temperature_2m_max"] != "":
            hava[iso(r["Tarih"])] = r
hava_ars = {iso(r["Tarih"]): r for r in csv_rows("hava_open_meteo_arsiv.csv")}


def f(x):
    try:
        return round(float(x), 2)
    except (TypeError, ValueError):
        return ""


# ---------------- menu ----------------
TR = str.maketrans("İıŞşĞğÜüÖöÇç", "IISSGGUUOOCC")


def norm(s):
    return (s or "").translate(TR).upper()


menu = {}
for r in xl_rows("yemek_menusu_2023_2026.xlsx", "menu_gunluk"):
    menu[iso(r["Tarih"])] = dict(ogle=r["OgleMenu"], aksam=r["AksamMenu"],
                                 vogle=r["VeganOgleMenu"], vaksam=r["VeganAksamMenu"])
for _mf in sorted(p.name for p in (DATA / "external").glob("yemek_menusu_20*_gunluk.csv")):
    for r in csv_rows(_mf):
        menu[iso(r["Tarih"])] = dict(ogle=r["OgleMenu"], aksam=r["AksamMenu"],
                                     vogle=r["VeganOgleMenu"], vaksam=r["VeganAksamMenu"])

KW = {
    "tavuk": ["TAVUK", "PILIC", "HINDI", "CITIR", "KANAT"],
    "et_kofte": ["ETLI", "KOFTE", "KEBAP", "KIYMA", "DONER", "KAVURMA", "BIFTEK", "SOTE", "TAS KEB", "ROSTO", "ANKARA TAVA"],
    "balik": ["BALIK", "SOMON", "HAMSI", "LEVREK", "TON "],
    "makarna": ["MAKARNA", "SPAGETTI", "ERISTE", "MANTI", "LAZANYA"],
    "hamur_borek": ["BOREK", "PIDE", "PIZZA", "LAHMACUN", "POGACA", "GOZLEME"],
    "baklagil": ["NOHUT", "FASULYE", "MERCIMEK", "BARBUNYA", "KURU"],
    "pilav_bulgur": ["PILAV", "BULGUR"],
    "tatli_serbetli": ["BAKLAVA", "KADAYIF", "TULUMBA", "REVANI", "SEKERPARE", "SARIBURMA", "LOKMA", "HELVA"],
    "tatli_sutlu": ["SUTLAC", "KAZANDIBI", "PUDING", "SUPANGLE", "KESKUL", "TRILECE", "PROFITEROL", "MUHALLEBI"],
    "ayran": ["AYRAN"],
}


def menu_feats(txt, pre):
    t = norm(txt)
    out = {f"{pre}_kalem": len([x for x in (txt or "").split("|") if x.strip()]) if txt else ""}
    for k, words in KW.items():
        out[f"{pre}_{k}"] = (1 if any(w in t for w in words) else 0) if txt else ""
    return out


# ---------------- hedefler ----------------
hed = {iso(r["Tarih"]): r for r in xl_rows("yemekhane_kapi_gunluk_2023_2026.xlsx")}
# kullanicinin elle ekledigi haftalar (varsa) ana veriyi gunceller
for ek in sorted((DATA / "raw").glob("ek_yemekhane_*.csv")):
    with open(ek, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            d0 = iso(r["Tarih"])
            hed[d0] = dict(hed.get(d0, {}), Tarih=r["Tarih"],
                           OgleYemegi=int(r["OgleYemegi"]) if r.get("OgleYemegi", "") != "" else None,
                           AksamYemegi=int(r["AksamYemegi"]) if r.get("AksamYemegi", "") != "" else None,
                           VeriUyarisi=hed.get(d0, {}).get("VeriUyarisi"))

# ---------------- fiyat evreleri (haberlerden, KISMEN BELIRSIZ) ----------------
FIYAT = [  # (baslangic, ogle, aksam, evre, guven)
    (D(2023, 9, 1), 13.5, 16.5, 0, "orta"),
    (D(2024, 3, 1), 22.0, 26.0, 1, "orta"),      # Subat 2024 sonu / Mart 2024 (veri: 11 Mart'ta adim)
    (D(2024, 9, 23), 30.8, 36.4, 2, "dusuk"),    # tam tarih bilinmiyor (2024 yili icinde)
    (D(2025, 2, 17), 50.0, 60.0, 3, "dusuk"),    # sol haberi ~Subat 2025
    (D(2026, 9, 14), 55.0, 65.0, 4, "kullanici"),  # kullanici: su an 55/65, Guz 2026 oncesi tek artis
]


def fiyat(d):
    cur = FIYAT[0]
    for x in FIYAT:
        if d >= x[0]:
            cur = x
    return cur


# ---------------- ogrenci sayilari ----------------
OGR = {"2023-2024": (2878, 442), "2024-2025": (2923, 457), "2025-2026": (2974, 451), "2026-2027": (2974, 451)}

# ---------------- kutuphane (Suna Kirac, resmi sayfa) ----------------
KUT_OZEL = {}
for n in (2, 3, 4, 5, 9, 10, 11, 12):
    KUT_OZEL[D(2026, 11, n)] = 24
for n in (6, 13):
    KUT_OZEL[D(2026, 11, n)] = 22


def kut_normal(d):
    if d.weekday() <= 4:
        return 20
    if d.weekday() == 5:
        return 17
    return 0


# sinav haftasi proxy: o hafta (Pzt-Cmt) herhangi bir fakultede ara/final/but girdisi var
sinav_haftalari = {monday(d) for d, v in sinav.items() if any(v.get(k) for k in ("Ara", "Final", "But"))}

# ---------------- tatil / kopru ----------------
def tatil_mi(d):
    c = cal_get(d)
    return c["tatil"] == 1


def hafta_sonu(d):
    return d.weekday() >= 5


def kapali(d):
    return hafta_sonu(d) or tatil_mi(d)


rows = []
for d in days:
    c = cal_get(d)
    key = (c["yil"], c["donem"])
    ts = TERM_START.get(key)
    fs = FINAL_START.get(key)
    donem_haftasi = ""
    if ts and d >= ts:
        donem_haftasi = (d - ts).days // 7 + 1
    finale = ""
    if fs:
        finale = (monday(fs) - monday(d)).days // 7
    son_ders = ""
    if key in LAST_DERS:
        son_ders = (monday(LAST_DERS[key]) - monday(d)).days // 7
    kopru = 0
    if not kapali(d) and d.weekday() < 5:
        onceki, sonraki = d - dt.timedelta(1), d + dt.timedelta(1)
        # iki yani da kapali (hafta sonu/tatil) ve en az biri resmi tatil -> kopru gunu
        if kapali(onceki) and kapali(sonraki) and (tatil_mi(onceki) or tatil_mi(sonraki)):
            kopru = 1
    tatil_sonrasi_ilk = int(not kapali(d) and d.weekday() < 5 and tatil_mi(d - dt.timedelta(1) * (1 if d.weekday() else 3)))
    tatil_oncesi_son = int(not kapali(d) and d.weekday() < 5 and tatil_mi(d + dt.timedelta(1 if d.weekday() < 4 else 3)))
    v = sinav.get(d, {})
    h = hava.get(d, {})
    ha = hava_ars.get(d, {})
    fy = fiyat(d)
    ogr = OGR.get(c["yil"], ("", ""))
    mn = menu.get(d)
    mf = {}
    if mn:
        mf.update(menu_feats(mn["ogle"], "menu_ogle"))
        mf.update(menu_feats(mn["aksam"], "menu_aksam"))
        mf["menu_vegan_var"] = 1 if (mn["vogle"] or mn["vaksam"]) else 0
    else:
        for pre in ("menu_ogle", "menu_aksam"):
            for k in ["kalem"] + list(KW):
                mf[f"{pre}_{k}"] = ""
        mf["menu_vegan_var"] = ""
    o = olay.get(d, set())
    t = hed.get(d)
    rows.append({
        "Tarih": d.isoformat(), "HaftaninGunu": d.isoweekday(), "AkademikYil": c["yil"], "Donem": c["donem"],
        "AkademikGunTipi": c["tip"], "ResmiTatil": c["tatil"], "Arefe": c["arefe"], "Ramazan": c["ramazan"],
        "DonemHaftasi": donem_haftasi, "FinaleKalanHafta": finale, "SonDersHaftasinaKalanHafta": son_ders,
        "FHZ_CalismaHaftasi": int(d in fhz), "TekrarHaftasiTumFakulte": int(d in tekrar_tum),
        "AraSinavGirdi": v.get("Ara", 0), "FinalSinavGirdi": v.get("Final", 0), "ButunlemeGirdi": v.get("But", 0),
        "SinavHaftasiProxy": int(monday(d) in sinav_haftalari),
        "KutuphaneKapanisSaati_normal": kut_normal(d),
        "KutuphaneKapanisSaati_bilinen_ozel": KUT_OZEL.get(d, ""),
        "KopruGunu": kopru, "TatilSonrasiIlkGun": tatil_sonrasi_ilk, "TatilOncesiSonGun": tatil_oncesi_son,
        "Olay_KampusKapanisi": int("Kampüs kapanışı" in o), "Olay_Valilik_AKOM": int("Valilik / AKOM" in o),
        "Olay_Boykot_Eylem": int("Eylem / boykot" in o), "Olay_VapurIptali": int("Vapur iptali" in o),
        "Olay_AcikHavaSinema": int("Kampüs etkinliği (AHS)" in o),
        "Hava_TMax": f(h.get("temperature_2m_max")), "Hava_TMin": f(h.get("temperature_2m_min")),
        "Hava_HissedilenMin": f(h.get("apparent_temperature_min")),
        "Hava_Yagis_mm": f(h.get("precipitation_sum")), "Hava_Kar_cm": f(h.get("snowfall_sum")),
        "Hava_RuzgarMax": f(h.get("wind_speed_10m_max")), "Hava_Hamle": f(h.get("wind_gusts_10m_max")),
        "Hava_GunUzunlugu_saat": f(float(h["daylight_duration"]) / 3600) if h.get("daylight_duration") not in (None, "") else "",
        "Hava_Gerceklesen_Yagis_mm": f(ha.get("precipitation_sum")), "Hava_Gerceklesen_Hamle": f(ha.get("wind_gusts_10m_max")),
        "Fiyat_Ogle_TL": fy[1], "Fiyat_Aksam_TL": fy[2], "Fiyat_Evre": fy[3], "Fiyat_Guven": fy[4],
        "Fiyat_EvreSonrasiGun": (d - fy[0]).days,
        "Ogrenci_FakulteLisans": ogr[0], "Ogrenci_YKSKontenjan": ogr[1],
        **mf,
        "HEDEF_OgleYemegi": t["OgleYemegi"] if t and t["OgleYemegi"] is not None else "",
        "HEDEF_AksamYemegi": t["AksamYemegi"] if t and t["AksamYemegi"] is not None else "",
        "VeriUyarisi": (t["VeriUyarisi"] or "") if t else "",
    })

out = DATA / "features" / "model_ozellik_tablosu_gunluk.csv"
out.parent.mkdir(parents=True, exist_ok=True)
with open(out, "w", newline="", encoding="utf-8-sig") as fo:
    w = csv.DictWriter(fo, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(len(rows), "satir,", len(rows[0]), "sutun ->", out)
