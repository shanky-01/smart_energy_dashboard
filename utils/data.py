# utils/data.py — All mock data matching the React/Figma source exactly
import os
import csv



REALTIME_DATA = [
    {"time": "00:00", "AC": 2.1, "Pump": 1.2, "Irrigation": 0.8, "Lights": 0.3, "Fridge": 0.5},
    {"time": "02:00", "AC": 2.0, "Pump": 1.1, "Irrigation": 0.9, "Lights": 0.2, "Fridge": 0.5},
    {"time": "04:00", "AC": 1.8, "Pump": 0.9, "Irrigation": 0.7, "Lights": 0.1, "Fridge": 0.5},
    {"time": "06:00", "AC": 2.3, "Pump": 1.4, "Irrigation": 7.2, "Lights": 0.4, "Fridge": 0.5},
    {"time": "08:00", "AC": 3.2, "Pump": 1.8, "Irrigation": 1.1, "Lights": 0.8, "Fridge": 0.5},
    {"time": "10:00", "AC": 3.8, "Pump": 2.1, "Irrigation": 1.3, "Lights": 0.9, "Fridge": 0.6},
    {"time": "12:00", "AC": 4.2, "Pump": 2.4, "Irrigation": 1.5, "Lights": 1.0, "Fridge": 0.6},
    {"time": "14:00", "AC": 4.5, "Pump": 2.2, "Irrigation": 1.4, "Lights": 0.8, "Fridge": 0.6},
    {"time": "16:00", "AC": 4.1, "Pump": 2.0, "Irrigation": 1.2, "Lights": 0.7, "Fridge": 0.5},
    {"time": "18:00", "AC": 3.9, "Pump": 2.5, "Irrigation": 8.4, "Lights": 1.2, "Fridge": 0.5},
    {"time": "20:00", "AC": 3.5, "Pump": 1.9, "Irrigation": 1.0, "Lights": 1.5, "Fridge": 0.5},
    {"time": "22:00", "AC": 2.8, "Pump": 1.5, "Irrigation": 0.8, "Lights": 1.1, "Fridge": 0.5},
]

WEEKLY_DATA = [
    {"day": "Mon", "Home": 45, "Farm": 62},
    {"day": "Tue", "Home": 52, "Farm": 58},
    {"day": "Wed", "Home": 48, "Farm": 71},
    {"day": "Thu", "Home": 61, "Farm": 65},
    {"day": "Fri", "Home": 55, "Farm": 54},
    {"day": "Sat", "Home": 67, "Farm": 48},
    {"day": "Sun", "Home": 43, "Farm": 42},
]

HOME_HOURLY_DATA = [
    {"time": "00:00", "AC": 0,   "Lights": 0.1, "Fridge": 0.5, "Washer": 0},
    {"time": "02:00", "AC": 0,   "Lights": 0,   "Fridge": 0.5, "Washer": 0},
    {"time": "04:00", "AC": 0,   "Lights": 0,   "Fridge": 0.5, "Washer": 0},
    {"time": "06:00", "AC": 0,   "Lights": 0.3, "Fridge": 0.5, "Washer": 0},
    {"time": "08:00", "AC": 2.1, "Lights": 0.8, "Fridge": 0.5, "Washer": 1.2},
    {"time": "10:00", "AC": 2.8, "Lights": 0.4, "Fridge": 0.6, "Washer": 0},
    {"time": "12:00", "AC": 3.2, "Lights": 0.6, "Fridge": 0.6, "Washer": 0},
    {"time": "14:00", "AC": 3.5, "Lights": 0.4, "Fridge": 0.6, "Washer": 1.2},
    {"time": "16:00", "AC": 3.1, "Lights": 0.5, "Fridge": 0.5, "Washer": 0},
    {"time": "18:00", "AC": 2.8, "Lights": 1.2, "Fridge": 0.5, "Washer": 0},
    {"time": "20:00", "AC": 2.4, "Lights": 1.5, "Fridge": 0.5, "Washer": 0},
    {"time": "22:00", "AC": 1.8, "Lights": 1.1, "Fridge": 0.5, "Washer": 0},
]

FARM_HOURLY_DATA = [
    {"time": "00:00", "Pump": 0.8, "Irrigation": 0.5},
    {"time": "02:00", "Pump": 0.6, "Irrigation": 0.4},
    {"time": "04:00", "Pump": 0.7, "Irrigation": 0.5},
    {"time": "06:00", "Pump": 1.2, "Irrigation": 7.2},
    {"time": "08:00", "Pump": 1.8, "Irrigation": 1.1},
    {"time": "10:00", "Pump": 2.1, "Irrigation": 1.3},
    {"time": "12:00", "Pump": 2.4, "Irrigation": 1.5},
    {"time": "14:00", "Pump": 2.2, "Irrigation": 1.4},
    {"time": "16:00", "Pump": 2.0, "Irrigation": 1.2},
    {"time": "18:00", "Pump": 2.5, "Irrigation": 8.4},
    {"time": "20:00", "Pump": 1.9, "Irrigation": 1.0},
    {"time": "22:00", "Pump": 1.5, "Irrigation": 0.8},
]

MONTHLY_DATA = [
    {"month": "Dec", "Home": 182, "Farm": 241, "Total": 423},
    {"month": "Jan", "Home": 195, "Farm": 258, "Total": 453},
    {"month": "Feb", "Home": 178, "Farm": 219, "Total": 397},
    {"month": "Mar", "Home": 165, "Farm": 284, "Total": 449},
    {"month": "Apr", "Home": 171, "Farm": 271, "Total": 442},
    {"month": "May", "Home": 159, "Farm": 263, "Total": 422},
]

DEVICE_BREAKDOWN = [
    {"device": "Air Conditioner",   "pct": 38, "kWh": "69.9", "color": "#00b4d8"},
    {"device": "Irrigation Motor",  "pct": 28, "kWh": "51.5", "color": "#7b61ff"},
    {"device": "Water Pump",        "pct": 16, "kWh": "29.4", "color": "#00e5a0"},
    {"device": "Lights",            "pct": 9,  "kWh": "16.6", "color": "#ffd60a"},
    {"device": "Refrigerator",      "pct": 6,  "kWh": "11.0", "color": "#ff6b35"},
    {"device": "Washing Machine",   "pct": 3,  "kWh": "5.5",  "color": "#4d7fa8"},
]

ALL_ALERTS = [
    {"id": 1, "device": "Irrigation Motor",  "message": "Unusual energy spike — 8.4 kW vs. baseline 1.2 kW",       "severity": "critical", "time": "2 min ago",  "detail": "Isolation Forest flagged 600% deviation from learned pattern"},
    {"id": 2, "device": "Air Conditioner",   "message": "Power 23% above weekly average for this time slot",       "severity": "warning",  "time": "18 min ago", "detail": "Possible refrigerant leak or blocked filter — check maintenance log"},
    {"id": 3, "device": "Water Pump",        "message": "Intermittent micro-fluctuations in current draw",         "severity": "info",     "time": "1 hr ago",   "detail": "ACS712 sensor reporting minor variance — possible vibration interference"},
    {"id": 4, "device": "Grid Connection",   "message": "Power factor below 0.85 threshold",                      "severity": "warning",  "time": "3 hr ago",   "detail": "Check inverter settings and reactive load balance"},
    {"id": 5, "device": "System",            "message": "ESP32 reconnected after 45-second disconnect",            "severity": "info",     "time": "5 hr ago",   "detail": "WiFi signal strength improved — connection now stable"},
    {"id": 6, "device": "Irrigation Motor",  "message": "Previous spike resolved — current draw normalized",       "severity": "info",     "time": "Yesterday",  "detail": "Auto-recovery confirmed by ML model at 99.1% confidence"},
    {"id": 7, "device": "Water Pump",        "message": "Daily runtime exceeded recommended 8 hours",              "severity": "warning",  "time": "Yesterday",  "detail": "Consider scheduling optimization to reduce motor wear"},
]

SEED_DEVICES = [
    {"id": "pump",       "name": "Water Pump",       "icon": "💧", "power": 1.2,  "status": True,  "health": "Good",    "healthStatus": "good"},
    {"id": "irrigation", "name": "Irrigation Motor", "icon": "⚙️", "power": 8.4,  "status": True,  "health": "Warning", "healthStatus": "warning"},
    {"id": "ac",         "name": "Air Conditioner",  "icon": "❄️", "power": 4.1,  "status": True,  "health": "Good",    "healthStatus": "good"},
    {"id": "fridge",     "name": "Refrigerator",     "icon": "🧊", "power": 0.5,  "status": True,  "health": "Good",    "healthStatus": "good"},
    {"id": "lights",     "name": "Lights",           "icon": "💡", "power": 1.2,  "status": True,  "health": "Good",    "healthStatus": "good"},
    {"id": "washer",     "name": "Washing Machine",  "icon": "🔄", "power": 0.5,  "status": False, "health": "Idle",    "healthStatus": "idle"},
]

SMART_FEATURES = [
    {"label": "IoT Sensors",      "icon": "📡", "desc": "12 Active",  "color": "#00b4d8"},
    {"label": "ESP32 MCU",        "icon": "🔲", "desc": "Online",     "color": "#00e5a0"},
    {"label": "ACS712 Sensor",    "icon": "⚡", "desc": "Calibrated", "color": "#ffd60a"},
    {"label": "Machine Learning", "icon": "🤖", "desc": "Model v2.3", "color": "#7b61ff"},
    {"label": "Isolation Forest", "icon": "🛡️", "desc": "99.1% Acc.", "color": "#ff6b35"},
]

ROOMS = [
    {"name": "Living Room",  "icon": "🏠", "usage": "3.2 kWh", "devices": 3, "temp": "24°C", "status": "active"},
    {"name": "Bedroom",      "icon": "🌙", "usage": "1.1 kWh", "devices": 2, "temp": "22°C", "status": "active"},
    {"name": "Kitchen",      "icon": "⚡", "usage": "2.4 kWh", "devices": 3, "temp": "26°C", "status": "active"},
    {"name": "Utility Room", "icon": "🔄", "usage": "0.6 kWh", "devices": 1, "temp": "28°C", "status": "idle"},
]

ZONES = [
    {"name": "Zone A — Wheat",      "moisture": 72, "coverage": "2.4 ha", "status": "irrigating", "flow": "420 L/hr"},
    {"name": "Zone B — Corn",       "moisture": 45, "coverage": "1.8 ha", "status": "scheduled",  "flow": "0 L/hr"},
    {"name": "Zone C — Vegetables", "moisture": 88, "coverage": "0.6 ha", "status": "optimal",    "flow": "120 L/hr"},
    {"name": "Zone D — Fallow",     "moisture": 30, "coverage": "1.2 ha", "status": "dry",        "flow": "0 L/hr"},
]

ZONE_COLORS = {
    "irrigating": "#00b4d8",
    "scheduled":  "#ffd60a",
    "optimal":    "#00e5a0",
    "dry":        "#ff6b35",
}

HEALTH_COLORS = {
    "good":     "#00e5a0",
    "warning":  "#ffd60a",
    "idle":     "#4d7fa8",
    "critical": "#ff3d3d",
}

DEVICE_COLORS = {
    "ac":         "#00b4d8",
    "pump":       "#00e5a0",
    "irrigation": "#7b61ff",
    "fridge":     "#ff6b35",
    "lights":     "#ffd60a",
    "washer":     "#4d7fa8",
}


# ─────────────────────────────────────────────────────────────
# Real Home Energy ML Dataset
# ─────────────────────────────────────────────────────────────

ML_DATA_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "dataset",
    "home_energy.csv"
)

def load_home_ml_data():
    """Load the home-energy dataset WITHOUT pandas.
    Returns a list of dicts (one per row); numeric values become floats."""
    if not os.path.exists(ML_DATA_PATH):
        return []

    with open(ML_DATA_PATH, newline="", encoding="utf-8") as f:
        sample = f.read(2048)
        f.seek(0)
        # Your file is named .csv but was read with sep="\t",
        # so detect tab vs comma automatically.
        delimiter = "\t" if sample.count("\t") > sample.count(",") else ","
        rows = list(csv.DictReader(f, delimiter=delimiter))

    for row in rows:
        for key, value in row.items():
            try:
                row[key] = float(value)
            except (ValueError, TypeError):
                pass   # leave dates and text as strings
    return rows