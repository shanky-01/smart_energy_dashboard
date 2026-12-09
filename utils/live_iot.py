
import requests

API_URL = "http://127.0.0.1:8000/api/latest"


def get_latest_reading():
    """Fetch the latest sensor reading from the FastAPI backend."""
    try:
        response = requests.get(API_URL, timeout=3)
        response.raise_for_status()
        data = response.json()

        return {
            "connected": True,
            "timestamp": data.get("timestamp"),
            "device_id": data.get("device_id", "Unknown"),
            "voltage_v": data.get("voltage_v"),
            "current_a": data.get("current_a"),
            "power_w": data.get("power_w"),
            "energy_wh": data.get("energy_wh"),
            "error": None,
        }

    except (requests.RequestException, ValueError) as exc:
        return {
            "connected": False,
            "timestamp": None,
            "device_id": None,
            "voltage_v": None,
            "current_a": None,
            "power_w": None,
            "energy_wh": None,
            "error": str(exc),
        }
