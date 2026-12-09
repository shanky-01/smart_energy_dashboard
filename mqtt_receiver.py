"""
Listens to the ESP32 on MQTT and saves every reading through the local API.

  python mqtt_receiver.py

Payload from the ESP32 (JSON). One device per message:
  {"device_id": "fan-12v", "voltage": 12.3, "current": 0.38, "power": 4.7, "energy": 12.4}
or several devices in one message (a list, or {"readings": [...]}).
Field names with units also work: voltage_v, current_a, power_w, energy_wh.
Only voltage is required; missing fields default to 0. If power is missing it is
estimated as voltage x current.
"""
import json
import os
import time

import paho.mqtt.client as mqtt
import requests

# MQTT broker settings
MQTT_SERVER = os.getenv("MQTT_SERVER", "broker.hivemq.com")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
# Public broker: use a long, hard-to-guess topic (must match the ESP32 sketch)
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "student/energy-monitor/demo-2026")

# Local FastAPI backend
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/api/readings")
API_KEY = os.getenv("IOT_API_KEY", "demo-key-change-me")

# Limits mirror the API's validation so bad data is rejected here with a clear message
LIMITS = {
    "voltage_v": (0, 300),
    "current_a": (0, 100),
    "power_w": (0, 30000),
    "energy_wh": (0, 1_000_000_000),
}

ALIASES = {
    "voltage_v": ("voltage", "voltage_v", "v"),
    "current_a": ("current", "current_a", "i"),
    "power_w": ("power", "power_w", "p"),
    "energy_wh": ("energy", "energy_wh", "e"),
}


def _pick(payload: dict, field: str):
    for name in ALIASES[field]:
        if name in payload and payload[name] is not None:
            return payload[name]
    return None


def build_reading(payload: dict) -> dict:
    """Turn one ESP32 reading into an API reading. Raises ValueError for bad data."""
    if not isinstance(payload, dict):
        raise ValueError("reading must be a JSON object")
    raw = {f: _pick(payload, f) for f in ALIASES}
    if raw["voltage_v"] is None:
        raise ValueError("voltage is missing")

    reading = {"device_id": str(payload.get("device_id", "esp32-01"))[:50]}
    for field, value in raw.items():
        reading[field] = float(value) if value is not None else 0.0
        if reading[field] != reading[field]:          # NaN from a bad sensor read
            raise ValueError(f"{field} is not a number")

    # If the device sent voltage and current but no power, estimate apparent power
    if raw["power_w"] is None and reading["current_a"] > 0:
        reading["power_w"] = round(reading["voltage_v"] * reading["current_a"], 2)

    for key, (low, high) in LIMITS.items():
        if not low <= reading[key] <= high:
            raise ValueError(f"{key}={reading[key]} outside {low}-{high}")
    return reading


def split_payload(data) -> list:
    """One message may hold one reading, a list, or {"readings": [...]}."""
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and isinstance(data.get("readings"), list):
        return data["readings"]
    return [data]


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print(f"Connected to {MQTT_SERVER}")
        client.subscribe(MQTT_TOPIC)
        print(f"Subscribed to: {MQTT_TOPIC}")
    else:
        print(f"MQTT connection failed: {reason_code}")


def on_disconnect(client, userdata, flags, reason_code, properties):
    print(f"Disconnected from broker ({reason_code}); reconnecting automatically...")


def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        print(f"Invalid MQTT message (not JSON): {error}")
        return

    for item in split_payload(data):
        try:
            reading = build_reading(item)
            response = requests.post(API_URL, json=reading,
                                     headers={"X-API-Key": API_KEY}, timeout=5)
            response.raise_for_status()
            print(f"{reading['device_id']} | {reading['voltage_v']:.1f} V | "
                  f"{reading['current_a']:.3f} A | {reading['power_w']:.1f} W | "
                  f"saved ({response.status_code})")
        except (ValueError, TypeError) as error:
            print(f"Invalid reading skipped: {error} -> {item}")
        except requests.RequestException as error:
            print(f"API request failed (is api_server running?): {error}")


def main():
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id=f"energy-dashboard-{int(time.time())}",
    )
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message
    client.reconnect_delay_set(min_delay=1, max_delay=30)

    print(f"Connecting to {MQTT_SERVER}:{MQTT_PORT} ...")
    while True:                       # keep trying if the network is not up yet
        try:
            client.connect(MQTT_SERVER, MQTT_PORT, keepalive=60)
            break
        except KeyboardInterrupt:
            return
        except Exception as error:
            print(f"Cannot reach broker ({error}); retrying in 5 s")
            time.sleep(5)

    try:
        client.loop_forever(retry_first_connection=True)
    except KeyboardInterrupt:
        print("Stopping MQTT receiver...")
        client.disconnect()


if __name__ == "__main__":
    main()