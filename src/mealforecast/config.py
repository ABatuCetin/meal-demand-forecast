"""Proje sabitleri. Yollar proje kokune gore (BASE) cozulur, sunucuda da calisir."""
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data"
FEATURES_CSV = DATA / "features" / "model_ozellik_tablosu_gunluk.csv"
RUNS_DIR = BASE / "runs"
OUTPUTS_DIR = BASE / "outputs"

# Yemekhanenin acik oldugu varsayilan gun tipleri (veriden: bunlar disinda ortalama ~0)
OPEN_TYPES = {"Ders", "Yarıyıl sonu sınavı"}

# hedef kisa ad -> tablo sutunu
TARGETS = {"ogle": "HEDEF_OgleYemegi", "aksam": "HEDEF_AksamYemegi"}
# "yemekhane acikti" sayilmasi icin asgari deger (kapanis/ariza gunlerini egitimden ayirir)
MIN_OPEN = {"ogle": 150, "aksam": 30}

# Cuma'dan tahmin: son bilinen veri ile hedef hafta arasindaki tam bos hafta sayisi
# 3 = yarisma kosulu (veri 13 Kasim'a kadar, hedef 7 Aralik). 0 = son hafta verisi eklenirse.
DEFAULT_GAP_WEEKS = 3

# Hedef donemine benzer haftalar (Guz, son ders haftasina 0-2 hafta kala, donemin 11+ haftasi)
SEED = 42

CAL_FEATURES = [
    "dow", "DonemHaftasi", "SonDers", "FinaleKalan", "FHZ", "SinavProxy",
    "AraSinavGirdi", "FinalSinavGirdi", "KopruGunu", "TatilSonrasiIlkGun",
    "TatilOncesiSonGun", "Ramazan", "is_guz",
]
WEEK_FEATURES = ["HaftaTatilGunu", "HaftaHamleMax", "HaftaYagisToplam", "HaftaTMaxOrt"]
WX_FEATURES = ["Hava_TMax", "Hava_TMin", "Hava_Yagis_mm", "Hava_Kar_cm", "Hava_RuzgarMax",
               "Hava_Hamle", "Hava_GunUzunlugu_saat"]
PRICE_FEATURES = ["Fiyat_Evre", "Fiyat_EvreSonrasiGun"]
ENROLL_FEATURES = ["Ogrenci_FakulteLisans"]
LEVEL_FEATURES = ["L1", "L4", "LC", "AGE"]
