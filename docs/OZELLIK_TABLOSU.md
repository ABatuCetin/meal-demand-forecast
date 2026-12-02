# model_ozellik_tablosu_gunluk.csv

Üretim: `PYTHONPATH=src python -m mealforecast.build_features` (data/raw ve data/external altındaki indirilmiş dosyalardan, internet gerekmez). Çıktı: `data/features/model_ozellik_tablosu_gunluk.csv`.
Kapsam: 2023-09-01 – 2026-12-31 (1.218 gün, 70 sütun). Hedefler 13.11.2026'ya kadar dolu, sonrası boş.

Bilinçli olarak YOK: turnike sayıları, saat dilimi dağılımları, GirenVeOgleYiyen (tahmin anında bilinmiyor, sızıntı riski).

| Grup | Sütunlar | Not |
|---|---|---|
| Takvim | HaftaninGunu, AkademikYil, Donem, AkademikGunTipi, ResmiTatil, Arefe, Ramazan | 2026-27 Güz için 21 Aralık final, 19 Aralık ders sonu eklendi |
| Dönem haftası | DonemHaftasi, FinaleKalanHafta, SonDersHaftasinaKalanHafta | Hedef hafta (7–11 Aralık 2026): hafta 13, finale 2, son ders haftasına 1. SonDers... sütunu geçmiş yıllarla en tutarlı analog verir |
| Hazırlık | FHZ_CalismaHaftasi, TekrarHaftasiTumFakulte | 2026-27 için yalnız Kasım ve Mart; Ocak/Haziran yayımlı değil |
| Sınav | AraSinavGirdi, FinalSinavGirdi, ButunlemeGirdi, SinavHaftasiProxy | Fakülte sınav programlarından; MTF eski programlar eksik (taranmış PDF) |
| Kütüphane | KutuphaneKapanisSaati_normal, ..._bilinen_ozel | Normal 20:00 (Pzt–Cum), 17:00 (Cmt). Özel saatler yalnız 2026 Kasım ara sınavı (2–5, 9–12 Kasım 24:00; 6, 13 Kasım 22:00). Geçmiş yıllar için resmî veri yok, SinavHaftasiProxy kullanın |
| Köprü | KopruGunu, TatilSonrasiIlkGun, TatilOncesiSonGun | Hesaplanmış |
| Olaylar | Olay_KampusKapanisi, Olay_Valilik_AKOM, Olay_Boykot_Eylem, Olay_VapurIptali, Olay_AcikHavaSinema | kerem_dis_etkenler.xlsx (yalnız geçmiş olaylar; gelecek için elle) |
| Hava | Hava_TMax, TMin, HissedilenMin, Yagis_mm, Kar_cm, RuzgarMax, Hamle, GunUzunlugu_saat | Open-Meteo "Historical Forecast" (o gün yayımlanmış tahmin; eğitim/tahmin tutarlı). 4 Aralık sonrası 3 Aralık tarihli tahmin anlık görüntüsü; Cuma günü yenileyin |
| Hava (gerçekleşen) | Hava_Gerceklesen_Yagis_mm, Hava_Gerceklesen_Hamle | Yalnız analiz için, modele koymayın |
| Fiyat | Fiyat_Ogle_TL, Fiyat_Aksam_TL, Fiyat_Evre, Fiyat_Guven, Fiyat_EvreSonrasiGun | Haberlerden kısmi, 2024-09-23 ve 2025-02-17 tarihleri yaklaşık; 2026-09-14'ten 55/65 TL kullanıcıdan |
| Öğrenci | Ogrenci_FakulteLisans, Ogrenci_YKSKontenjan | İdare faaliyet raporları; 2026-27 = 2025-26 (resmî veri yok) |
| Menü | menu_ogle_*, menu_aksam_*, menu_vegan_var | Anahtar kelime bayrakları; 2023-09 – 13.11.2026 ve 16.11 – 18.12.2026 (hedef hafta dahil) |
| Hedef | HEDEF_OgleYemegi, HEDEF_AksamYemegi, VeriUyarisi | VeriUyarisi dolu günler (15–16 Ekim 2026) eğitimde ayrı ele alınmalı |

Eksikler: 14–27 Kasım arasında yemekhane verisi yok (kullanıcı ekleyecek), Beşiktaş maç günleri, kamu idari izin günleri (yalnız Kerem'in listesindekiler), TÜİK enflasyon, ulaşım (İBB 2026'yı kapsamıyor).
