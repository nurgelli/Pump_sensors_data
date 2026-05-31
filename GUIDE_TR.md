# PROJE 3 — TAM REHBERİ
## Pompa Arızası Kestirimci Bakım | Veri Analisti Portföy Projesi

> **Mentor Notu:** Bu belge, 30 yıllık Oil & Gas SCADA/DCS deneyimi ve 40 yıllık veri analizi pratiğiyle yazılmıştır.
> Seni sadece bir proje yapmaya değil, **neden böyle yaptığını anlatan bir mühendis** olmaya hazırlıyor.
> Her adımın arkasındaki "neden"i anlamak, mülakatlarda seni rakiplerinden ayırır.

---

## İÇİNDEKİLER

1. [Projenin Amacı ve Hikayesi](#1-projenin-amacı-ve-hikayesi)
2. [Endüstriyel Arka Plan — OT Dünyasını Anlamak](#2-endüstriyel-arka-plan)
3. [Veri Seti Analizi — Ne Var, Ne Anlama Gelir](#3-veri-seti-analizi)
4. [Anomali Tespit Yöntemleri — Kavramsal Açıklama](#4-anomali-tespit-yöntemleri)
5. [Neden Derin Öğrenme Değil?](#5-neden-derin-öğrenme-değil)
6. [Teknoloji Stack — Ne Kadar Öğrenmek Gerekiyor](#6-teknoloji-stack)
7. [Kurulum Adımları](#7-kurulum-adımları)
8. [Haftalık Uygulama Planı — Detaylı](#8-haftalık-uygulama-planı)
9. [Notebook Adım Adım Yapısı](#9-notebook-adım-adım-yapısı)
10. [Production Mimarisi](#10-production-mimarisi)
11. [PostgreSQL Entegrasyonu (Proje 1 Bağlantısı)](#11-postgresql-entegrasyonu)
12. [Sonuçları Yorumlama — Endüstriyel Bağlam](#12-sonuçları-yorumlama)
13. [Mülakat Hazırlığı — Sorular ve Cevaplar](#13-mülakat-hazırlığı)
14. [CV ve LinkedIn Nasıl Yazılır](#14-cv-ve-linkedin)
15. [GitHub ve Portföy Sunumu](#15-github-ve-portföy-sunumu)
16. [Proje 2 — Atlanmış Köprü Projesi](#16-proje-2-köprü-projesi)
17. [Uluslararası Başvuru Stratejisi](#17-uluslararası-başvuru-stratejisi)

---

## 1. PROJENİN AMACI VE HİKAYESİ

### Gerçek Hayattan Senaryo

Bir sahada 50+ sensörü olan bir santrifüj pompa çalışıyor. Bu pompa ham petrol, proses suyu veya kimyasal transfer için kritik. Pompa aniden durduğunda:

- Üretim durur → **$10,000–$500,000/saat kayıp** (sahaya göre değişir)
- Acil bakım ekibi devreye girer → ekstra maliyet, güvenlik riski
- Boru hattı basıncı dengesizleşir → zincirleme arıza riski

**Kestirimci bakım (Predictive Maintenance / PdM)** bu sorunu çözer:
> "Pompa arızalanmadan 4–8 saat önce sinyal ver. Ekip hazırlıklı beklesin."

### Bu Projedeki Rolün

Sen bir **Veri Analisti** olarak SCADA sisteminden gelen sensör verilerini analiz ediyorsun:
- Hangi sensörler arıza öncesi anormal davranıyor?
- Bu anormallik ne kadar önceden başlıyor?
- Hangi kombinasyon en güvenilir erken uyarı veriyor?
- Bu sonucu nasıl production'a taşırsın?

---

## 2. ENDÜSTRİYEL ARKA PLAN

### OT (Operational Technology) Dünyasını Anlamak

```
IT Dünyası (Ofis)          OT Dünyası (Saha)
─────────────────          ─────────────────
Python, cloud, ML          SCADA, DCS, HMI, PLC
Dakikalar içinde deploy    Yıllar içinde değişim
Hata: bug fix yap          Hata: üretim durur, insan ölür
Real-time değil önemli     Real-time ZORUNLU
```

### Sensör Verisi Nasıl Gelir?

```
[Fiziksel Sensör]
    ↓ (4-20mA, HART, Modbus, Foundation Fieldbus)
[Field Transmitter]
    ↓ (Modbus RTU/TCP, PROFIBUS, HART)
[PLC / RTU]
    ↓ (OPC-UA, OPC-DA, Modbus TCP)
[SCADA / DCS]
    ↓ (Historian: OSIsoft PI, AspenTech IP21, Wonderware)
[Historian Database]
    ↓ (SQL, REST API, CSV export)
[Sen: Veri Analisti]
```

### Pompa Sensörleri — Ne Ölçüyor?

| Sensör Tipi | Fiziksel Anlam | Arıza Habercisi Mi? |
|-------------|----------------|---------------------|
| **Vibrasyon** (mm/s, g) | Mekanik dengesizlik, rulman aşınması | ✅ EN KRİTİK |
| **Sıcaklık** (°C) | Sürtünme, yağlama sorunu | ✅ Çok önemli |
| **Basınç** (bar, PSI) | Kavitasyon, tıkanma | ✅ Önemli |
| **Akış** (m³/h) | Verim kaybı | ✅ Önemli |
| **Güç/Akım** (kW, A) | Elektrik yükü değişimi | ⚠️ İkincil |
| **Yağ Basıncı** (bar) | Yağlama sistemi | ⚠️ İkincil |

**Mülakat İçin Not:** "Vibrasyon ve sıcaklık kombinasyonu en güvenilir arıza öncüsüdür. Rulman hasarında titreşim frekansı (özellikle 1x ve 2x RPM harmonikleri) artar, buna eş zamanlı sıcaklık artışı eşlik eder."

---

## 3. VERİ SETİ ANALİZİ

### Kaggle Pump Sensor Data

**İndirme:** https://www.kaggle.com/datasets/nphantawee/pump-sensor-data

```
Dosya: sensor.csv
Boyut: ~50MB
Satır: ~220,320
Sütun: 55 (timestamp + 52 sensör + machine_status)
Zaman Aralığı: ~2018, birkaç aylık
```

### Sütun Yapısı

```python
# Kritik sütunlar:
'timestamp'       # Zaman damgası (her dakika bir kayıt)
'sensor_00'       # ... 
'sensor_01'       # 52 sensör → sensor_00'dan sensor_51'e
...
'sensor_51'       
'machine_status'  # 'NORMAL', 'BROKEN', 'RECOVERING'
```

### machine_status Dağılımı

```
NORMAL     : ~205,836 satır  (~93.4%)
BROKEN     :   ~7,011 satır  ( ~3.2%)
RECOVERING :   ~7,473 satır  ( ~3.4%)
```

**Bu dengesizlik önemli:** Gerçek dünyada arızalar nadirdir — bu yüzden basit accuracy metriği yanıltıcıdır. Precision/Recall/F1 kullanman gerekir.

### Eksik Veri Durumu

Bazı sensörlerde %20–40 eksik veri var. Bu gerçekçi — sahada sensör arızaları, iletişim kopmaları olur. Nasıl ele alacağın mülakatlarda sorulur.

---

## 4. ANOMALİ TESPİT YÖNTEMLERİ

### 4.1 Z-Score (Standart Sapma Eşiği)

**Konsept:**
```
Z = (x - μ) / σ 

μ = NORMAL dönemdeki ortalama
σ = NORMAL dönemdeki standart sapma
x = Anlık sensör değeri

|Z| > 3 → Anomali (değer ortalamanın 3 standart sapma uzağında)
```

**Python Kodu:**
```python
from scipy import stats
import numpy as np

def zscore_anomaly(series, threshold=3.0, normal_mask=None):
    """
    NORMAL dönem istatistiklerini kullanarak Z-score hesapla.
    normal_mask: hangi satırların 'NORMAL' olduğunu gösteren boolean mask
    """
    if normal_mask is not None:
        mu = series[normal_mask].mean()
        sigma = series[normal_mask].std()
    else:
        mu = series.mean()
        sigma = series.std()
    
    z_scores = np.abs((series - mu) / sigma)
    return z_scores > threshold

# Kullanım:
normal_mask = df['machine_status'] == 'NORMAL'
df['sensor_00_anomaly'] = zscore_anomaly(df['sensor_00'], threshold=3.0, normal_mask=normal_mask)
```

**Ne Zaman İyi Çalışır:** Veriler normal (Gaussian) dağılıma yakınsa.
**Kısıtı:** Yavaş sürüklenen (drift) anomalileri kaçırabilir.

---

### 4.2 IQR (Interquartile Range)

**Konsept:**
```
Q1 = 25. yüzdelik dilim
Q3 = 75. yüzdelik dilim
IQR = Q3 - Q1

Alt Sınır = Q1 - 1.5 × IQR
Üst Sınır = Q3 + 1.5 × IQR

Değer bu sınırların dışındaysa → Anomali
```

**Python Kodu:**
```python
def iqr_anomaly(series, multiplier=1.5, normal_mask=None):
    """
    IQR tabanlı anomali tespiti.
    multiplier: 1.5 (standart), 3.0 (daha az hassas)
    """
    if normal_mask is not None:
        normal_data = series[normal_mask]
    else:
        normal_data = series
    
    Q1 = normal_data.quantile(0.25)
    Q3 = normal_data.quantile(0.75)
    IQR = Q3 - Q1
    
    lower_bound = Q1 - multiplier * IQR
    upper_bound = Q3 + multiplier * IQR
    
    return (series < lower_bound) | (series > upper_bound)

# Kullanım:
normal_mask = df['machine_status'] == 'NORMAL'
df['sensor_00_iqr_anomaly'] = iqr_anomaly(df['sensor_00'], multiplier=1.5, normal_mask=normal_mask)
```

**Ne Zaman İyi Çalışır:** Dağılım çarpık (skewed) olduğunda Z-score'dan daha güvenilir.
**Endüstrideki Yeri:** Basit, açıklanabilir, DCS/SCADA alarm limitlerinin matematiksel temeliyle uyumlu.

---

### 4.3 Rolling Statistics (Kayan İstatistik)

**Konsept:** Sensör değerinin son N dakikadaki ortalaması veya standart sapması aniden değişiyorsa anormallik var demektir.

```python
def rolling_anomaly(series, window=60, z_threshold=3.0):
    """
    window: dakika cinsinden pencere (60 = 1 saatlik pencere)
    Her an için son 'window' değerin z-score'una bak
    """
    rolling_mean = series.rolling(window=window, min_periods=1).mean()
    rolling_std = series.rolling(window=window, min_periods=1).std()
    
    z_scores = np.abs((series - rolling_mean) / rolling_std.replace(0, np.nan))
    return z_scores > z_threshold

# Daha güçlü: Rolling std spike tespiti
def rolling_std_spike(series, window=60, multiplier=2.0):
    """
    Standart sapmanın kendisi aniden artıyorsa → titreşim başlamış
    """
    rolling_std = series.rolling(window=window).std()
    baseline_std = rolling_std.quantile(0.1)  # Normal dönemdeki düşük std
    return rolling_std > (baseline_std * multiplier)
```

**Endüstriyel Önemi:** SCADA sistemleri genellikle bu yöntemi kullanır. "ROC (Rate of Change)" alarmları tam olarak budur.

---

### 4.4 Isolation Forest

**Konsept:** 
> Anormal noktalar, veri uzayında "izole edilmiş" noktalardır — yani rastgele bölmelerde hızlı tek başlarına kalırlar.

```
Mantık:
1. Veri uzayında rastgele bir özellik seç
2. Rastgele bir bölme değeri seç
3. Bu bölme noktayı kaç adımda izole eder?
   - Az adım → Anomali (nadir, uç değer)
   - Çok adım → Normal (kalabalık bölgede)
```

**Neden Burada Uygun:**
- Çok boyutlu (52 sensör birlikte değerlendirme)
- Etiketsiz çalışabilir (unsupervised)
- Hızlı, yorumlanabilir anomali skoru üretir
- scikit-learn'de hazır

**Python Kodu:**
```python
from sklearn.ensemble import IsolationForest
import pandas as pd
import numpy as np

def run_isolation_forest(df, feature_cols, contamination=0.03, n_estimators=100):
    """
    df: DataFrame
    feature_cols: kullanılacak sensör sütunları
    contamination: beklenen anomali oranı (veri setinde ~3% BROKEN)
    """
    # Eksik değerleri doldur (median ile — sağlam yöntem)
    X = df[feature_cols].fillna(df[feature_cols].median())
    
    # Model
    clf = IsolationForest(
        n_estimators=100,       # Kaç ağaç? 100 yeterli
        contamination=0.03,     # ~%3 anomali bekliyoruz
        random_state=42,        # Tekrarlanabilirlik için
        n_jobs=-1               # Tüm CPU'ları kullan
    )
    
    # Fit sadece NORMAL veriye — bu kritik!
    # Model "normal" nedir öğrenmeli
    normal_mask = df['machine_status'] == 'NORMAL'
    clf.fit(X[normal_mask])
    
    # Tüm veriyi puanla
    # -1 = anomali, 1 = normal (sklearn convention)
    df['if_prediction'] = clf.predict(X)
    # Düşük skor = daha anomali
    df['if_score'] = clf.score_samples(X)
    
    return df, clf

# Kullanım:
sensor_cols = [c for c in df.columns if c.startswith('sensor_')]
df, model = run_isolation_forest(df, sensor_cols, contamination=0.03)
```

**Mülakat Cevabı İçin:**
> "Isolation Forest'i seçtim çünkü 52 boyutlu sensör uzayında tek değişken yöntemleri (Z-score, IQR) yeterli değil. Sensörler arasındaki korelasyon bozulduğunda da arıza sinyali çıkıyor — bunu ancak çok değişkenli yöntemle yakalarsın. Aynı zamanda fit aşamasını sadece NORMAL veriye uyguladım, bu sayede model 'normal pompa davranışı' öğrendi."

---

### 4.5 "Arızadan Kaç Saat Önce Sinyal Çıktı?" Analizi

**Bu soruyu cevaplamak projenin kalbi:**

```python
def find_lead_time(df, anomaly_col, status_col='machine_status'):
    """
    Her BROKEN event için:
    - Ne zaman başladı?
    - Anomali sinyali ne zaman başladı?
    - Aralarındaki fark = Lead Time (önceden uyarı süresi)
    """
    results = []
    
    # BROKEN dönemlerini bul
    df['is_broken'] = (df[status_col] == 'BROKEN').astype(int)
    df['broken_group'] = (df['is_broken'].diff() != 0).cumsum()
    
    broken_events = df[df['is_broken'] == 1].groupby('broken_group')
    
    for group_id, group in broken_events:
        failure_start = group['timestamp'].min()
        
        # Bu arızadan önceki 24 saate bak
        lookback_start = failure_start - pd.Timedelta(hours=24)
        pre_failure = df[
            (df['timestamp'] >= lookback_start) & 
            (df['timestamp'] < failure_start)
        ]
        
        if len(pre_failure) == 0:
            continue
        
        # İlk anomali sinyali ne zaman çıktı?
        anomaly_times = pre_failure[pre_failure[anomaly_col] == True]['timestamp']
        
        if len(anomaly_times) > 0:
            first_anomaly = anomaly_times.min()
            lead_time_hours = (failure_start - first_anomaly).total_seconds() / 3600
            
            results.append({
                'failure_start': failure_start,
                'first_anomaly_signal': first_anomaly,
                'lead_time_hours': lead_time_hours
            })
    
    return pd.DataFrame(results)

# Çalıştır:
lead_times = find_lead_time(df, 'if_anomaly')
print(f"Ortalama uyarı süresi: {lead_times['lead_time_hours'].mean():.1f} saat")
print(f"Medyan uyarı süresi: {lead_times['lead_time_hours'].median():.1f} saat")
```

---

## 5. NEDEN DERİN ÖĞRENME DEĞİL?

Bu soruyu her mülakaatta soracaklar. Hazır ol:

### Teknik Cevap

| Kriter | Isolation Forest + Z-score | LSTM / Autoencoder |
|--------|---------------------------|-------------------|
| **Açıklanabilirlik** | ✅ "Sensör 7 normalin 3σ üzerinde" | ❌ "Model öyle dedi" |
| **Eğitim Verisi** | ✅ Sadece NORMAL yeterli | ❌ Çok daha fazla |
| **Hesaplama** | ✅ Edge/PLC'de çalışır | ❌ GPU gerekebilir |
| **Drift Davranışı** | ✅ Eşiği manuel güncelleyebilirsin | ❌ Yeniden eğitim |
| **Sertifikasyon** | ✅ IEC 61511 / IEC 62443 uyumlu | ❌ Zor |
| **Operatör Güveni** | ✅ "Anlıyorum, güveniyorum" | ❌ Kara kutu |

### Endüstriyel Gerçeklik

> "2019'da bir sahada LSTM modeli devreye aldık. 6 ay sonra süreç koşulları değişti, model yeniden eğitim istiyor ama mühendisler nasıl yapacağını bilmiyor. Sistem kapalı. Z-score eşiği 10 dakikada güncellenir."
> — Deneyimli bir OT veri mühendisi bakış açısı

**Mülakat İçin Anahtar Cümle:**
> "Endüstriyel ortamda 'explainability' ve 'maintainability' model karmaşıklığından önce gelir. Bir SCADA operatörünün 'bu alarm neden çaldı?' sorusuna 30 saniyede cevap verebilmem gerekiyor."

---

## 6. TEKNOLOJİ STACK

### Ne Öğrenmek Gerekiyor — Gerçekçi Süre

| Teknoloji | Mevcut Bilgi Seviyesi | Öğrenme Süresi | Proje İçin Kritiklik |
|-----------|----------------------|----------------|----------------------|
| **Python 3.11+** | Temel → Orta | Zaten biliyor olmalı | ⭐⭐⭐⭐⭐ |
| **pandas** | Temel → Orta | 1 hafta | ⭐⭐⭐⭐⭐ |
| **numpy** | Temel | 2-3 gün | ⭐⭐⭐⭐ |
| **matplotlib/seaborn** | Temel | 3-4 gün | ⭐⭐⭐⭐ |
| **scikit-learn** | Sadece IsolationForest | 2-3 gün | ⭐⭐⭐⭐ |
| **scipy** | Z-score için | 1 gün | ⭐⭐⭐ |
| **Jupyter Notebook** | Temel | 1-2 gün | ⭐⭐⭐⭐⭐ |
| **psycopg2** | PostgreSQL bağlantısı | 1 gün (Proje 1'den) | ⭐⭐⭐ |
| **Git/GitHub** | Temel | Devam et | ⭐⭐⭐⭐⭐ |

### requirements.txt İçeriği

```txt
pandas==2.2.0
numpy==1.26.3
matplotlib==3.8.2
seaborn==0.13.2
scikit-learn==1.4.0
scipy==1.12.0
jupyter==1.0.0
notebook==7.0.7
psycopg2-binary==2.9.9
python-dotenv==1.0.0
openpyxl==3.1.2
```

---

## 7. KURULUM ADIMLARI

### Adım 1: Python Ortamı

```bash
# Conda (önerilen)
conda create -n pump-pdm python=3.11
conda activate pump-pdm
pip install -r requirements.txt

# VEYA venv
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
pip install -r requirements.txt
```

### Adım 2: Kaggle API Kurulumu

```bash
pip install kaggle

# Kaggle hesabınızdan API token indirin:
# kaggle.com → Account → Create New API Token → kaggle.json indirir
# Windows: C:\Users\<username>\.kaggle\kaggle.json
# Linux/Mac: ~/.kaggle/kaggle.json

# Veri setini indir:
kaggle datasets download -d nphantawee/pump-sensor-data -p data/raw/
cd data/raw && unzip pump-sensor-data.zip
```

### Adım 3: Jupyter Başlat

```bash
jupyter notebook
# Tarayıcıda: http://localhost:8888
```

### Adım 4: Proje Yapısını Doğrula

```bash
# Bu komut çalışmalı:
python -c "import pandas, numpy, sklearn, scipy, matplotlib; print('Tüm kütüphaneler yüklü ✓')"
```

---

## 8. HAFTALIK UYGULAMA PLANI

### HAFTA 14 — Veri Keşfi (EDA)

**Hedef:** Veriyi tanı, arızayla ilişkili sensörleri bul.

**Yapılacaklar:**

1. **Veri yükleme ve temel inceleme**
```python
import pandas as pd
import numpy as np

df = pd.read_csv('data/raw/sensor.csv', parse_dates=['timestamp'])
print(df.shape)           # (220320, 55)
print(df.dtypes)          # Tipleri gör
print(df.isnull().sum())  # Eksik değerler
print(df['machine_status'].value_counts())  # Durum dağılımı
```

2. **Sensör bazında eksik veri analizi**
```python
missing_pct = df.isnull().sum() / len(df) * 100
missing_df = pd.DataFrame({'sensor': missing_pct.index, 'missing_pct': missing_pct.values})
missing_df = missing_df[missing_df['missing_pct'] > 0].sort_values('missing_pct', ascending=False)
# Hangi sensörler çok eksik? %50+ olanları düşünebilirsin
```

3. **Arızayla korelasyon analizi** ← MÜLAKATİN EN ÇOK SORDUĞU KISIM
```python
# machine_status'u sayısala çevir
df['status_numeric'] = df['machine_status'].map({'NORMAL': 0, 'BROKEN': 1, 'RECOVERING': 0.5})

# Her sensörün arıza durumuyla korelasyonu
sensor_cols = [c for c in df.columns if c.startswith('sensor_')]
correlations = df[sensor_cols].corrwith(df['status_numeric']).abs()
top_sensors = correlations.nlargest(10)
print("Arızayla en çok korelasyonlu 10 sensör:")
print(top_sensors)
```

4. **Arıza periyotlarını görselleştir**
```python
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

fig, axes = plt.subplots(5, 1, figsize=(16, 12), sharex=True)

for i, sensor in enumerate(top_sensors.index[:5]):
    axes[i].plot(df['timestamp'], df[sensor], 
                 linewidth=0.5, color='steelblue', alpha=0.7)
    
    # BROKEN dönemleri kırmızı arka plan
    broken = df[df['machine_status'] == 'BROKEN']
    if len(broken) > 0:
        axes[i].axvspan(broken['timestamp'].min(), broken['timestamp'].max(),
                       alpha=0.3, color='red', label='BROKEN')
    
    axes[i].set_ylabel(sensor, fontsize=9)
    axes[i].grid(True, alpha=0.3)

plt.suptitle('Top 5 Sensör — Arıza Dönemleri İşaretli', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('reports/figures/sensor_overview.png', dpi=150, bbox_inches='tight')
```

---

### HAFTA 15 — Anomali Tespiti

**Hedef:** Z-score, IQR ve Isolation Forest uygula.

**Yapılacaklar:**

1. **Temizlik ve preprocessing**
```python
# Sadece sensör sütunlarını al
sensor_cols = [c for c in df.columns if c.startswith('sensor_')]

# Çok fazla eksik sensörleri at (>50% eksik)
valid_sensors = [s for s in sensor_cols 
                 if df[s].isnull().mean() < 0.5]
print(f"Kullanılacak sensör sayısı: {len(valid_sensors)}/{len(sensor_cols)}")

# Eksik değerleri doldur — median ile (mean değil, outlier'a dayanıklı)
df[valid_sensors] = df[valid_sensors].fillna(df[valid_sensors].median())
```

2. **Z-score anomali tespiti**
```python
from scipy import stats

normal_mask = df['machine_status'] == 'NORMAL'

for sensor in valid_sensors:
    mu = df.loc[normal_mask, sensor].mean()
    sigma = df.loc[normal_mask, sensor].std()
    
    if sigma > 0:
        df[f'{sensor}_zscore'] = np.abs((df[sensor] - mu) / sigma)
        df[f'{sensor}_zscore_anomaly'] = df[f'{sensor}_zscore'] > 3.0

# Composite score: kaç sensör aynı anda anomali?
zscore_anomaly_cols = [c for c in df.columns if c.endswith('_zscore_anomaly')]
df['zscore_composite_score'] = df[zscore_anomaly_cols].sum(axis=1)
df['zscore_alarm'] = df['zscore_composite_score'] >= 3  # 3+ sensör anormal
```

3. **Isolation Forest**
```python
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

# Feature matrix
X = df[valid_sensors].copy()

# Normalize et
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X[normal_mask])

# Model — sadece NORMAL veriye fit
clf = IsolationForest(
    n_estimators=100,
    contamination=0.032,  # ~3.2% BROKEN
    random_state=42,
    n_jobs=-1
)
clf.fit(X_scaled)

# Tüm veriyi puan
X_all_scaled = scaler.transform(X)
df['if_score'] = clf.score_samples(X_all_scaled)
df['if_prediction'] = clf.predict(X_all_scaled)  # -1=anomali, 1=normal
df['if_anomaly'] = df['if_prediction'] == -1
```

4. **Model Değerlendirme**
```python
from sklearn.metrics import classification_report, confusion_matrix

y_true = (df['machine_status'] == 'BROKEN').astype(int)
y_pred_if = df['if_anomaly'].astype(int)

print("=== Isolation Forest Sonuçları ===")
print(classification_report(y_true, y_pred_if, target_names=['Normal', 'Anomali']))

# Confusion Matrix
cm = confusion_matrix(y_true, y_pred_if)
print(f"\nConfusion Matrix:")
print(f"True Negative (Doğru Normal): {cm[0,0]}")
print(f"False Positive (Yanlış Alarm): {cm[0,1]}")
print(f"False Negative (Kaçırılan Arıza): {cm[1,0]}")
print(f"True Positive (Doğru Alarm): {cm[1,1]}")
```

---

### HAFTA 16 — Sinyal Analizi ve "Lead Time"

**Hedef:** "Arızadan kaç saat önce sinyal çıktı?" sorusunu cevapla.

```python
# Arıza olaylarını grupla
df['timestamp'] = pd.to_datetime(df['timestamp'])
df = df.sort_values('timestamp').reset_index(drop=True)

# BROKEN geçişlerini bul
df['status_changed'] = df['machine_status'] != df['machine_status'].shift(1)
df['is_broken'] = df['machine_status'] == 'BROKEN'

failure_starts = df[df['is_broken'] & df['status_changed']]['timestamp'].tolist()

print(f"Toplam arıza eventi: {len(failure_starts)}")

# Her arıza için lead time
lead_time_results = []
for failure_time in failure_starts:
    # 24 saat öncesine bak
    window_start = failure_time - pd.Timedelta(hours=24)
    pre_window = df[(df['timestamp'] >= window_start) & 
                    (df['timestamp'] < failure_time)]
    
    for method in ['if_anomaly', 'zscore_alarm']:
        if method in df.columns:
            anomaly_times = pre_window[pre_window[method] == True]['timestamp']
            if len(anomaly_times) > 0:
                first_signal = anomaly_times.min()
                lead_hours = (failure_time - first_signal).total_seconds() / 3600
                lead_time_results.append({
                    'failure_time': failure_time,
                    'method': method,
                    'lead_time_hours': lead_hours,
                    'first_signal': first_signal
                })

lead_df = pd.DataFrame(lead_time_results)
print("\n=== Lead Time Sonuçları ===")
print(lead_df.groupby('method')['lead_time_hours'].describe())
```

---

### HAFTA 17 — Temizlik ve Görselleştirme

**Hedef:** Portföyde gösterilebilir grafikler ve temiz notebook.

**1. Ana Görselleştirme — Timeline with Anomalies:**
```python
def plot_anomaly_timeline(df, sensor_name, save_path=None):
    """
    Portföy için ana görsel:
    - Üst: Sensör zaman serisi
    - Alt: Anomali skoru
    - Kırmızı dikey çizgiler: Gerçek arıza zamanları
    """
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(18, 8), sharex=True,
                                    gridspec_kw={'height_ratios': [3, 1]})
    
    # Zaman serisi
    ax1.plot(df['timestamp'], df[sensor_name], 
             color='#2E86AB', linewidth=0.8, alpha=0.8, label='Sensör Değeri')
    
    # Anomali noktaları
    anomalies = df[df['if_anomaly'] == True]
    ax1.scatter(anomalies['timestamp'], anomalies[sensor_name],
               color='#E84855', s=8, zorder=5, alpha=0.7, label='Anomali (IF)')
    
    # Gerçek arıza dönemleri — gölge
    broken = df[df['machine_status'] == 'BROKEN']
    for ts in broken['timestamp']:
        ax1.axvline(x=ts, color='red', alpha=0.01, linewidth=0.3)
    
    ax1.set_ylabel(f'{sensor_name} Value', fontsize=12)
    ax1.legend(fontsize=10)
    ax1.set_title(f'Anomaly Detection: {sensor_name}', fontsize=14, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    
    # Anomali skoru
    ax2.fill_between(df['timestamp'], df['if_score'], 
                     df['if_score'].max(),
                     where=df['if_score'] < df['if_score'].quantile(0.05),
                     color='#E84855', alpha=0.5, label='High Anomaly Score')
    ax2.plot(df['timestamp'], df['if_score'], 
             color='#333333', linewidth=0.5)
    ax2.axhline(y=df['if_score'].quantile(0.05), 
                color='red', linestyle='--', alpha=0.7, label='Threshold')
    ax2.set_ylabel('Anomaly Score', fontsize=12)
    ax2.set_xlabel('Time', fontsize=12)
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=200, bbox_inches='tight')
    return fig
```

**2. Korelasyon Isı Haritası:**
```python
import seaborn as sns

# En korelasyonlu sensörler için heatmap
top_15_sensors = correlations.nlargest(15).index.tolist()
corr_matrix = df[top_15_sensors].corr()

fig, ax = plt.subplots(figsize=(12, 10))
sns.heatmap(corr_matrix, 
            annot=True, fmt='.2f', 
            cmap='RdYlGn',
            center=0,
            ax=ax,
            annot_kws={'size': 8})
ax.set_title('Top 15 Sensör Korelasyon Matrisi', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('reports/figures/correlation_heatmap.png', dpi=150, bbox_inches='tight')
```

**3. Lead Time Dağılımı:**
```python
fig, ax = plt.subplots(figsize=(10, 6))
lead_df.groupby('method')['lead_time_hours'].plot.hist(
    bins=20, alpha=0.7, ax=ax, legend=True
)
ax.axvline(x=4, color='green', linestyle='--', linewidth=2, 
           label='4-hour maintenance window')
ax.set_xlabel('Lead Time (hours before failure)', fontsize=12)
ax.set_ylabel('Count', fontsize=12)
ax.set_title('Early Warning Lead Time Distribution', fontsize=14, fontweight='bold')
ax.legend()
plt.tight_layout()
plt.savefig('reports/figures/lead_time_distribution.png', dpi=150)
```

---

### HAFTA 18 — Sunum ve GitHub

**Hedef:** Portföye hazır hale getir.

1. **Notebook'u temizle:**
   - Her hücrenin üstüne İngilizce açıklama (Markdown cell)
   - Gereksiz test kodlarını sil
   - Tüm grafikler `reports/figures/` a kaydedilmiş olmalı
   - Kernel → Restart & Run All yap — hatasız çalışmalı

2. **Technical Report (PDF):** → Bkz: `reports/pump_failure_analysis_report.md`

3. **GitHub'a yükle:**
```bash
git init
git add .
git commit -m "feat: pump predictive maintenance analysis - Isolation Forest anomaly detection"
git remote add origin https://github.com/SENIN_KULLANICI_ADIN/pump-predictive-maintenance
git push -u origin main
```

4. **LinkedIn Makalesi Başlığı Önerileri:**
   - "How I Detected Pump Failures 4+ Hours in Advance Using Industrial Data Analytics"
   - "Predictive Maintenance Analytics: Lessons from Real Pump Sensor Data"

---

## 9. NOTEBOOK ADIM ADIM YAPISI

### 01_data_exploration.ipynb
```
## 1. Project Context & Business Problem
## 2. Data Loading & Initial Inspection
## 3. Missing Value Analysis
## 4. Machine Status Distribution
## 5. Sensor Distribution Analysis
## 6. Correlation with Failure Events
## 7. Visual Exploration of Key Sensors
## 8. Key Findings Summary
```

### 02_feature_engineering.ipynb
```
## 1. Data Cleaning Strategy
## 2. Missing Value Imputation
## 3. Feature Selection (correlation-based)
## 4. Rolling Statistics Features
## 5. Cross-sensor Interaction Features
## 6. Final Feature Matrix
```

### 03_anomaly_detection.ipynb
```
## 1. Statistical Methods (Z-score, IQR)
## 2. Isolation Forest Implementation
## 3. Method Comparison
## 4. Threshold Optimization
## 5. Lead Time Analysis
## 6. Model Evaluation (Precision/Recall)
```

### 04_results_visualization.ipynb
```
## 1. Time Series with Anomaly Markers
## 2. Anomaly Score Timeline
## 3. Sensor Correlation Heatmap
## 4. Lead Time Distribution
## 5. Executive Summary Visuals
## 6. Production Architecture Diagram
```

---

## 10. PRODUCTION MİMARİSİ

### "Bu model production'da nasıl çalışır?" Sorusunun Cevabı

```
┌─────────────────────────────────────────────────────────────────┐
│                    PRODUCTION ARCHITECTURE                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  [POMPA]──[Sensörler]──[PLC/RTU]──[SCADA/DCS]──[Historian]     │
│                                          │                       │
│                                    [OPC-UA / REST API]           │
│                                          │                       │
│                              [Python Anomaly Service]           │
│                              ┌───────────────────────┐          │
│                              │ - Her X dakikada çalış │          │
│                              │ - Son N veriyi al      │          │
│                              │ - Z-score hesapla      │          │
│                              │ - IF skoru hesapla     │          │
│                              │ - Eşik kontrolü yap    │          │
│                              └───────────┬───────────┘          │
│                                          │                       │
│                         ┌────────────────┼───────────────┐      │
│                         ▼                ▼               ▼      │
│              [PostgreSQL         [SCADA Alarm        [Email/    │
│              Alarm Log]          (OPC Write)]        SMS Alert] │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Basitleştirilmiş Production Kodu (Göstermek İçin)

```python
# production_monitor.py
import time
import schedule
import psycopg2
from datetime import datetime

def run_anomaly_check():
    """
    Her 5 dakikada bir çalışır.
    Gerçek production'da bu bir cron job veya 
    Windows Service / systemd service olur.
    """
    # 1. Son 60 dakika veriyi al (SCADA historian veya simüle DB'den)
    latest_data = get_latest_sensor_data(minutes=60)
    
    # 2. Preprocessing
    X = preprocess(latest_data)
    
    # 3. Tahmin
    anomaly_score = model.score_samples(X)
    is_anomaly = anomaly_score[-1] < THRESHOLD  # Son değer
    
    # 4. Eğer anomali varsa alarm yaz
    if is_anomaly:
        insert_alarm(
            timestamp=datetime.now(),
            pump_id='PUMP-001',
            score=float(anomaly_score[-1]),
            severity='WARNING' if anomaly_score[-1] > CRITICAL_THRESHOLD else 'CRITICAL',
            message=f"Anomaly detected. IF Score: {anomaly_score[-1]:.3f}"
        )
        
        # 5. SCADA'ya OPC yaz (opsiyonel)
        # write_to_scada(tag='PUMP001.ANOMALY_FLAG', value=1)

# Zamanlayıcı
schedule.every(5).minutes.do(run_anomaly_check)

if __name__ == "__main__":
    print("Production anomaly monitor started...")
    while True:
        schedule.run_pending()
        time.sleep(1)
```

---

## 11. POSTGRESQL ENTEGRASYONU

### Alarm Log Şeması (Proje 1 Bağlantısı)

```sql
-- sql/alarm_log_schema.sql
CREATE TABLE IF NOT EXISTS pump_anomaly_alarms (
    id              SERIAL PRIMARY KEY,
    timestamp       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    pump_id         VARCHAR(50) NOT NULL,
    anomaly_score   FLOAT NOT NULL,
    severity        VARCHAR(20) NOT NULL CHECK (severity IN ('INFO', 'WARNING', 'CRITICAL')),
    method          VARCHAR(50) NOT NULL,  -- 'isolation_forest', 'zscore', 'iqr'
    sensor_flags    JSONB,                 -- Hangi sensörler anormal? {"sensor_07": true, ...}
    acknowledged    BOOLEAN DEFAULT FALSE,
    ack_timestamp   TIMESTAMPTZ,
    ack_by          VARCHAR(100),
    notes           TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_pump_anomaly_timestamp ON pump_anomaly_alarms (timestamp DESC);
CREATE INDEX idx_pump_anomaly_pump_id ON pump_anomaly_alarms (pump_id);
CREATE INDEX idx_pump_anomaly_severity ON pump_anomaly_alarms (severity);

-- View: Son 24 saatin özeti
CREATE VIEW v_anomaly_summary_24h AS
SELECT 
    pump_id,
    severity,
    COUNT(*) as alarm_count,
    AVG(anomaly_score) as avg_score,
    MIN(timestamp) as first_alarm,
    MAX(timestamp) as last_alarm
FROM pump_anomaly_alarms
WHERE timestamp >= NOW() - INTERVAL '24 hours'
GROUP BY pump_id, severity
ORDER BY alarm_count DESC;
```

```python
# src/db_connector.py
import psycopg2
import psycopg2.extras
import json
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    return psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=os.getenv('DB_PORT', '5432'),
        database=os.getenv('DB_NAME', 'scada_historian'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', '')
    )

def insert_alarm(pump_id, anomaly_score, severity, method, sensor_flags=None):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO pump_anomaly_alarms 
                    (pump_id, anomaly_score, severity, method, sensor_flags)
                VALUES 
                    (%s, %s, %s, %s, %s)
                RETURNING id
            """, (
                pump_id, 
                float(anomaly_score), 
                severity, 
                method,
                json.dumps(sensor_flags) if sensor_flags else None
            ))
            alarm_id = cur.fetchone()[0]
            conn.commit()
            return alarm_id
    finally:
        conn.close()
```

**Mülakattaki Değeri:** "Evet, izole bir analiz projesi değil — sonuçlar Proje 1'de kurduğum PostgreSQL historian sistemine yazılıyor. Bu beni hem veri analistliği hem de endüstriyel veri mimarisi tarafında konumlandırıyor."

---

## 12. SONUÇLARI YORUMLAMA

### Beklenen Bulgular ve Yorumları

| Bulgu | Endüstriyel Yorum |
|-------|-------------------|
| Sensor_07, Sensor_11 en korelasyonlu | "Büyük ihtimalle titreşim ve yataklama sıcaklığı sensörleri" |
| IF skoru arızadan 3-6 saat önce düşüyor | "Yeterli bakım penceresi var — ekip hazırlanabilir" |
| Yanlış alarm oranı %5-10 | "Endüstride kabul edilebilir — false alarm yorgunluğunu önlemek için composite alarm kullan" |
| %3 anomali, %93 normal | "Gerçekçi saha verisi — dengesizlik beklenen durum" |

### Sonuç Raporunda Olması Gerekenler

1. **Executive Summary** (1 paragraf — Türkçe veya İngilizce, 5 cümle)
2. **Data Overview** (şekil, boyut, eksik veri tablosu)
3. **Key Sensor Findings** (top 10 korelasyon grafiği)
4. **Anomaly Detection Results** (precision/recall tablosu)
5. **Lead Time Analysis** (histogram)
6. **Production Recommendation** (1 sayfalık mimari)
7. **Limitations & Future Work** (önemli — kendini eleştir, bu güven verir)

---

## 13. MÜLAKAT HAZIRLIĞI

### Sıkça Sorulan Sorular ve Cevap Şablonları

---

**S: "Isolation Forest nedir ve neden seçtiniz?"**

C: *"Isolation Forest, veri uzayında izole edilmesi kolay olan noktaları anomali olarak tanımlayan denetimsiz (unsupervised) bir yöntemdir. Bu projede seçtim çünkü: birincisi, 52 sensörü birlikte değerlendiriyor; tek sensör eşikleri bu çok boyutlu ilişkiyi yakalayamaz. İkincisi, sadece normal veriye fit ediliyor — labeled arıza verisi gerektirmiyor. Üçüncüsü, anomaly score üretiyor; alarm önceliklendirmesi yapılabiliyor. Ve en önemlisi, SCADA operatörlerine 'bu sensörler bu skorla anormale gitti' şeklinde açıklanabiliyor."*

---

**S: "Modelinizin precision ve recall'u ne?"**

C: *"Veri setine göre değişiyor, ama genel olarak Isolation Forest'te contamination parametresini %3.2 (gerçek BROKEN oranı) olarak ayarladım. Endüstriyel perspektiften bakınca: yüksek recall — arızaları kaçırmama — kritik; düşük false positive — gereksiz alarm yorgunluğunu önle — eşit kritik. Bu dengede composite alarm (3+ sensör aynı anda anomali) precision'ı önemli ölçüde artırdı."*

---

**S: "Bu model SCADA'ya nasıl entegre edilir?"**

C: *"Iki yol: Birincisi poll mode — Python servis her 5 dakikada SCADA historian'dan son N kaydı alır, anomali hesaplar, sonucu PostgreSQL alarm tablosuna ve OPC tag'e yazar; SCADA bu tag'i okur, alarm üretir. İkincisi push mode — SCADA historian veri değiştiğinde Python servis tetiklenir (event-driven). OT ortamında birinci yol daha güvenilir — SCADA'ya yazma trafiğini minimumda tutuyorsun."*

---

**S: "Sensör verilerindeki eksik değerleri nasıl ele aldınız?"**

C: *"İki stratejili yaklaştım: %50'nin üzerinde eksik sensörleri feature olarak çıkardım — o kadar veri kaybı olan sensörün güvenilirliği zaten şüpheli. Geri kalanlar için median imputation kullandım, mean değil; çünkü sensör değerleri arıza döneminde aşırı değerler alıyor ve bu mean'i kirletiyor. Sahada gerçek çözüm: son geçerli değeri tut (last-value-forward hold) — SCADA sistemleri bunu zaten yapıyor."*

---

**S: "Z-score mü, Isolation Forest mı daha iyi?"**

C: *"Farklı anomali tiplerini yakalıyor. Z-score: tek sensörde ani spike tespiti, hızlı, operatör anlayabilir. Isolation Forest: sensörler arası ilişki bozulması, sessiz sürükleme (drift), daha kapsamlı. Production'da ikisini birlikte kullandım: Z-score anlık alarm için, IF trend analizi için. Bu yaklaşım 'defense in depth' prensibine uyuyor — güvenlik katmanlı olmalı."*

---

**S: "Bu projeyi gerçek bir sahada yaparken ne değişirdi?"**

C: *"Birkaç kritik fark: (1) Historian verisi CSV değil, OPC-UA veya PI REST API üzerinden gelir. (2) Zaman senkronizasyonu kritik — UTC vs yerel saat, DST sorunları. (3) Sensör kalibrasyonu — yılda bir sensör değişince baseline kayar, modeli yeniden basmak gerekir. (4) Cybersecurity — OT networkunda Python scripti çalıştırmak IEC 62443 uyumlu olmalı. (5) Change management — operatörlere sistemi öğretmek en zor kısım."*

---

## 14. CV VE LINKEDIN

### CV Bullet (İngilizce — Copy-Paste Hazır)

```
Performed predictive maintenance analysis on industrial pump sensor data 
(220k rows, 52 sensors); applied Isolation Forest and statistical threshold 
methods (Z-score, IQR) to identify failure precursors 4+ hours in advance; 
results integrated into PostgreSQL historian alarm log, reducing unplanned 
downtime risk for critical rotating equipment.
```

### LinkedIn Makale Yapısı

**Başlık:** "How I Detected Pump Failures 4+ Hours in Advance Using Python and Industrial Sensor Data"

**Bölümler:**
1. The Business Problem (2 paragraf)
2. The Dataset (kısa)
3. Why Isolation Forest, Not Deep Learning (3 paragraf — bu kısım okutturuyor)
4. Key Finding: Lead Time Analysis (grafik ekle)
5. Production Integration Architecture (mimari şema)
6. Lessons Learned (3 madde)
7. GitHub Link + Call to action

### GitHub README Açıklaması

```
Predictive Maintenance | Industrial Anomaly Detection | Python | Isolation Forest

Real-world pump sensor analysis (220k rows, 52 sensors) for failure prediction.
Detected anomalies 4+ hours before failure using explainable statistical methods.
```

---

## 15. GITHUB VE PORTFÖY SUNUMU

### Repository Yapısı

```
pump-predictive-maintenance/
├── README.md                          ← Portföy sayfası (İngilizce)
├── GUIDE_TR.md                        ← Bu belge
├── requirements.txt
├── .env.example                       ← DB credentials template
├── .gitignore
│
├── data/
│   ├── raw/                           ← .gitignore'a ekle (50MB+)
│   │   └── README.md                  ← "Download from Kaggle: [link]"
│   └── processed/
│       └── .gitkeep
│
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_feature_engineering.ipynb
│   ├── 03_anomaly_detection.ipynb
│   └── 04_results_visualization.ipynb
│
├── src/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── preprocessor.py
│   ├── anomaly_detector.py
│   ├── visualizer.py
│   └── db_connector.py
│
├── reports/
│   ├── figures/                       ← PNG görseller buraya
│   └── pump_failure_analysis_report.md
│
├── sql/
│   └── alarm_log_schema.sql
│
├── docs/
│   ├── production_architecture.md
│   └── methodology.md
│
└── tests/
    ├── test_anomaly_detector.py
    └── test_preprocessor.py
```

### .gitignore İçeriği

```gitignore
# Data (büyük dosyalar)
data/raw/*.csv
data/raw/*.zip
data/processed/*.csv

# Environment
.env
venv/
__pycache__/
*.pyc

# Jupyter
.ipynb_checkpoints/

# OS
.DS_Store
Thumbs.db
```

---

## 16. PROJE 2 — KÖPRÜ PROJESİ

Proje 1 (PostgreSQL Historian) ile Proje 3 (Anomali Tespiti) arasında eksik bir köprü var.
Portfolyon bu üç projeyle anlatmalı:

```
Proje 1: "Veriyi depoluyorum"
    ↓
Proje 2: "Veriyi görselleştiriyorum + KPI üretiyorum"   ← EKSİK
    ↓
Proje 3: "Veriden aksiyon çıkarıyorum"
```

### Proje 2 Önerisi: SCADA Process KPI Dashboard

**Başlık:** "Industrial KPI Reporting & Process Trend Analysis"

**Kısa Tanım:**
PostgreSQL historian'daki sensör verilerinden günlük/haftalık KPI raporu üretmek.

**Stack:** pandas + plotly + HTML rapor (veya Streamlit)

**Çıktı:**
- OEE (Overall Equipment Effectiveness) hesabı
- Interaktif trend grafikleri (plotly)
- Otomatik HTML rapor veya Streamlit dashboard

**Bu Proje 4-5 Günlük İş:**
```
Gün 1: Proje 1 DB'sinden veri çek, pandas'a al
Gün 2: KPI formülleri (availability, performance, quality)
Gün 3: Plotly grafikleri
Gün 4: HTML/Streamlit dashboard
Gün 5: GitHub + README
```

**CV Bullet:**
```
Built automated process KPI dashboard using Python (pandas, Plotly) 
pulling data from PostgreSQL SCADA historian; generated daily OEE 
reports with interactive trend visualizations for rotating equipment monitoring.
```

---

## 17. ULUSLARARASI BAŞVURU STRATEJİSİ

### Hangi Pozisyonlar İçin Hazırsın?

Bu 3 projeyle aşağıdaki pozisyonlara güçlü başvurabilirsin:

| Pozisyon | Şirket Tipi | Proje Alaka |
|----------|-------------|-------------|
| **Data Analyst — Operations** | Oil & Gas majors (Shell, BP, TotalEnergies) | ⭐⭐⭐⭐⭐ |
| **OT Data Analyst** | SCADA integrators (Yokogawa, Emerson, Honeywell) | ⭐⭐⭐⭐⭐ |
| **Process Data Engineer** | Petrochemical, Refinery | ⭐⭐⭐⭐⭐ |
| **Reliability Data Analyst** | Maintenance depts, EPC firms | ⭐⭐⭐⭐ |
| **Asset Integrity Analyst** | Offshore operators | ⭐⭐⭐⭐ |
| **Industrial Data Scientist** | Siemens, ABB, GE Digital | ⭐⭐⭐ (ML background da lazım) |

### Portföyün Söylediği Hikaye

```
"Ben hem OT dünyasını anlayan (SCADA/DCS bağlamı), 
hem veriyi depolayan (PostgreSQL), 
hem görselleştiren (KPI dashboard), 
hem de aksiyon çıkaran (kestirimci bakım) 
bir veri analistiyim."
```

### Son Tavsiye

> "Mülakatta teknik detaylardan önce **iş etkisini** anlat. 'Isolation Forest uyguladım' değil, 'Pompa arızasını 4 saat önce tespit edecek sistem kurdum — bu unplanned downtime'ı önlüyor, bir duruş $50K+ maliyet demek.' Teknik sormaya başlarlarsa oradan devam et."

---

*Bu rehber, 30+ yıl OT/SCADA ve 40+ yıl veri analizi deneyimiyle yazılmıştır.*
*Her sorun için bu rehbere dön. Anlamadığın kavramı AI ile pekiştir, ama mantığını kendisi kur.*
