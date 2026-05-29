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
