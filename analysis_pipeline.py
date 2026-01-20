import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import os

# Create plots directory
if not os.path.exists("plots"):
    os.makedirs("plots")

# Set Visual Style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("deep")

def load_merged_data():
    print("Loading and Merging Data from All 3 Sources...")
    
    # 1. Enrolment Data
    f_enrol = "d:/UIDAI HACATHON/api_data_aadhar_enrolment/api_data_aadhar_enrolment/api_data_aadhar_enrolment_0_500000.csv"
    df_e = pd.read_csv(f_enrol)
    df_e.columns = df_e.columns.str.strip()
    df_e['date'] = pd.to_datetime(df_e['date'], format='%d-%m-%Y', errors='coerce')
    df_e['Enrolment_Count'] = df_e['age_0_5'] + df_e['age_5_17'] + df_e['age_18_greater']
    print(f"Loaded Enrolment Data: {len(df_e)} rows")

    # 2. Biometric Data
    f_bio = "d:/UIDAI HACATHON/api_data_aadhar_biometric/api_data_aadhar_biometric/api_data_aadhar_biometric_0_500000.csv"
    df_b = pd.read_csv(f_bio)
    df_b.columns = df_b.columns.str.strip()
    df_b['date'] = pd.to_datetime(df_b['date'], format='%d-%m-%Y', errors='coerce')
    # Assuming 'bio_age_...' columns sum up to Total Biometrics
    bio_cols = [c for c in df_b.columns if 'bio' in c]
    df_b['Biometric_Count'] = df_b[bio_cols].sum(axis=1)
    print(f"Loaded Biometric Data: {len(df_b)} rows")

    # 3. Demographic Data
    f_demo = "d:/UIDAI HACATHON/api_data_aadhar_demographic/api_data_aadhar_demographic/api_data_aadhar_demographic_0_500000.csv"
    df_d = pd.read_csv(f_demo)
    df_d.columns = df_d.columns.str.strip()
    df_d['date'] = pd.to_datetime(df_d['date'], format='%d-%m-%Y', errors='coerce')
    # Assuming standard headers, sum numeric cols for Validation
    demo_cols = [c for c in df_d.columns if c not in ['date','state','district','pincode']]
    df_d['Demographic_Count'] = df_d[demo_cols].sum(axis=1)
    print(f"Loaded Demographic Data: {len(df_d)} rows")

    # MERGE (Inner Join to find intersecting risk)
    keys = ['date', 'state', 'district', 'pincode']
    df_merged = pd.merge(df_e, df_b, on=keys, how='inner', suffixes=('_enrol', '_bio'))
    df_merged = pd.merge(df_merged, df_d, on=keys, how='inner')
    
    print(f"Merged Data: {len(df_merged)} rows (Intersection of 3 sources)")
    return df_merged

def analyze_and_save(df):
    print("Training Multi-Source Anomaly Detection Model...")
    
    # Feature Engineering
    df['Total_Enrolments'] = df['Enrolment_Count']
    df['Adult_Ratio'] = df['age_18_greater'] / df['Total_Enrolments'].replace(0, 1)
    
    # CROSS-SOURCE RISK: Biometric Bypass Ratio
    # If Enrolments >> Biometrics, it suggests manual bypass (Photo instead of Iris/Finger)
    df['Bio_Bypass_Ratio'] = (df['Enrolment_Count'] - df['Biometric_Count']) / df['Enrolment_Count'].replace(0, 1)
    
    features = ['Total_Enrolments', 'Adult_Ratio', 'Bio_Bypass_Ratio']
    X = df[features].fillna(0)
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    model = IsolationForest(contamination=0.01, random_state=42)
    df['Anomaly_Score'] = model.fit_predict(X_scaled)
    df['Anomaly'] = df['Anomaly_Score'].apply(lambda x: 'Anomaly' if x == -1 else 'Normal')
    
    anomalies = df[df['Anomaly'] == 'Anomaly']
    print(f"Detected {len(anomalies)} anomalies using CROSS-VERIFICATION.")
    
    # Visualization: Biometric Bypass
    plt.figure(figsize=(12, 8))
    sns.scatterplot(x='Enrolment_Count', y='Biometric_Count', hue='Anomaly', data=df, palette={'Normal': 'blue', 'Anomaly': 'red'})
    plt.plot([0, 1000], [0, 1000], 'k--', label="Perfect Match Line")
    plt.title('Integrity Check: Enrolment vs Biometric Capture')
    plt.xlabel('Enrolment Logs')
    plt.ylabel('Biometric Scans (Finger/Iris)')
    plt.legend()
    plt.savefig('plots/05_bio_integrity_check.png')
    plt.close()

    # Save to CSV for Dashboard
    # Ensure columns exist
    cols_to_save = ['date', 'state', 'district', 'pincode', 'Total_Enrolments', 'Adult_Ratio', 'Bio_Bypass_Ratio']
    anomalies[cols_to_save].head(200).to_csv("d:/UIDAI HACATHON/identified_anomalies.csv", index=False)
    print("Saved Cross-Verified Anomalies to identified_anomalies.csv")

if __name__ == "__main__":
    try:
        df = load_merged_data()
        analyze_and_save(df)
        print("Success: All 3 Data Sources Processed.")
    except Exception as e:
        print(f"Error: {e}")
