import pandas as pd
from prophet import Prophet
import matplotlib.pyplot as plt
import os

class ForecastEngine:
    def __init__(self, data_path):
        self.data_path = data_path
        self.df = None
        self.model = None
        self.forecast = None

    def load_and_prep_data(self):
        print("Loading data for Forecasting...")
        df = pd.read_csv(self.data_path)
        df.columns = df.columns.str.strip()
        df['date'] = pd.to_datetime(df['date'], format='%d-%m-%Y', errors='coerce')
        
        # Aggregate Daily Enrolments (National Level)
        df['Total'] = df['age_0_5'] + df['age_5_17'] + df['age_18_greater']
        daily_df = df.groupby('date')['Total'].sum().reset_index()
        
        # Renaissance format for Prophet
        daily_df.rename(columns={'date': 'ds', 'Total': 'y'}, inplace=True)
        self.df = daily_df.sort_values('ds')
        print(f"Time Series prepared: {len(self.df)} days.")

    def train_prophet(self):
        print("Training Prophet Model...")
        self.model = Prophet(yearly_seasonality=False, weekly_seasonality=True, daily_seasonality=False)
        self.model.fit(self.df)

    def predict_future(self, days=30):
        print(f"Forecasting next {days} days...")
        future = self.model.make_future_dataframe(periods=days)
        self.forecast = self.model.predict(future)
        
        # Save forecast
        self.forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].to_csv("d:/UIDAI HACATHON/forecast_results.csv", index=False)
        print("Forecast saved to forecast_results.csv")
        
    def plot_forecast(self):
        fig1 = self.model.plot(self.forecast)
        fig1.savefig("d:/UIDAI HACATHON/plots/prophet_forecast.png")
        print("Forecast plot saved.")

if __name__ == "__main__":
    file_path = "d:/UIDAI HACATHON/api_data_aadhar_enrolment/api_data_aadhar_enrolment/api_data_aadhar_enrolment_0_500000.csv"
    if os.path.exists(file_path):
        engine = ForecastEngine(file_path)
        engine.load_and_prep_data()
        engine.train_prophet()
        engine.predict_future()
        engine.plot_forecast()
    else:
        print("Data file not found.")
