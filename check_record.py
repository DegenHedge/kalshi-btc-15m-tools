#!/usr/bin/env python3
"""Check a signal service's track record against the breakeven its prices imply.

A high win rate means nothing on its own. If a service's calls cost 91 cents on average, they
have to win 91% of the time just to break even, before fees. This script takes any CSV with one
row per call (an entry price and whether it won) and shows win rate against breakeven, overall
and by price bucket.

With no file, it downloads DegenHedge's own public BTC record from Hugging Face as the example:
https://huggingface.co/datasets/DegenHedge/kalshi-btc-15m

    python3 check_record.py
    python3 check_record.py my_service.csv --price-col price_cents --won-col won
"""
import argparse
import csv
import io
import math
import urllib.request

from fee import taker_fee

DEFAULT = "https://huggingface.co/datasets/DegenHedge/kalshi-btc-15m/resolve/main/signals.csv"


def load(path):
    if path.startswith("http"):
        with urllib.request.urlopen(path, timeout=60) as r:
            return list(csv.DictReader(io.StringIO(r.read().decode("utf-8"))))
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def summarize(label, rows):
    n = len(rows)
    if not n:
        return
    k = sum(w for _, w in rows)
    avg = sum(p for p, _ in rows) / n
    fee = sum(taker_fee(p / 100) * 100 for p, _ in rows) / n
    lo, hi = wilson(k, n)
    if n < 100:
        verdict = "too few calls to tell"
    elif hi * 100 < avg + fee:
        verdict = "below breakeven after fees"
    elif lo * 100 > avg + fee:
        verdict = "above breakeven after fees"
    else:
        verdict = "can't tell from breakeven (range overlaps it)"
    print(f"{label:>10} {n:7} {k / n * 100:7.1f}% ({lo * 100:.1f}-{hi * 100:.1f})  "
          f"{avg:7.1f}c {avg + fee:9.1f}%  {verdict}")


def main():
    ap = argparse.ArgumentParser(description="Win rate vs. breakeven for a list of calls")
    ap.add_argument("csv", nargs="?", default=DEFAULT)
    ap.add_argument("--price-col", default="entry_ask_cents", help="entry price in cents (1-99)")
    ap.add_argument("--won-col", default="won", help="1/0 or true/false")
    a = ap.parse_args()
    rows = []
    for r in load(a.csv):
        try:
            p = float(r[a.price_col])
            w = str(r[a.won_col]).strip().lower() in ("1", "true", "yes", "win", "won")
        except (KeyError, ValueError):
            continue
        if 0 < p < 100:
            rows.append((p, w))
    if not rows:
        raise SystemExit(f"No usable rows. Check --price-col and --won-col ({a.price_col}, {a.won_col}).")
    print(f"{'bucket':>10} {'calls':>7} {'win rate (95% range)':>22} {'avg price':>9} {'breakeven':>9}")
    summarize("all", rows)
    for lo in range(0, 100, 10):
        summarize(f"{lo}-{lo + 9}c", [(p, w) for p, w in rows if lo <= p < lo + 10])
    print("\nBreakeven = average price plus Kalshi's taker fee at whole-cent rounding, per contract.")
    print("A record that wins often can still lose money if the prices are high. Past results do not predict future ones.")


if __name__ == "__main__":
    main()
