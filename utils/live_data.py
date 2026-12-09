# utils/live_data.py — talks to the FastAPI backend (no pandas)

import os
from datetime import datetime, timezone

import requests

API_BASE = os.getenv("IOT_API_BASE", "http://127.0.0.1:8000")

DEVICE_META = {
    "fan-12v":   {"name": "12 V Exhaust Fan", "icon": "🌀", "kind": "DC", "color": "#00b4d8"},
    "bulb-230v": {"name": "230 V Bulb",       "icon": "💡", "kind": "AC", "color": "#ffd60a"},
}
FALLBACK_COLORS = ["#00e5a0", "#7b61ff", "#ff6b35", "#4d7fa8"]


def meta_for(device_id: str) -> dict:
    if device_id in DEVICE_META:
        return DEVICE_META[device_id]
    idx = sum(ord(c) for c in device_id) % len(FALLBACK_COLORS)
    return {"name": device_id, "icon": "🔌", "kind": "", "color": FALLBACK_COLORS[idx]}


def _get(path: str, params: dict | None = None):
    try:
        response = requests.get(f"{API_BASE}{path}", params=params, timeout=3)
        response.raise_for_status()
        return response.json()
    except Exception:
        return None


def is_api_online() -> bool:
    data = _get("/health")
    return bool(data and data.get("status") == "ok")


def get_devices() -> list[dict]:
    data = _get("/api/devices")
    return data if isinstance(data, list) else []


def get_history(device_id: str, limit: int = 300) -> list[dict]:
    data = _get("/api/history", {"device_id": device_id, "limit": limit})
    return data if isinstance(data, list) else []


def get_energy_today() -> dict:
    """Energy per device since local midnight, from the API."""
    midnight = datetime.now().astimezone().replace(hour=0, minute=0, second=0, microsecond=0)
    data = _get("/api/energy", {"since": midnight.astimezone(timezone.utc).isoformat()})
    return data if isinstance(data, dict) else {}


def parse_ts(ts: str):
    try:
        t = datetime.fromisoformat(ts)
    except (ValueError, TypeError):
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def seconds_since(ts: str):
    t = parse_ts(ts)
    return None if t is None else (datetime.now(timezone.utc) - t).total_seconds()


def to_local(ts: str):
    """Timestamp as a naive local datetime, for charts."""
    t = parse_ts(ts)
    return None if t is None else t.astimezone().replace(tzinfo=None)