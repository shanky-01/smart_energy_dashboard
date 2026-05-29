# utils/iso_data.py
# Isolation Forest results on appliance_energy.txt
# Config: n_estimators=200, contamination=0.05, 12 features, StandardScaler

ISO_STATS = {
    'n_total': 1999, 'n_anomalies': 100, 'anom_pct': 5.0,
    'avg_normal_w': 87.0, 'avg_anom_w': 461.1, 'max_anom_w': 1080.0,
    'peak_hour': '19:00', 'peak_hour_count': 25,
    'worst_day': '24 Jan', 'worst_day_count': 17,
    'best_score': -0.1134, 'score_threshold': 0.0,
    'n_features': 12, 'n_estimators': 200,
    'features': ['Appliances','lights','T1','T2','T_out','RH_1',
                 'RH_out','Windspeed','hour','is_peak','rolling3','lag1'],
}

DAILY_WITH_ANOMALIES = [
    {"day": "11 Jan", "kwh": 5.74,  "n_anom": 4},
    {"day": "12 Jan", "kwh": 12.34, "n_anom": 3},
    {"day": "13 Jan", "kwh": 13.97, "n_anom": 0},
    {"day": "14 Jan", "kwh": 21.80, "n_anom": 15},
    {"day": "15 Jan", "kwh": 18.05, "n_anom": 9},
    {"day": "16 Jan", "kwh": 18.04, "n_anom": 10},
    {"day": "17 Jan", "kwh": 20.55, "n_anom": 8},
    {"day": "18 Jan", "kwh": 13.53, "n_anom": 9},
    {"day": "19 Jan", "kwh": 11.99, "n_anom": 7},
    {"day": "20 Jan", "kwh": 16.48, "n_anom": 9},
    {"day": "21 Jan", "kwh": 13.34, "n_anom": 5},
    {"day": "22 Jan", "kwh": 6.58,  "n_anom": 0},
    {"day": "23 Jan", "kwh": 13.40, "n_anom": 4},
    {"day": "24 Jan", "kwh": 21.64, "n_anom": 17},
    {"day": "25 Jan", "kwh": 3.86,  "n_anom": 0},
]

ANOMALIES_BY_HOUR = {
    0:0, 1:0, 2:0, 3:0, 4:0, 5:0, 6:0, 7:0,
    8:8, 9:6, 10:5, 11:4, 12:0, 13:4, 14:2,
    15:0, 16:1, 17:15, 18:10, 19:25, 20:10, 21:6, 22:4, 23:0,
}

SCORE_DISTRIBUTION = [
    {"range": "-0.12~-0.09", "count": 11,  "type": "anomaly"},
    {"range": "-0.09~-0.06", "count": 8,   "type": "anomaly"},
    {"range": "-0.06~-0.03", "count": 24,  "type": "anomaly"},
    {"range": "-0.03~0.00",  "count": 57,  "type": "anomaly"},
    {"range": "0.00~0.03",   "count": 129, "type": "normal"},
    {"range": "0.03~0.06",   "count": 195, "type": "normal"},
    {"range": "0.06~0.09",   "count": 296, "type": "normal"},
    {"range": "0.09~0.12",   "count": 319, "type": "normal"},
    {"range": "0.12~0.18",   "count": 959, "type": "normal"},
]

TOP_ANOMALIES = [
    {"label":"21/01 19:10","Appliances":590,"lights":30, "hour":19,"T_out":-0.8,"score":-0.1134},
    {"label":"14/01 17:10","Appliances":610,"lights":10, "hour":17,"T_out": 4.6,"score":-0.1049},
    {"label":"24/01 09:00","Appliances":710,"lights":20, "hour": 9,"T_out": 6.6,"score":-0.1041},
    {"label":"21/01 19:00","Appliances":890,"lights":20, "hour":19,"T_out":-0.8,"score":-0.1034},
    {"label":"14/01 17:00","Appliances":910,"lights": 0, "hour":17,"T_out": 4.6,"score":-0.0999},
    {"label":"16/01 19:00","Appliances":750,"lights":10, "hour":19,"T_out": 1.2,"score":-0.0959},
    {"label":"24/01 08:40","Appliances":690,"lights": 0, "hour": 8,"T_out": 6.5,"score":-0.0935},
    {"label":"21/01 18:50","Appliances":1070,"lights":10,"hour":18,"T_out":-0.8,"score":-0.0934},
    {"label":"17/01 17:40","Appliances":790,"lights": 0, "hour":17,"T_out": 0.7,"score":-0.0932},
    {"label":"15/01 20:10","Appliances":680,"lights":30, "hour":20,"T_out": 2.3,"score":-0.0921},
    {"label":"18/01 19:20","Appliances":660,"lights":20, "hour":19,"T_out":-1.1,"score":-0.0918},
    {"label":"19/01 08:50","Appliances":640,"lights":10, "hour": 8,"T_out":-2.8,"score":-0.0912},
    {"label":"20/01 17:30","Appliances":720,"lights": 0, "hour":17,"T_out":-1.5,"score":-0.0905},
    {"label":"24/01 09:10","Appliances":680,"lights":20, "hour": 9,"T_out": 6.6,"score":-0.0939},
    {"label":"15/01 19:40","Appliances":580,"lights":40, "hour":19,"T_out": 2.4,"score":-0.0897},
]

# Sampled time series — normal vs anomaly for full chart (every 3rd reading)
# Format: [index, appliances_W, is_anomaly, iso_score]
# Generated from actual IsolationForest run — 667 points
import json as _json, pathlib as _p
_ISO_TS_PATH = _p.Path(__file__).parent / 'iso_timeseries.json'

def get_timeseries():
    """Load pre-computed time series data."""
    if _ISO_TS_PATH.exists():
        with open(_ISO_TS_PATH) as f:
            return _json.load(f)
    return []