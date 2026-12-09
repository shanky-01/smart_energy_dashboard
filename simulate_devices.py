"""
Sends fake readings for the two loads in the architecture diagram, so you can
test the API + dashboard without any hardware.

  python simulate_devices.py                      # straight to the API, one reading/2 s
  python simulate_devices.py --mqtt               # through the MQTT broker, like the ESP32
  python simulate_devices.py --count 80 --interval 0.05 --anomaly-after 60

With --mqtt the readings take the same path as the real ESP32
(broker -> mqtt_receiver.py -> API), so mqtt_receiver.py must be running.
"""
import argparse
import json
import os
import random
import time

import requests

API = os.getenv("API_URL", "http://127.0.0.1:8000/api/readings")
KEY = os.getenv("IOT_API_KEY", "demo-key-change-me")
MQTT_SERVER = os.getenv("MQTT_SERVER", "broker.hivemq.com")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "student/energy-monitor/demo-2026")
NOMINAL_DT_S = 10   # the real ESP32 publishes every 10 s; used for energy only


def fan_reading(anomaly: bool):
    voltage = random.gauss(12.3, 0.08)
    current = random.gauss(1.10 if anomaly else 0.38, 0.03)   # blocked blades -> current jumps
    return voltage, max(current, 0)


def bulb_reading(anomaly: bool):
    voltage = random.gauss(230, 1.5)
    current = random.gauss(0.43 if anomaly else 0.26, 0.01)   # stronger bulb / surge
    return voltage, max(current, 0)


DEVICES = {"fan-12v": fan_reading, "bulb-230v": bulb_reading}


def make_sender(use_mqtt: bool):
    if not use_mqtt:
        def send(body):
            r = requests.post(API, json=body, headers={"X-API-Key": KEY}, timeout=5)
            r.raise_for_status()
        return send, lambda: None

    import paho.mqtt.client as mqtt
    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
                         client_id=f"energy-sim-{int(time.time())}")
    client.connect(MQTT_SERVER, MQTT_PORT, keepalive=60)
    client.loop_start()
    print(f"Publishing to {MQTT_SERVER} topic {MQTT_TOPIC}")

    def send(body):
        # Same field names the ESP32 sketch uses
        payload = {"device_id": body["device_id"], "voltage": body["voltage_v"],
                   "current": body["current_a"], "power": body["power_w"],
                   "energy": body["energy_wh"]}
        client.publish(MQTT_TOPIC, json.dumps(payload), qos=1).wait_for_publish(timeout=5)

    def close():
        client.loop_stop()
        client.disconnect()
    return send, close


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--interval", type=float, default=2.0, help="seconds between rounds")
    parser.add_argument("--count", type=int, default=0, help="rounds to send (0 = forever)")
    parser.add_argument("--anomaly-after", type=int, default=0,
                        help="start a 4-reading anomaly at this round (0 = none)")
    parser.add_argument("--mqtt", action="store_true",
                        help="publish through the MQTT broker instead of calling the API")
    args = parser.parse_args()

    send, close = make_sender(args.mqtt)
    energy = {d: 0.0 for d in DEVICES}
    i = 0
    try:
        while args.count == 0 or i < args.count:
            i += 1
            burst = args.anomaly_after and args.anomaly_after <= i < args.anomaly_after + 4
            for device_id, make in DEVICES.items():
                v, a = make(bool(burst))
                p = v * a
                energy[device_id] += p * NOMINAL_DT_S / 3600
                send({"device_id": device_id, "voltage_v": round(v, 2),
                      "current_a": round(a, 3), "power_w": round(p, 2),
                      "energy_wh": round(energy[device_id], 3)})
            if i % 10 == 0 or burst:
                print(f"round {i}{'  <-- ANOMALY' if burst else ''}")
            time.sleep(args.interval)
    except KeyboardInterrupt:
        pass
    finally:
        close()
    print(f"Sent {i} rounds.")


if __name__ == "__main__":
    main()