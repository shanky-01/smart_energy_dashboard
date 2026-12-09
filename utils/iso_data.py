# utils/iso_data.py — Isolation Forest results from appliance_energy__1_.txt
# IsolationForest(n_estimators=200, contamination=0.05, random_state=42)
# Features: Appliances, lights, T1, T2, T3, T_out, RH_1, RH_out,
#           Windspeed, hour, is_peak, is_night, rolling3, lag1

ISO_STATS = {
    'n_total':           1999,
    'n_anomalies':       100,
    'anom_pct':          5.0,
    'avg_normal_w':      87.0,
    'avg_anomaly_w':     461.3,
    'max_anomaly_w':     1080.0,
    'min_score':         -0.0994,
    'score_range_max':   0.1611,
    'peak_hour':         '19:00',
    'peak_hour_count':   21,
    'worst_day':         '14 Jan',
    'worst_day_count':   14,
    'n_features':        14,
    'n_estimators':      200,
    'contamination':     0.05,
    'features': ['Appliances','lights','T1','T2','T3','T_out',
                 'RH_1','RH_out','Windspeed','hour','is_peak',
                 'is_night','rolling3','lag1'],
}

DAILY_WITH_ANOMALIES = [
    {"day": "11 Jan", "kwh": 5.74,  "n_anom": 6},
    {"day": "12 Jan", "kwh": 12.34, "n_anom": 4},
    {"day": "13 Jan", "kwh": 13.97, "n_anom": 0},
    {"day": "14 Jan", "kwh": 21.80, "n_anom": 14},
    {"day": "15 Jan", "kwh": 18.05, "n_anom": 12},
    {"day": "16 Jan", "kwh": 18.04, "n_anom": 10},
    {"day": "17 Jan", "kwh": 20.55, "n_anom": 8},
    {"day": "18 Jan", "kwh": 13.53, "n_anom": 8},
    {"day": "19 Jan", "kwh": 11.99, "n_anom": 7},
    {"day": "20 Jan", "kwh": 16.48, "n_anom": 8},
    {"day": "21 Jan", "kwh": 13.34, "n_anom": 6},
    {"day": "22 Jan", "kwh": 6.58,  "n_anom": 0},
    {"day": "23 Jan", "kwh": 13.40, "n_anom": 4},
    {"day": "24 Jan", "kwh": 21.64, "n_anom": 13},
    {"day": "25 Jan", "kwh": 3.86,  "n_anom": 0},
]

ANOMALIES_BY_HOUR = {
    0:1,  1:2,  2:0,  3:0,  4:0,  5:0,
    6:0,  7:0,  8:8,  9:6,  10:4, 11:3,
    12:0, 13:4, 14:2, 15:0, 16:1, 17:13,
    18:8, 19:21, 20:11, 21:6, 22:10, 23:0,
}

TOP_ANOMALIES = [
    {"label":"14/01 17:00","v":910,  "lights":0,  "hour":17,"T_out":4.6,  "score":-0.0994},
    {"label":"21/01 19:00","v":890,  "lights":20, "hour":19,"T_out":-0.8, "score":-0.0959},
    {"label":"24/01 08:40","v":690,  "lights":10, "hour":8, "T_out":6.43, "score":-0.0929},
    {"label":"24/01 08:50","v":800,  "lights":10, "hour":8, "T_out":6.52, "score":-0.0901},
    {"label":"21/01 19:10","v":590,  "lights":30, "hour":19,"T_out":-0.77,"score":-0.0890},
    {"label":"24/01 09:00","v":710,  "lights":20, "hour":9, "T_out":6.6,  "score":-0.0869},
    {"label":"16/01 19:00","v":750,  "lights":20, "hour":19,"T_out":2.0,  "score":-0.0863},
    {"label":"14/01 17:10","v":610,  "lights":10, "hour":17,"T_out":4.58, "score":-0.0838},
    {"label":"16/01 18:50","v":1080, "lights":30, "hour":18,"T_out":2.08, "score":-0.0815},
    {"label":"21/01 18:50","v":1070, "lights":30, "hour":18,"T_out":-0.62,"score":-0.0806},
    {"label":"24/01 08:30","v":850,  "lights":20, "hour":8, "T_out":6.35, "score":-0.0760},
    {"label":"24/01 09:10","v":680,  "lights":20, "hour":9, "T_out":6.58, "score":-0.0758},
    {"label":"17/01 17:40","v":790,  "lights":10, "hour":17,"T_out":-0.27,"score":-0.0729},
    {"label":"20/01 19:00","v":540,  "lights":30, "hour":19,"T_out":-0.2, "score":-0.0707},
    {"label":"18/01 21:00","v":600,  "lights":0,  "hour":21,"T_out":-3.0, "score":-0.0623},
]

SCORE_DISTRIBUTION = [
    {"range":"-0.10 to -0.08","count":4,   "type":"anomaly"},
    {"range":"-0.08 to -0.06","count":14,  "type":"anomaly"},
    {"range":"-0.06 to -0.04","count":26,  "type":"anomaly"},
    {"range":"-0.04 to  0.00","count":56,  "type":"anomaly"},
    {"range":" 0.00 to  0.04","count":182, "type":"normal"},
    {"range":" 0.04 to  0.08","count":347, "type":"normal"},
    {"range":" 0.08 to  0.12","count":589, "type":"normal"},
    {"range":" 0.12 to  0.16","count":781, "type":"normal"},
]