# Smart Energy Monitoring Dashboard — Streamlit App

A full-fidelity Streamlit recreation of the Figma-designed Smart Energy Monitoring Dashboard.
Dark glassmorphism UI · Plotly charts · IoT device control · AI anomaly alerts

---

## 📁 Project Structure

```
smart_energy_dashboard/
├── app.py                    ← Main entry point (run this)
├── requirements.txt
├── styles/
│   └── style.css             ← Full custom CSS (dark theme, glass cards, etc.)
├── utils/
│   ├── data.py               ← All mock IoT data
│   └── charts.py             ← Plotly chart builders
├── components/
│   ├── ui.py                 ← Reusable HTML/CSS component builders
│   ├── dashboard.py          ← Main Dashboard page
│   ├── home_monitoring.py    ← Home Monitoring page
│   ├── farm_monitoring.py    ← Farm Monitoring page
│   ├── analytics.py          ← Analytics page
│   ├── alerts.py             ← Alerts & Notifications page
│   └── settings.py           ← Settings page
└── assets/                   ← (for future image/icon assets)
```

---

## 🚀 Quick Start

### 1. Clone / download the project
```bash
cd smart_energy_dashboard
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
streamlit run app.py
```

The app opens automatically at **http://localhost:8501**

---

## 💻 Running in VS Code

1. Open the `smart_energy_dashboard` folder in VS Code
2. Open the integrated terminal (`Ctrl+`` ` or `View → Terminal`)
3. Run:
   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```
4. VS Code will prompt to open in browser — click **Open in Browser**

### Recommended VS Code extensions:
- **Python** (Microsoft)
- **Pylance** (Microsoft)
- **Streamlit Snippets** (optional)

---

## 🎨 Design Features

| Feature | Implementation |
|---|---|
| Dark navy background | CSS `linear-gradient` on body |
| Glassmorphism cards | `backdrop-filter: blur(14px)` + rgba backgrounds |
| Cyan (#00b4d8) accent | CSS variables throughout |
| JetBrains Mono data | Google Fonts + CSS font stacks |
| Orbitron headings | Google Fonts for sci-fi aesthetic |
| Plotly area charts | Transparent backgrounds, gradient fills |
| Device toggles | Streamlit `st.toggle` + sidebar |
| Live anomaly alerts | Styled HTML cards with severity colors |
| Resolve alerts | `st.session_state` tracking |
| Page navigation | Session state + sidebar buttons |
| Responsive layout | `st.columns` with proportional widths |

---

## 📊 Pages

| Page | Key Features |
|---|---|
| **Dashboard** | 5 metrics, realtime area chart, anomaly panel, device grid, power pie, infra status |
| **Home Monitoring** | Room overview, 4-device appliance chart, home device controls |
| **Farm Monitoring** | Irrigation zones with moisture bars, farm power chart, anomaly banner |
| **Analytics** | 7D/30D/90D tabs, monthly trend, device breakdown bars, weekly comparison |
| **Alerts** | Filter by severity, resolve alerts, status tracking |
| **Settings** | General, Notifications, AI Model, Devices, Account sections |

---

## 🔌 Running with the ESP32 (live data)

One command starts the API, the MQTT receiver and the dashboard:

```bash
python run_all.py              # real ESP32
python run_all.py --simulate   # no hardware: fake fan + bulb data over MQTT, with an anomaly at round 60
```

Press **Ctrl+C** once to stop everything. The dashboard opens at http://localhost:8501.

### What the ESP32 must send

Publish JSON to the broker `broker.hivemq.com`, port `1883`, topic
`student/energy-monitor/demo-2026` (must match `MQTT_TOPIC` in `mqtt_receiver.py`).
One message per device, every ~10 s:

```json
{"device_id": "fan-12v", "voltage": 12.3, "current": 0.38, "power": 4.7, "energy": 12.4}
{"device_id": "bulb-230v", "voltage": 230.1, "current": 0.26, "power": 59.8, "energy": 103.2}
```

- `device_id` **must** be `fan-12v` or `bulb-230v` to get the right name and icon
  (any other id still works, shown with its raw name).
- Only `voltage` is required. If `power` is missing it is estimated as voltage × current.
- `energy` is the device's own running total in Wh (optional).
- Both devices can also go in one message: `[{...}, {...}]`.

### How anomalies show up

- Each device learns its own normal pattern from its first **30 readings** (status *Learning*).
- After that, unusual readings are marked with a red ✕ on the Real-Time Power chart,
  listed in the **AI Anomaly Detection** panel, and turn the banner, the device badge
  and the 🔔 counter red.
- A device drawing under 1 W is shown as **Off**, not as an anomaly.
- A device that has not reported for 60 s is shown as **Offline**.

### Option B: ESP32 → laptop over local Wi-Fi (HTTP, no internet needed)

1. Laptop: `python run_all.py --lan` and note the printed `LAPTOP_IP`.
   If Windows Firewall asks, allow Python on **Private networks**.
2. Sketch: `USE_HTTP = true`, `LAPTOP_IP = "<that IP>"`, upload.
3. The ESP32 POSTs to `http://<laptop-ip>:8000/api/readings` with header
   `X-API-Key: demo-key-change-me` and JSON:
   `{"device_id":"fan-12v","voltage_v":12.0,"current_a":0.381,"power_w":4.57,"energy_wh":0.012}`
   The laptop adds the timestamp when the reading arrives.

`USE_TEST_DATA = true` in the sketch sends realistic fake fan + bulb readings (with a short
fault every ~5 min), so the whole ESP32 → dashboard path can be tested before the sensors are wired.