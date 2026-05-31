# Proje Dosya ve Modül Bağlantıları Açıklaması

Bu dosya, projenin ana dosya ve modüllerinin birbirine nasıl bağlı olduğunu, hangi dosyanın ne iş yaptığını ve yapılan son düzenlemeleri özetler.

## Ana Klasörler ve Dosyalar

### 1. `src/` (Kaynak Kodları)

- **Amaç:** Tüm Python fonksiyonları ve modülleri burada bulunur. Analiz, anomali tespiti, veri işleme ve prodüksiyon kodları bu klasörde.

#### Temel Modüller:

- **`z-score.py`**: Z-score tabanlı anomali tespit fonksiyonu içerir.
- **`iqr.py`**: IQR (Interquartile Range) tabanlı anomali tespit fonksiyonu içerir.
- **`rolling_stat.py`**: Kayan pencere (rolling window) ile anomali tespiti fonksiyonları.
- **`isolation_forest.py`**: Isolation Forest algoritması ile çok değişkenli anomali tespiti fonksiyonu.
- **`db_connector.py`**: PostgreSQL veritabanı ile bağlantı ve alarm kaydı işlemleri.
- **`prediction.py`**: Arıza öncesi anomali sinyalinin ne kadar erken çıktığını (lead time) hesaplar.
- **`anomaly_detector.py`**: Diğer modüllerdeki anomali fonksiyonlarını tek bir yerden import ederek merkezi kullanım sağlar.
- **`data_loader.py`**: Sensör verisini CSV'den yükler.
- **`preprocessor.py`**: Eksik değer doldurma ve temel veri temizliği işlemleri.
- **`visualizer.py`**: Grafik ve görselleştirme fonksiyonları.
- **`__init__.py`**: src klasörünü Python paketi olarak tanımlar.

### 2. `notebooks/`

- **Amaç:** Analiz adımlarının Jupyter notebook formatında, adım adım ve görselleştirmeli olarak işlendiği dosyalar.
- **Durum:** Sadece `EDA.ipynb` mevcut, diğer adım adım notebooklar (01-04) henüz eksik.

### 3. `reports/`

- **Amaç:** Analiz sonuçlarının ve görsellerin saklandığı klasör.
- **`figures/`**: Korelasyon, lead time ve sensör özet grafiklerinin PNG çıktıları.
- **`pump_failure_analysis_report.md`**: Sonuç raporu (şablon olarak eklendi).

### 4. `sql/`

- **Amaç:** Veritabanı şeması ve sorguları.
- **`alarm_log_schema.sql`**: Alarm tablosu ve özet view'ları için SQL şeması.

### 5. `docs/`

- **Amaç:** Proje mimarisi ve metodolojisi gibi dokümantasyonlar.
- **`production_architecture.md`**: Production mimarisi açıklamaları (şablon).
- **`methodology.md`**: Kullanılan yöntemlerin açıklamaları (şablon).
- **`project_structure_explained.md`**: (Bu dosya) Proje yapısının ve bağlantıların açıklaması.

### 6. `tests/`

- **Amaç:** Test fonksiyonları (şu an sadece dummy testler var).

### 7. Diğer Dosyalar

- **`requirements.txt`**: Gerekli Python paketleri.
- **`.env.example`**: Veritabanı bağlantı bilgileri için örnek .env dosyası.
- **`.gitignore`**: Versiyon kontrolünde hariç tutulacak dosyalar.
- **`README.md` & `GUIDE_TR.md`**: Proje genel açıklaması ve Türkçe rehber.

## Modüller Arası Bağlantılar

- **`anomaly_detector.py`**: Tüm anomali fonksiyonlarını (z-score, iqr, rolling, isolation forest) tek dosyada toplar, böylece notebook veya production kodunda tek import ile erişim kolaylığı sağlar.
- **`db_connector.py`**: Production kodunda ve alarm kaydı gereken her yerde kullanılır. Diğer modüllerden bağımsızdır.
- **`prediction.py`**: Analiz sonrası, anomali sinyali ile arıza arasındaki süreyi (lead time) hesaplar. Genellikle notebooklarda veya rapor üretiminde kullanılır.
- **`data_loader.py` & `preprocessor.py`**: Notebooklarda ve production kodunda veri yükleme ve temizleme için kullanılır.
- **`visualizer.py`**: Notebooklarda ve rapor üretiminde grafik üretmek için kullanılır.

## Son Yapılanlar

- Eksik olan temel modül ve şablon dosyaları oluşturuldu.
- `anomaly_detector.py` içindeki import hatası düzeltildi.
- `prediction.py` dosyasına eksik olan `import pandas as pd` eklendi.
- .env örnek dosyası ve rapor şablonları eklendi.

## Çalışma Akışı

1. **Veri Yükleme:** `data_loader.py` ile veri alınır.
2. **Ön İşleme:** `preprocessor.py` ile eksik değerler doldurulur.
3. **Anomali Tespiti:** `anomaly_detector.py` üzerinden uygun fonksiyon çağrılır.
4. **Lead Time Analizi:** `prediction.py` ile arıza öncesi uyarı süresi hesaplanır.
5. **Görselleştirme:** `visualizer.py` ile grafikler üretilir.
6. **Production:** `production_monitor.py` ile gerçek zamanlı izleme ve alarm kaydı yapılır.

Her adımda ilgili modüller birbirine import ile bağlıdır ve GUIDE_TR.md'deki mimariye uygun şekilde çalışır.
