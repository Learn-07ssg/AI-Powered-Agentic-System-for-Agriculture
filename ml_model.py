# ml_model.py
import pandas as pd
from datetime import datetime, timedelta

DATA_DIR = 'data'


def _read_weather():
    return pd.read_csv(f"{DATA_DIR}/weather.csv", comment='#', parse_dates=['date'])


def irrigation_advice(district: str = 'Pune', date_str: str = None, crop: str = 'Wheat') -> dict:
    """Simple rule-based irrigation advice.
    Logic (very small prototype):
    - If rainfall in last 3 days >= 10 mm => skip irrigation
    - Else if soil_moisture >= 0.20 => skip irrigation
    - Else suggest irrigation now (morning) and an approximate water depth suggestion.

    Returns a dict with keys: recommendation, reason, confidence (0-1).
    """
    df = _read_weather()
    if date_str:
        date = pd.to_datetime(date_str).normalize()
    else:
        date = df['date'].max()

    window_start = date - pd.Timedelta(days=2)
    recent = df[(df['date'] >= window_start) & (df['date'] <= date) & (df['district'] == district)]

    total_rain = recent['rainfall_mm'].sum() if not recent.empty else 0.0
    latest_sm = recent['soil_moisture'].iloc[-1] if not recent.empty else None

    # thresholds (prototype values)
    rain_threshold = 10.0
    soil_moisture_threshold = 0.20

    if total_rain >= rain_threshold:
        return {
            'recommendation': 'No irrigation needed',
            'reason': f'Total rainfall in last 3 days = {total_rain:.1f} mm (>= {rain_threshold} mm)',
            'confidence': 0.9
        }

    if latest_sm is not None and latest_sm >= soil_moisture_threshold:
        return {
            'recommendation': 'No irrigation needed (soil moisture adequate)',
            'reason': f'Soil moisture = {latest_sm:.2f} (>= {soil_moisture_threshold})',
            'confidence': 0.8
        }

    # suggest irrigation: simple rule to return a suggested depth based on temp and soil
    avg_temp = recent['temp_c'].mean() if not recent.empty else None
    # base depth (mm)
    base_depth = 20
    if avg_temp and avg_temp > 33:
        base_depth += 10
    if latest_sm and latest_sm < 0.12:
        base_depth += 10

    return {
        'recommendation': 'Irrigate today (morning suggested)',
        'reason': f'Low recent rainfall ({total_rain:.1f} mm) and soil moisture {latest_sm}',
        'suggested_depth_mm': base_depth,
        'confidence': 0.65
    }


def lookup_mandi_price(crop: str, market: str = None):
    df = pd.read_csv(f"{DATA_DIR}/mandi_prices.csv", comment='#', parse_dates=['date'])
    df = df[df['crop'].str.lower() == crop.lower()]
    if market:
        df = df[df['market'].str.lower() == market.lower()]
    if df.empty:
        return None
    latest = df.sort_values('date', ascending=False).iloc[0]
    return {
        'date': str(latest['date'].date()),
        'market': latest['market'],
        'crop': latest['crop'],
        'price_per_qtl': float(latest['price_per_qtl'])
    }


def suggest_crop(soil_type: str, season: str):
    df = pd.read_csv(f"{DATA_DIR}/crop_advice.csv", comment='#')
    df['soil_type'] = df['soil_type'].str.lower()
    df['season'] = df['season'].str.lower()
    candidates = df[(df['soil_type'] == soil_type.lower()) & (df['season'] == season.lower())]
    if candidates.empty:
        return None
    recs = []
    for _, r in candidates.iterrows():
        recs.append({'crop': r['crop'], 'advice': r['advice']})
    return recs