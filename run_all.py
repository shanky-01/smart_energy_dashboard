"""
Starts the whole system with one command:

  python run_all.py              # API + MQTT receiver + dashboard (real ESP32)
  python run_all.py --simulate   # same, plus fake fan/bulb data sent over MQTT
  python run_all.py --no-mqtt --simulate   # offline test: simulator writes to the API directly
  python run_all.py --lan        # ESP32 sends by HTTP over the local Wi-Fi (USE_HTTP = true)

Press Ctrl+C once to stop everything.
"""
import argparse
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
PY = sys.executable


def wait_for_api(timeout_s=20) -> bool:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            with urlopen("http://127.0.0.1:8000/health", timeout=2) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.5)
    return False


def lan_ips():
    """IPv4 addresses of this laptop on the local network."""
    ips = set()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))        # no packet is sent
        ips.add(s.getsockname()[0])
        s.close()
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except OSError:
        pass
    return sorted(ip for ip in ips if not ip.startswith("127."))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--simulate", action="store_true", help="also run the device simulator")
    parser.add_argument("--no-mqtt", action="store_true",
                        help="do not start the MQTT receiver (offline testing)")
    parser.add_argument("--no-browser", action="store_true", help="do not open the browser")
    parser.add_argument("--lan", action="store_true",
                        help="let devices on the local Wi-Fi (the ESP32) reach the API over HTTP")
    args = parser.parse_args()

    procs = []

    def start(name, cmd):
        print(f"[run_all] starting {name}: {' '.join(cmd[1:])}")
        procs.append((name, subprocess.Popen(cmd, cwd=HERE)))

    try:
        host = "0.0.0.0" if args.lan else "127.0.0.1"
        start("API", [PY, "-m", "uvicorn", "api_server:app", "--host", host, "--port", "8000"])
        if not wait_for_api():
            print("[run_all] API did not start. Is port 8000 already in use?")
            return
        print("[run_all] API is up at http://127.0.0.1:8000")
        if args.lan:
            ips = lan_ips()
            print("[run_all] LAN mode: the ESP32 can now POST readings to this laptop.")
            for ip in ips:
                print(f"[run_all]   set LAPTOP_IP = \"{ip}\" in the sketch  ->  http://{ip}:8000/api/readings")
            print("[run_all]   If Windows asks, ALLOW Python on 'Private networks' (firewall).")

        if not args.no_mqtt:
            start("MQTT receiver", [PY, "mqtt_receiver.py"])
        # headless: no first-run e-mail prompt; we open the browser ourselves
        start("Dashboard", [PY, "-m", "streamlit", "run", "app.py",
                            "--server.headless", "true", "--browser.gatherUsageStats", "false"])
        if args.simulate:
            time.sleep(3)
            sim = [PY, "simulate_devices.py", "--anomaly-after", "60"]
            if not args.no_mqtt:
                sim.append("--mqtt")
            start("Simulator", sim)

        print("[run_all] Dashboard: http://localhost:8501   (Ctrl+C to stop everything)")
        if not args.no_browser:
            time.sleep(4)
            webbrowser.open("http://localhost:8501")
        while True:
            time.sleep(1)
            for name, p in procs:
                if p.poll() is not None and name != "Simulator":
                    print(f"[run_all] {name} stopped (exit code {p.returncode}); shutting down.")
                    return
    except KeyboardInterrupt:
        pass
    finally:
        print("[run_all] stopping...")
        for _, p in reversed(procs):
            if p.poll() is None:
                p.terminate()
        for _, p in procs:
            try:
                p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                p.kill()


if __name__ == "__main__":
    main()