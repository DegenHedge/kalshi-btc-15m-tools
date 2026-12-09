#!/usr/bin/env python3
"""Show the current Kalshi Bitcoin 15-minute window (series KXBTC15M).

Read-only. Uses Kalshi's public market data API, which needs no account or API key.
It never places an order.

    python3 live_window.py            # print once
    python3 live_window.py --watch    # refresh every 10 seconds
"""
import argparse
import datetime as dt
import json
import time
import urllib.request

from fee import taker_fee, breakeven_after_fee

API = "https://api.elections.kalshi.com/trade-api/v2/markets?series_ticker=KXBTC15M&status=open&limit=5"


def current_market():
    req = urllib.request.Request(API, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        markets = json.load(r).get("markets", [])
    if not markets:
        return None
    return min(markets, key=lambda m: m["close_time"])


def cents(v):
    return None if v in (None, "") else round(float(v) * 100)


def show(m):
    close = dt.datetime.fromisoformat(m["close_time"].replace("Z", "+00:00"))
    left = int((close - dt.datetime.now(dt.timezone.utc)).total_seconds())
    print(f"{m['ticker']}  closes {close:%H:%M} UTC  ({max(left, 0) // 60}m {max(left, 0) % 60:02d}s left)")
    print(f"Strike (60-second BRTI average before the open): ${m.get('floor_strike')}")
    for side, key in (("UP   (Yes)", "yes_ask_dollars"), ("DOWN (No) ", "no_ask_dollars")):
        ask = cents(m.get(key))
        if ask is None or not 0 < ask < 100:
            print(f"  {side}: no ask")
            continue
        fee = taker_fee(ask / 100, 1)
        print(f"  {side}: ask {ask}c  fee on 1 contract ~{fee * 100:.2f}c  "
              f"needs to win {breakeven_after_fee(ask / 100) * 100:.1f}% of the time to break even")
    print("The ask is the market's price, and the price is the win rate you need. Fees push it higher.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--watch", action="store_true", help="refresh every 10 seconds")
    a = ap.parse_args()
    while True:
        m = current_market()
        print("No open KXBTC15M window right now." if m is None else "")
        if m:
            show(m)
        if not a.watch:
            break
        time.sleep(10)


if __name__ == "__main__":
    main()
