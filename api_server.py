import os
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "iot_readings.db"
API_KEY = os.getenv("IOT_API_KEY", "demo-key-change-me")

app = FastAPI(title="Smart Energy IoT API")


class SensorReading(BaseModel):
    device_id: str = Field(default="esp32-01", max_length=50)
    voltage_v: float = Field(ge=0, le=300)
    current_a: float = Field(ge=0, le=100)
    power_w: float = Field(ge=0, le=30000)
    energy_wh: float = Field(ge=0, le=1_000_000_000)


def get_connection():
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                device_id TEXT NOT NULL,
                voltage_v REAL NOT NULL,
                current_a REAL NOT NULL,
                power_w REAL NOT NULL,
                energy_wh REAL NOT NULL
            )
        """)
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_readings_device ON readings (device_id, id)"
        )
        connection.commit()


init_db()


@app.get("/")
def root():
    return {
        "status": "online",
        "service": "Smart Energy IoT API",
        "database": DB_PATH.name,
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/readings")
def receive_reading(
    reading: SensorReading,
    x_api_key: str = Header(default="")
):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")

    timestamp = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO readings (
                timestamp, device_id, voltage_v,
                current_a, power_w, energy_wh
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            timestamp,
            reading.device_id,
            reading.voltage_v,
            reading.current_a,
            reading.power_w,
            reading.energy_wh,
        ))
        connection.commit()
        reading_id = cursor.lastrowid

    return {
        "status": "saved",
        "id": reading_id,
        "timestamp": timestamp,
    }


@app.get("/api/latest")
def latest_reading(device_id: Optional[str] = None):
    with get_connection() as connection:
        if device_id:
            row = connection.execute(
                "SELECT * FROM readings WHERE device_id = ? ORDER BY id DESC LIMIT 1",
                (device_id,),
            ).fetchone()
        else:
            row = connection.execute(
                "SELECT * FROM readings ORDER BY id DESC LIMIT 1"
            ).fetchone()

    return dict(row) if row else {"message": "No readings received yet"}


@app.get("/api/history")
def reading_history(limit: int = 60, device_id: Optional[str] = None):
    limit = max(1, min(limit, 500))

    with get_connection() as connection:
        if device_id:
            rows = connection.execute("""
                SELECT * FROM (
                    SELECT * FROM readings WHERE device_id = ?
                    ORDER BY id DESC LIMIT ?
                ) ORDER BY id ASC
            """, (device_id, limit)).fetchall()
        else:
            rows = connection.execute("""
                SELECT * FROM (
                    SELECT * FROM readings ORDER BY id DESC LIMIT ?
                ) ORDER BY id ASC
            """, (limit,)).fetchall()

    return [dict(row) for row in rows]


@app.get("/api/devices")
def list_devices():
    """Latest reading of every device, plus how many readings it has sent."""
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT r.*, c.total_readings
            FROM readings r
            JOIN (
                SELECT device_id, MAX(id) AS max_id, COUNT(*) AS total_readings
                FROM readings GROUP BY device_id
            ) c ON r.id = c.max_id
            ORDER BY r.device_id
        """).fetchall()
    return [dict(row) for row in rows]


@app.get("/api/energy")
def energy_since(since: str):
    """
    Energy used per device since a given time (ISO 8601), in Wh.
    Integrates power over time; gaps longer than 120 s are not counted.
    """
    try:
        start = datetime.fromisoformat(since.replace("Z", "+00:00"))
    except ValueError:
        raise HTTPException(status_code=400, detail="'since' must be an ISO 8601 time")
    if start.tzinfo is None:
        start = start.replace(tzinfo=timezone.utc)
    start_iso = start.astimezone(timezone.utc).isoformat()

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT device_id, timestamp, power_w FROM readings
            WHERE timestamp >= ? ORDER BY device_id, id
        """, (start_iso,)).fetchall()

    totals = {}
    prev = {}
    for row in rows:
        device = row["device_id"]
        try:
            t = datetime.fromisoformat(row["timestamp"])
        except ValueError:
            continue
        if device in prev:
            t0, p0 = prev[device]
            dt = (t - t0).total_seconds()
            if 0 < dt <= 120:
                totals[device] = totals.get(device, 0.0) + (p0 + row["power_w"]) / 2 * dt / 3600
        else:
            totals.setdefault(device, 0.0)
        prev[device] = (t, row["power_w"])

    devices = {d: round(v, 4) for d, v in totals.items()}
    return {
        "since": start_iso,
        "devices": devices,
        "total_wh": round(sum(devices.values()), 4),
    }