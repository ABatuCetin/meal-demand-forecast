# data/ klasoru (git'e GIRMEZ)

Bu klasorun icerigi `.gitignore` ile dislanmistir; yalnizca bu dosya izlenir.
Yarisma verisi (GSU Bilgi Islem / SKS) yalnizca bu yarisma icin verilmistir ve ucuncu kisilerle paylasilamaz.
Veriyi GitHub'a, herkese acik bir yere veya baska bir servise YUKLEMEYIN. Sunucuya yalnizca kendi
sunucunuza, SSH uzerinden (scp/rsync) kopyalayin.

## Beklenen yerlesim

```
data/
  raw/        # yarisma tarafindan verilen dosyalar + elle eklenenler
    yemekhane_kapi_gunluk_2023_2026.xlsx
    yemekhane_kapi_haftalik_2023_2026.xlsx
    akademik_takvim_ve_tatiller_2023_2026.xlsx   (sayfalar: gunluk_takvim, resmi_tatiller, kaynaklar)
    yemek_menusu_2023_2026.xlsx                  (sayfalar: menu_gunluk, menu_kalem, kapsam, aciklama)
    personel_yemekhanesi_gunluk_2023_2026.xlsx   (su an modelde kullanilmiyor)
    ornek_veri_2025_10.xlsx, Veri_Seti_Raporu.pdf, Toplanmis_Gostergeler.pdf
    ek_yemekhane_*.csv        # (opsiyonel) elle eklenen haftalar: Tarih,OgleYemegi,AksamYemegi
  external/   # internetten toplanan / elle derlenen yardimci veriler
    kerem_dis_etkenler.xlsx   (sayfa: olaylar, gsu_resmi_etkinlikler, hava_ve_yemek_gunluk, aciklama)
    hava_open_meteo_arsiv.csv, hava_open_meteo_tahminarsiv.csv, hava_open_meteo_tahmin_<tarih>.csv
    hazirlik_calisma_haftalari.csv, sinav_programlari_gunluk_ham.csv, sinav_programlari_kaynaklar.csv
    kontenjan_ogrenci_sayilari_genel.csv, kontenjan_ogrenci_sayilari_bolum.csv
    yemek_fiyat_gecmisi_gsu.csv, ulasim_rayli_gunluk_ibb_2023_2025.csv
    yemek_menusu_2026_11_16_2026_12_18_gunluk.csv, ..._kalem.csv
  features/   # build_features.py ciktisi (otomatik uretilir)
    model_ozellik_tablosu_gunluk.csv
```

## Sunucuya aktarim (kendi bilgisayarinizdan, PowerShell)

```powershell
# SUNUCU_KULLANICI@SUNUCU_ADRES ve hedef yolu kendinize gore degistirin
scp -r data SUNUCU_KULLANICI@SUNUCU_ADRES:~/meal-demand-forecast/
```

Sunucuda `python -m mealforecast.build_features` ile ozellik tablosu yeniden uretilebilir
(`PYTHONPATH=src`). Ayrintilar icin CLAUDE.md.
