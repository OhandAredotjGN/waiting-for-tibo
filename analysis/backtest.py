"""Reproduce the paper's rolling forecasts and historical pacing replay."""

import csv
import itertools
import json
from datetime import datetime, timedelta
from math import erfc, log, sqrt
from pathlib import Path
from statistics import mean, median, pstdev
from zoneinfo import ZoneInfo

DATA = Path(__file__).resolve().parents[1] / "data"
PT = ZoneInfo("America/Los_Angeles")
MARCH = datetime(2026, 3, 1, tzinfo=PT)
START = datetime(2026, 7, 2, tzinfo=PT)
days = [START + timedelta(days=i) for i in range(169)]


def parse(value):
    return datetime.fromisoformat(value).astimezone(PT)


def load():
    with (DATA / "announcements.csv").open() as f:
        posts = list(csv.DictReader(f))
    snapshot = json.loads((DATA / "nextreset.json").read_text())["events"]
    grok = [parse(r["posted_at"]) for r in posts if r["kind"] in ("automatic", "both")]
    nxt = [
        parse(r["confirmedAt"])
        for r in snapshot
        if r["lifecycle"] == "confirmed"
        and r["verificationStatus"] == "primary_verified"
        and r["resetType"] == "automatic_global"
    ]
    return [
        sorted(t for t in series if MARCH <= t < days[-1]) for series in (grok, nxt)
    ]


def intervals(events):
    # Forecast in elapsed time, including the 25-hour day in November.
    return [
        (b.timestamp() - a.timestamp()) / 86400 for a, b in itertools.pairwise(events)
    ]


def fit(g):
    logs = list(map(log, g))
    return mean(logs), pstdev(logs)


def prob(mu, sigma, age, horizon):
    """P(D <= age + horizon | D > age) under the completed-gap lognormal fit."""

    def survival(x):
        return erfc((log(x) - mu) / (sqrt(2) * sigma)) / 2 if x else 1

    return 1 - survival(age + horizon) / survival(age)


def median_wait(params, age):
    lo, hi = 0, 1
    while prob(*params, age, hi) < 0.5:
        hi *= 2
    for _ in range(60):
        mid = (lo + hi) / 2
        if prob(*params, age, mid) < 0.5:
            lo = mid
        else:
            hi = mid
    return hi


def hit(events):
    return {t.date() for t in events if START <= t < days[-1]}


def forecast(events, a, b):
    history = [t for t in events if MARCH <= t < a]
    age = (a.timestamp() - history[-1].timestamp()) / 86400
    horizon = (b.timestamp() - a.timestamp()) / 86400
    n = (a.date() - MARCH.date()).days
    pooled = (len({t.date() for t in history}) + 1) / (n + 2)
    return pooled, prob(*fit(intervals(history)), age, horizon)


def evaluate(events):
    observed = hit(events)
    rows = []
    for a, b in itertools.pairwise(days[84:]):
        pooled, fitted = forecast(events, a, b)
        rows.append((a.date(), int(a.date() in observed), pooled, fitted))
    return rows


def brier(rows):
    return tuple(mean((row[i] - row[1]) ** 2 for row in rows) for i in (2, 3))


def replay(events, pace):
    """Weekly (allowances consumed, days blocked), using local wall-clock days."""
    for a, b in zip(days[::7], days[7::7]):
        ts = [a] + [t for t in events if a < t < b] + [b]
        lengths = [(v - u).total_seconds() / 86400 for u, v in itertools.pairwise(ts)]
        yield (
            sum(min(1, h / pace) for h in lengths),
            sum(max(0, h - pace) for h in lengths),
        )


def summary(events, pace):
    used, lost = zip(*replay(events, pace))
    return mean(used), mean(lost), sum(t > 0 for t in lost)


hard, nxt = load()
gaps = intervals(hard)

if __name__ == "__main__":
    out = Path("build")
    out.mkdir(exist_ok=True)
    print(
        "March onward:",
        len(hard),
        "resets,",
        len(gaps),
        "gaps. Median days:",
        median(gaps),
    )
    print("Lognormal mu, sigma:", fit(gaps))
    for age in (5.92, 6):
        print(
            "Age",
            age,
            "additional median days",
            median_wait(fit(gaps), age),
            "P(1,3,7 days)",
            [prob(*fit(gaps), age, k) for k in (1, 3, 7)],
        )
    tail = [d - 6 for d in gaps if d > 6]
    print(
        "Observed past day six:",
        len(tail),
        "median additional days",
        median(tail),
        "within 24h",
        sum(t <= 1 for t in tail),
    )
    print("Shared positive dates:", len(hit(hard) & hit(nxt)))
    for name, ev in [("Grok", hard), ("NextReset", nxt)]:
        rows = evaluate(ev)
        print(
            name,
            len(hit(ev)),
            "hit days,",
            sum(row[1] for row in rows),
            "test hits. Brier (pooled, lognormal):",
            brier(rows),
        )
        with (out / (name + ".csv")).open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["date_pt", "observed", "pooled", "lognormal"])
            writer.writerows(rows)
        print("Pace, mean usage, mean days blocked, weeks hitting cap")
        for pace in range(3, 8):
            print(pace, *summary(ev, pace))
