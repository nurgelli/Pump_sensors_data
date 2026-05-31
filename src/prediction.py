import pandas as pd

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