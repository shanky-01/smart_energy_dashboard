# utils/live_summary.py — one shared snapshot of the live IoT data
#
# The header, the sidebar and the Dashboard page all read from here, so the
# whole app agrees on what is online and what is anomalous, and the API is
# asked only once per refresh.

from datetime import datetime

import streamlit as st

from utils.live_anomaly import analyze
from utils.live_data import (
    get_devices, get_energy_today, get_history, is_api_online,
    meta_for, seconds_since, to_local,
)

ONLINE_WITHIN_S = 60     # a device counts as online if it reported in the last 60 s
HISTORY_LIMIT = 300      # readings per device used for the charts and the model


@st.cache_data(ttl=30, show_spinner=False)
def _history_and_analysis(device_id: str, last_id: int):
    """History + anomaly analysis for one device. Re-runs only when a new
    reading arrives (last_id changes), so the 5-second refresh stays light."""
    rows = get_history(device_id, HISTORY_LIMIT)
    return rows, analyze(rows)


@st.cache_data(ttl=1, show_spinner=False)
def live_snapshot() -> dict:
    online = is_api_online()
    devices = get_devices() if online else []
    histories, analyses = {}, {}
    for d in devices:
        rows, a = _history_and_analysis(d["device_id"], d["id"])
        histories[d["device_id"]] = rows
        analyses[d["device_id"]] = a
    energy = get_energy_today() if devices else {}

    fresh = [d for d in devices
             if (seconds_since(d["timestamp"]) or 1e9) <= ONLINE_WITHIN_S]
    statuses = {d["device_id"]: analyses[d["device_id"]]["status"] for d in fresh}
    anomalous = [d["device_id"] for d in fresh if statuses[d["device_id"]] == "anomaly"]

    if anomalous:
        status = "Anomaly"
    elif statuses and all(s == "learning" for s in statuses.values()):
        status = "Learning"
    elif statuses:
        status = "Normal"
    elif online:
        status = "No data"
    else:
        status = "Offline"

    ages = [seconds_since(d["timestamp"]) for d in devices]
    ages = [a for a in ages if a is not None]

    return {
        "online": online,
        "devices": devices,
        "fresh": fresh,
        "histories": histories,
        "analyses": analyses,
        "energy": energy,
        "anomalous": anomalous,
        "status": status,
        "last_seen_s": min(ages) if ages else None,
        "taken_at": datetime.now(),
    }


def recent_anomalies(snap: dict, per_device: int = 60, limit: int = 6) -> list[dict]:
    """Flagged readings among each device's last `per_device` readings, newest first."""
    events = []
    for did, rows in snap["histories"].items():
        a = snap["analyses"][did]
        base = a.get("baseline_power_w")
        tail = list(zip(rows, a["flags"]))[-per_device:]
        for r, flag in tail:
            if not flag:
                continue
            events.append({
                "device_id": did,
                "name": meta_for(did)["name"],
                "icon": meta_for(did)["icon"],
                "time": to_local(r["timestamp"]),
                "timestamp": r["timestamp"],
                "power_w": r["power_w"],
                "current_a": r["current_a"],
                "voltage_v": r["voltage_v"],
                "baseline_w": base,
            })
    events.sort(key=lambda e: e["timestamp"], reverse=True)
    return events[:limit]


def ago(seconds) -> str:
    if seconds is None:
        return "never"
    if seconds < 120:
        return f"{int(seconds)} s ago"
    if seconds < 7200:
        return f"{int(seconds // 60)} min ago"
    return f"{int(seconds // 3600)} h ago"