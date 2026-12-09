#!/usr/bin/env python3
"""Kalshi taker fee and breakeven win rate for a binary contract.

Kalshi's published taker fee on standard markets (multiplier 1) is
    0.07 x contracts x price x (1 - price), price in dollars,
rounded up to your account's balance precision. Kalshi rounds to $0.01 on older accounts and
$0.0001 on accounts opened on the Kalshi app or website. Some markets use other multipliers or
charge maker fees. Always check the fee on Kalshi's order ticket: https://kalshi.com/fee-schedule

    python3 fee.py 0.90            # one contract at 90 cents
    python3 fee.py 0.50 --contracts 10 --precision 0.01
"""
import argparse
import math


def taker_fee(price, contracts=1, multiplier=0.07, precision=0.01):
    raw = multiplier * contracts * price * (1 - price)
    return math.ceil(round(raw / precision, 9)) * precision


def breakeven_after_fee(price, contracts=1, precision=0.01):
    """Win rate needed so that wins pay for losses and fees (taker, held to settlement)."""
    cost = price * contracts + taker_fee(price, contracts, precision=precision)
    return cost / contracts


def main():
    ap = argparse.ArgumentParser(description="Kalshi taker fee and breakeven win rate")
    ap.add_argument("price", type=float, help="contract price in dollars, e.g. 0.90")
    ap.add_argument("--contracts", type=int, default=1)
    ap.add_argument("--precision", type=float, default=0.01, help="0.01 or 0.0001")
    a = ap.parse_args()
    if not 0 < a.price < 1:
        raise SystemExit("price must be between 0 and 1 dollars")
    fee = taker_fee(a.price, a.contracts, precision=a.precision)
    be = breakeven_after_fee(a.price, a.contracts, a.precision)
    print(f"{a.contracts} contract(s) at ${a.price:.2f}: fee ${fee:.4f}, total ${a.price * a.contracts + fee:.4f}")
    print(f"Breakeven win rate: {a.price * 100:.1f}% before fees, {be * 100:.2f}% after fees")


if __name__ == "__main__":
    main()
