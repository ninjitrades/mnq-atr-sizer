# mnq-atr-sizer

Position sizing for Micro E-mini Nasdaq-100 (MNQ) futures from a fixed dollar risk, with a check on whether the stop is too wide for current volatility.

```
contracts = floor(risk_dollars / (stop_points x $2))
```

MNQ moves $2 per index point, per contract. If the stop is wider than 1.5x ATR(14) on the 5-minute chart, the trade is skipped: a stop that wide usually means the setup is too loose for the risk budget. The 1.5x limit can be changed with `--max-stop-atr`.

Research and paper use only. This is a sizing helper, not a signal, and it makes no claim about results.

## Install

No dependencies beyond Python 3.9+.

```bash
git clone https://github.com/ninjitrades/mnq-atr-sizer.git
cd mnq-atr-sizer
```

## Usage

Pass the fixed dollar risk, the stop distance in points, and the 5-minute ATR(14) in points:

```bash
python3 mnq_atr_sizer.py --risk 200 --stop 12 --atr 10
```

```
MNQ position size
  Risk budget:        $200.00
  Stop distance:      12 pts  ($24.00 per contract)
  ATR(14), 5-min:     10 pts
  Stop / ATR:         1.20x  (limit 1.5x)
  Contracts:          8
  Risk if stopped:    $192.00
  Decision:           TAKE - stop is 1.20x ATR, within the 1.5x limit
```

A stop wider than 1.5x ATR is skipped:

```bash
python3 mnq_atr_sizer.py --risk 200 --stop 25 --atr 10
```

```
MNQ position size
  Risk budget:        $200.00
  Stop distance:      25 pts  ($50.00 per contract)
  ATR(14), 5-min:     10 pts
  Stop / ATR:         2.50x  (limit 1.5x)
  Decision:           SKIP - stop is 2.50x ATR, above the 1.5x limit
```

The contract count is always rounded down, so the risk if stopped never exceeds the budget.

## Use it from Python

```python
from mnq_atr_sizer import size_position

r = size_position(risk_dollars=200, stop_points=12, atr_points=10)
print(r.contracts, r.skip)  # 8 False
```

## Tests

```bash
python3 -m pytest -q
```

## License

MIT
