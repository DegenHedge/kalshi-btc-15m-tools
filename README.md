# Kalshi BTC 15-minute tools

Free, read-only Python tools for Kalshi's Bitcoin 15-minute Up or Down markets (series `KXBTC15M`).
No Kalshi account or API key needed. Nothing here places a trade.

## Is there a bot for Kalshi's Bitcoin 15-minute markets?

Yes. There are three kinds:

1. **Trading bots** that place orders through Kalshi's API with your own keys.
2. **Chart indicators** that label Bitcoin's short-term trend.
3. **Alert bots** that message you and leave the trade to you.

None of them changes the math. Each contract pays $1 if it wins, so **the price is the win rate you need**: a 90-cent contract has to win 90% of the time just to break even, and Kalshi's fee pushes that higher. In our data, no simple strategy beat the price plus the fee.

This repo does not trade. It gives you three checks to run before you trust any bot, strategy or signal service.

## The tools

Python 3.9+, standard library only.

```
git clone https://github.com/DegenHedge/kalshi-btc-15m-tools
cd kalshi-btc-15m-tools
```

### `live_window.py`: the current window

```
python3 live_window.py           # once
python3 live_window.py --watch   # every 10 seconds
```

Prints the open `KXBTC15M` window, its strike, time left, the Up and Down asks, and the win rate each side needs to break even after Kalshi's taker fee. Data comes from Kalshi's public market data API.

### `fee.py`: Kalshi's taker fee and breakeven

```
python3 fee.py 0.90
python3 fee.py 0.50 --contracts 10 --precision 0.0001
```

Standard markets: `0.07 x contracts x price x (1 - price)`, rounded up to your account's balance precision. Some markets use other multipliers or maker fees. Kalshi's own order ticket is always right: [fee schedule](https://kalshi.com/fee-schedule).

### `check_record.py`: does a track record beat its own prices?

```
python3 check_record.py                         # our public record, as the example
python3 check_record.py their_record.csv --price-col price_cents --won-col won
```

Give it any CSV with one row per call: an entry price in cents and whether it won. It shows win rate (with a 95% range) against breakeven after fees, overall and by price bucket.

Run with no file, it downloads DegenHedge's own BTC alert record, losses included, from [Hugging Face](https://huggingface.co/datasets/DegenHedge/kalshi-btc-15m). That record wins about 91% of the time and is still **below breakeven**, because the average entry is above 91 cents. That is the point: a high win rate means nothing without the price.

## How these markets settle

Kalshi compares two 60-second averages of the CF Benchmarks Bitcoin Real-Time Index (BRTI): the minute before the window opens (the strike) and the minute before it closes. Yes wins if the closing average is at least the strike. Read Kalshi's [contract terms](https://kalshi.com/markets/kxbtc15m) and [API docs](https://docs.kalshi.com/) for the details.

## More

- Every graded DegenHedge alert, wins and losses: [degenhedge.com/results](https://degenhedge.com/results/)
- How alerts are graded: [degenhedge.com/method](https://degenhedge.com/method/)
- Research on these markets: [degenhedge.com/research](https://degenhedge.com/research/)
- Kalshi fees explained: [degenhedge.com/kalshi-fees](https://degenhedge.com/kalshi-fees/)
- Open dataset: [huggingface.co/datasets/DegenHedge/kalshi-btc-15m](https://huggingface.co/datasets/DegenHedge/kalshi-btc-15m)

## Risk

For information only, not financial or betting advice. Any contract can lose its whole stake. Past results do not predict future ones. Must be 18+ or of legal age where you live. If gambling is a problem for you, call 1-800-GAMBLER.

DegenHedge is not affiliated with Kalshi or CF Benchmarks.
