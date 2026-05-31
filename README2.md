# Pump Predictive Maintenance & Anomaly Detection — Endüstriyel SCADA Projesi

## Proje Amacı

Bu proje, endüstriyel bir santrifüj pompanın sensör verileri üzerinden kestirimci bakım (predictive maintenance) ve anomali tespiti yapmayı amaçlar. Gerçek bir SCADA/DCS ortamında, pompa arızalarını saatler öncesinden tespit ederek plansız duruşların ve yüksek maliyetlerin önüne geçmek hedeflenmiştir.

## Neden Bu Proje?

- **Gerçek Endüstriyel Problem:** Pompa arızaları, üretim kaybı ve güvenlik riski demektir. Erken uyarı ile bakım ekibi hazırlanabilir.
- **Veri Analisti Yetkinliği:** SCADA/OT dünyasını, veri analitiğiyle birleştirerek iş etkisi yüksek çözümler sunmak.
- **Portföy ve Mülakat:** Hem teknik derinlik hem de iş etkisi göstermek için ideal bir örnek.

## Proje Yapısı

```
pump-predictive-maintenance/
├── README2.md                      ← Bu dosya
├── GUIDE_TR.md                     ← Türkçe detaylı rehber
├── requirements.txt                ← Gerekli Python paketleri
├── .env.example                    ← DB bağlantı şablonu
├── compose.yaml                    ← PostgreSQL Docker için (opsiyonel)
│
├── data/
│   ├── raw/                        ← Orijinal sensör verisi (sensors.csv)
│   └── processed/                  ← Temizlenmiş veri
│
├── notebooks/
│   ├── 01_data_exploration.ipynb   ← Veri keşfi ve ilk analiz
│   ├── 02_feature_engineering.ipynb← Feature engineering
│   ├── 03_anomaly_detection.ipynb  ← Anomali tespiti
│   └── 04_results_visualization.ipynb ← Sonuç ve görselleştirme
│
├── src/
│   ├── data_loader.py              ← Veri yükleme fonksiyonları
│   ├── preprocessor.py             ← Eksik değer doldurma vb.
│   ├── z-score.py                  ← Z-score ile anomali
│   ├── iqr.py                      ← IQR ile anomali
│   ├── rolling_stat.py             ← Kayan pencere ile anomali
│   ├── isolation_forest.py         ← Isolation Forest ile anomali
│   ├── anomaly_detector.py         ← Hepsini tek noktadan import
│   ├── prediction.py               ← Lead time analizi
│   ├── db_connector.py             ← PostgreSQL alarm kaydı
│   ├── visualizer.py               ← Grafik fonksiyonları
│   └── __init__.py
│
├── reports/
│   ├── figures/
│   │   ├── correlation_heatmap.png ← Korelasyon ısı haritası
│   │   ├── lead_time_distribution.png ← Lead time histogramı
│   │   └── sensor_overview.png     ← Sensör özet grafikleri
│   └── pump_failure_analysis_report.md
│
├── sql/
│   └── alarm_log_schema.sql        ← Alarm tablosu ve view'lar
│
├── docs/
│   ├── production_architecture.md  ← Production mimarisi
│   ├── methodology.md              ← Yöntem açıklamaları
│   └── project_structure_explained.md
│
└── tests/
    ├── test_anomaly_detector.py
    └── test_preprocessor.py
```

## Nasıl Çalışır?

1. **Veri Yükleme:**
   - `data_loader.py` ile sensör verisi (CSV) yüklenir.
2. **Ön İşleme:**
   - `preprocessor.py` ile eksik değerler doldurulur, sensör seçimi yapılır.
3. **Anomali Tespiti:**
   - `anomaly_detector.py` üzerinden Z-score, IQR, Rolling Stat veya Isolation Forest fonksiyonları çağrılır.
4. **Lead Time Analizi:**
   - `prediction.py` ile arıza öncesi uyarı süresi (lead time) hesaplanır.
5. **Görselleştirme:**
   - `visualizer.py` ve notebooklar ile sonuçlar grafikleştirilir.
6. **Production (Opsiyonel):**
   - `production_monitor.py` ile canlı veri izlenir, anomali olursa alarm PostgreSQL'e kaydedilir.

## Kullanılan Yöntemler

- **Z-score:** Tek sensörde ani sapma tespiti.
- **IQR:** Çarpık dağılımlar için robust anomali tespiti.
- **Rolling Statistics:** Kayan pencere ile trend ve spike analizi.
- **Isolation Forest:** Çok değişkenli, etiketsiz (unsupervised) anomali tespiti.
- **Lead Time Analizi:** Arıza öncesi ilk anomali sinyalinin ne kadar erken çıktığını ölçer.

## Görsellerin Yeri

- Tüm önemli grafikler `reports/figures/` klasöründe PNG olarak bulunur:
  - Korelasyon ısı haritası: `correlation_heatmap.png`
  - Lead time dağılımı: `lead_time_distribution.png`
  - Sensör özetleri: `sensor_overview.png`
- Ek görseller notebooklarda ve rapor dosyasında üretilebilir.

## Neden PostgreSQL?

- Gerçek bir production ortamında, alarm ve anomali kayıtlarının merkezi bir veritabanında tutulması gerekir.
- Kodun hem CSV ile analiz hem de production alarm kaydı için esnek olması sağlanmıştır.
- Docker ile PostgreSQL kolayca başlatılabilir (`compose.yaml`).

## Projeyi Çalıştırmak İçin

1. Gerekli Python paketlerini yükle:
   ```bash
   pip install -r requirements.txt
   ```
2. PostgreSQL'i Docker ile başlat:
   ```bash
   docker compose up -d
   ```
3. SQL şemasını uygula:
   ```bash
   psql -h localhost -p 5436 -U postgres -d scada_historian -f sql/alarm_log_schema.sql
   ```
4. Notebookları adım adım çalıştır veya production kodunu başlat.

## Mülakat ve Portföyde Nasıl Anlatılır?

- "Gerçek bir SCADA ortamında, sensör verisiyle arıza öncüsü anomalileri tespit ettim. Hem istatistiksel hem makine öğrenmesi tabanlı yöntemler kullandım. Sonuçları production ortamında alarm tablosuna kaydederek, bakım ekibine erken uyarı sağlayacak bir sistem tasarladım. Tüm analiz ve kodlarım tekrar üretilebilir ve görselleştirilmiş şekilde portföyümde mevcut."

---

Daha fazla detay ve teknik açıklama için `GUIDE_TR.md` ve notebooklara bakabilirsiniz.
