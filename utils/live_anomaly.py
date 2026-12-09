# utils/live_anomaly.py — per-device anomaly detection on live readings
#
# Isolation Forest learns what "normal" looks like from the older readings of
# each device, then scores the newest ones. If scikit-learn cannot be loaded
# (missing, or blocked by Windows), a simple robust statistical check on power
# is used instead, so the dashboard never crashes.
#
# Two practical rules for real hardware:
#   * A device drawing almost no power is "Off", not an anomaly. Switching the
#     fan off should not raise an alarm. Off readings are left out of the model.
#   * Readings that are already far from normal are dropped from the baseline
#     before training, so a fault that lasts a while is not learned as "normal".

import numpy as np

try:
    from sklearn.ensemble import IsolationForest
    from sklearn.preprocessing import StandardScaler
    SKLEARN_OK = True
except Exception:
    SKLEARN_OK = False

MIN_READINGS = 30          # "on" readings needed before judging anything
BASELINE_FRACTION = 0.7    # oldest 70 % = "normal" reference, newest 30 % = scored
MARGIN = 0.02              # how far below the worst normal score counts as anomalous
RANGE_Z = 4                # power/current this many "spreads" from normal = anomaly
RECENT_WINDOW = 3          # device shows "anomaly" if any of the last 3 are flagged
OFF_POWER_W = 1.0          # below this the device is treated as switched off


def _features(rows):
    return np.array(
        [[r["power_w"], r["current_a"], r["voltage_v"]] for r in rows], dtype=float
    )


def _robust_z(values, base):
    """How many 'normal spreads' each value is from the baseline median.
    Spread = MAD, but never less than 5 % of the median (avoids false alarms
    on very steady signals)."""
    med = float(np.median(base))
    mad = float(np.median(np.abs(base - med))) * 1.4826
    scale = max(mad, 0.05 * abs(med), 1e-6)
    return np.abs(values - med) / scale


def analyze(rows: list[dict]) -> dict:
    """
    rows: readings of ONE device, oldest first.
    Returns {"status", "flags", "scores", "n", "needed", "method", "baseline_power_w"};
    flags/scores line up with rows. status is "learning", "normal", "anomaly" or "off".
    """
    n = len(rows)
    result = {
        "n": n, "needed": MIN_READINGS, "status": "learning",
        "flags": [False] * n, "scores": [None] * n, "method": None,
        "baseline_power_w": None, "threshold": None, "scored_from": None,
        "baseline_size": 0, "features": ["power_w", "current_a", "voltage_v"],
    }
    if n == 0:
        return result

    X_all = _features(rows)
    on_idx = np.flatnonzero(X_all[:, 0] >= OFF_POWER_W)
    latest_off = X_all[-1, 0] < OFF_POWER_W
    result["n"] = len(on_idx)

    if len(on_idx) < MIN_READINGS:
        result["status"] = "off" if latest_off else "learning"
        return result

    X = X_all[on_idx]
    m = len(X)
    split = min(max(20, int(m * BASELINE_FRACTION)), m - 1)

    # Clean the baseline: drop readings that are already far from the median.
    base = X[:split]
    z_base = np.maximum(_robust_z(base[:, 0], base[:, 0]), _robust_z(base[:, 1], base[:, 1]))
    clean = base[z_base <= RANGE_Z]
    if len(clean) < 10:              # too little left: fall back to the raw baseline
        clean = base
    result["baseline_power_w"] = float(np.median(clean[:, 0]))
    result["baseline_size"] = int(len(clean))
    result["scored_from"] = int(on_idx[split])   # first row index that is judged

    z = np.maximum(_robust_z(X[:, 0], clean[:, 0]), _robust_z(X[:, 1], clean[:, 1]))
    flags_on = np.zeros(m, dtype=bool)
    scores_on = np.zeros(m)

    if SKLEARN_OK:
        scaler = StandardScaler().fit(clean)
        model = IsolationForest(n_estimators=100, random_state=42)
        model.fit(scaler.transform(clean))
        raw = model.decision_function(scaler.transform(X))
        threshold = float(model.decision_function(scaler.transform(clean)).min()) - MARGIN
        # Isolation Forest cannot tell "far outside the training range" from
        # "slightly outside" (trees only split inside the range it saw), so a
        # big spike can score like an ordinary extreme. The range check on
        # power and current catches those.
        scores_on = raw
        result["threshold"] = threshold
        flags_on = (np.arange(m) >= split) & ((raw < threshold) | (z > RANGE_Z))
        result["method"] = "Isolation Forest + range check"
    else:
        scores_on = -z
        flags_on = (np.arange(m) >= split) & (z > RANGE_Z)
        result["method"] = "Statistical (scikit-learn unavailable)"

    flags = [False] * n
    scores = [None] * n
    for k, i in enumerate(on_idx):
        flags[i] = bool(flags_on[k])
        scores[i] = float(scores_on[k])

    result["flags"] = flags
    result["scores"] = scores
    if latest_off:
        result["status"] = "off"
    else:
        result["status"] = "anomaly" if any(flags[-RECENT_WINDOW:]) else "normal"
    return result