"""
Evaluates the live anomaly detector (utils/live_anomaly.py) on labelled test streams.

  python evaluate_model.py            # simulated bulb streams (no hardware needed)

How it works
  * Each scenario is a stream of bulb readings (every 2 s) with faults injected at
    known positions, so every reading has a true label (fault / normal).
  * Readings are fed one at a time, exactly like the live system: for each new
    reading the detector sees the last 300 readings, and we record whether it
    flags the NEWEST reading. That is the real-time decision the dashboard shows.
  * Readings in the learning phase (before 30 readings) are not scored.

Metrics
  * Reading level: TP, FP, FN, TN, precision, recall, F1, false-positive rate.
  * Event level: share of fault events caught, and delay to the first flag.
  * Inference time per reading.

The detector code is NOT modified by this script. Simulated results show the
method works as designed; real performance must be re-measured on recorded
sensor data once the hardware is calibrated.
"""
import argparse
import csv
import random
import time
from pathlib import Path

from utils.live_anomaly import MIN_READINGS, analyze

WINDOW = 300          # readings the live system analyses (utils/live_summary.HISTORY_LIMIT)
INTERVAL_S = 2        # ESP32 publish interval

BULB_V, BULB_V_SD = 230.0, 1.5
BULB_A = 0.26                       # 60 W incandescent bulb


def make_stream(n, current_sd, faults, seed):
    """faults: list of (start, length, magnitude) e.g. (120, 4, 0.65) = +65 % current."""
    rng = random.Random(seed)
    label = [False] * n
    factor = [1.0] * n
    for start, length, mag in faults:
        for i in range(start, min(start + length, n)):
            label[i] = True
            factor[i] = 1.0 + mag
    rows = []
    for i in range(n):
        v = rng.gauss(BULB_V, BULB_V_SD)
        a = max(0.0, rng.gauss(BULB_A * factor[i], current_sd))
        rows.append({"voltage_v": v, "current_a": a, "power_w": v * a})
    return rows, label


def run(rows, label):
    flags, times = [], []
    for i in range(len(rows)):
        window = rows[max(0, i + 1 - WINDOW): i + 1]
        t = time.perf_counter()
        a = analyze(window)
        times.append(time.perf_counter() - t)
        scored = a["scored_from"] is not None and i >= MIN_READINGS
        flags.append(bool(a["flags"][-1]) if scored else None)
    return flags, times


def score(label, flags, faults):
    tp = fp = fn = tn = 0
    for y, f in zip(label, flags):
        if f is None:
            continue
        if y and f: tp += 1
        elif y and not f: fn += 1
        elif not y and f: fp += 1
        else: tn += 1
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    fpr = fp / (fp + tn) if fp + tn else 0.0

    caught, delays, scored_events = 0, [], 0
    for start, length, _ in faults:
        idx = [i for i in range(start, start + length) if flags[i] is not None]
        if not idx:
            continue
        scored_events += 1
        hit = [i for i in idx if flags[i]]
        if hit:
            caught += 1
            delays.append((hit[0] - start) * INTERVAL_S)
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, precision=precision, recall=recall, f1=f1,
                fpr=fpr, events=scored_events, caught=caught,
                delay=(sum(delays) / len(delays)) if delays else None)


def fmt(value, denominator):
    """'—' when the metric is undefined (e.g. no faults in the scenario)."""
    return f"{value:.2f}" if denominator else "—"


def scenarios():
    # 5 short faults (4 readings = 8 s) + 1 long fault (20 readings = 40 s) per stream
    def standard(mag):
        return [(80, 4, mag), (130, 4, mag), (180, 20, mag), (250, 4, mag),
                (310, 4, mag), (360, 4, mag)]
    return [
        ("Clean sensor (5A-class), fault +65 % (60 W -> 100 W)", 0.010, standard(0.65)),
        ("Clean sensor (5A-class), fault +30 %",                 0.010, standard(0.30)),
        ("Noisy sensor (30A-class), fault +65 %",                0.040, standard(0.65)),
        ("Noisy sensor (30A-class), fault +30 %",                0.040, standard(0.30)),
        ("Normal only (no faults) - false alarms",               0.010, []),
        ("Fault during learning (readings 10-13), then normal",  0.010, [(10, 4, 0.65)]),
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=400, help="readings per scenario")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--out", default="outputs/evaluation_results.csv")
    args = parser.parse_args()

    results, all_times = [], []
    for k, (name, sd, faults) in enumerate(scenarios()):
        rows, label = make_stream(args.n, sd, faults, args.seed + k)
        flags, times = run(rows, label)
        all_times += times
        r = score(label, flags, faults)
        r.update(scenario=name, current_sd=sd, readings=args.n,
                 scored=sum(f is not None for f in flags))
        results.append(r)
        print(f"done: {name}")

    print("\n| Scenario | Scored | TP | FP | FN | TN | Precision | Recall | F1 | FP rate | Events caught | Avg delay |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in results:
        ev = f"{r['caught']}/{r['events']}" if r["events"] else "—"
        dl = f"{r['delay']:.0f} s" if r["delay"] is not None else "—"
        print(f"| {r['scenario']} | {r['scored']} | {r['tp']} | {r['fp']} | {r['fn']} | {r['tn']} | "
              f"{fmt(r['precision'], r['tp'] + r['fp'])} | {fmt(r['recall'], r['tp'] + r['fn'])} | "
              f"{fmt(r['f1'], r['tp'] + r['fn'])} | {r['fpr'] * 100:.1f} % | {ev} | {dl} |")
    ms = sorted(t * 1000 for t in all_times)
    print(f"\nInference time per reading (window up to {WINDOW}): mean {sum(ms) / len(ms):.0f} ms, "
          f"95th percentile {ms[int(len(ms) * 0.95)]:.0f} ms (publish interval {INTERVAL_S} s)")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        w.writeheader()
        w.writerows(results)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()