# alpaca-bot

A scalable scaffold for building trading strategies on Alpaca using `alpaca-py`.

Supports US equities, crypto, and (single-leg) options. Strategies implement one `on_bar` method and run unchanged in the backtest engine or the live paper runner.

## Setup

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

pip install -e ".[dev]"
cp .env.example .env        # then edit .env with your paper keys
```

## Run a backtest

```bash
python scripts/run_backtest.py --strategy sma_crossover --symbols SPY --start 2024-01-01 --end 2024-06-01
```

## Run live (paper)

```bash
python scripts/run_paper.py --strategy sma_crossover --once    # single pass
python scripts/run_paper.py --strategy sma_crossover           # scheduled loop
```

## Adding a new strategy

1. Create `src/alpaca_bot/strategies/examples/my_strategy.py` subclassing `Strategy`.
2. Add a config at `configs/strategies/my_strategy.yaml`.
3. Register it in `src/alpaca_bot/strategies/registry.py`.
4. Backtest it, then paper-trade it.

## Layout

See [the plan](../.claude/plans/) or browse `src/alpaca_bot/`.

## Tests

```bash
pytest -q
```
