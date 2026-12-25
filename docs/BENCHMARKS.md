# Measured results

Everything below was produced by running the commands shown, on 2026-12-25, with
Python 3.11.9 on Windows 11 (the Docker image uses Python 3.11 too). Nothing is estimated.
Raw output: [`docs/benchmarks/strategy_benchmark.json`](benchmarks/strategy_benchmark.json)
and [`docs/benchmarks/strategy_benchmark.md`](benchmarks/strategy_benchmark.md).

## Repository size (at commit `0797334`, before this branch)

| What | Count | How |
|---|---:|---|
| Python files / lines | 126 / 33,074 | `git ls-files '*.py'` then `wc -l` (physical lines, comments included) |
| of which test code | 9,694 lines | files under `tests/` or `backend/tests/` |
| Python lines outside tests | 23,380 | difference |
| TypeScript / TSX files / lines | 51 / 11,897 | `git ls-files 'frontend/src/*.ts' 'frontend/src/*.tsx'` |
| Registered strategies | 13 (12 rule-based, 1 ML) | `strategy_registry.list(catalog_only=False)` |
| HTTP and WebSocket route decorators in `backend/` | 46 | `git grep -E '^@(router\|app)\.(get\|post\|put\|delete\|patch\|websocket)' -- backend` |
| Commits / contributors | 166 / 5 | `git rev-list --count HEAD`, `git shortlog -sn HEAD` |

## Tests and coverage

```bash
pip install -r backend/requirements.txt httpx pytest-timeout
python -m pytest tests backend/tests --timeout=120 --cov --cov-report=term
```

Result on this branch: `354 passed, 2 skipped, 36 warnings in 79.04s`
(`tests/`: 249 passed; `backend/tests/`: 105 passed, 2 skipped).
The 2 skips are `sentiment_ml` API tests that skip themselves on purpose.

Backend coverage (`.coveragerc`: source `backend/`, test files excluded):
`TOTAL  10357  4191  60%` (statements, missed, covered). Backtest engine
`backend/services/backtrader_engine.py` is at 87%, `backend/routes/backtest_engine.py` at 52%.
Coverage of the strategy modules ranges from 18% (`macd`) to 86% (`moving_average`).

The `--timeout=120` matters: the repo default is 10 s per test, and under coverage
tracing the slowest strategy smoke test (`concordance_regime_synthesis`) exceeds it.

Frontend (`cd frontend`): `npm test -- --runInBand` gives 3 suites, 33 tests, all passing;
`npm run build` succeeds (Vite, about 53 s); `npx tsc --noEmit -p .` exits 0.
Jest's own coverage figure only counts files the 3 suites import, so it is not a project
coverage number and is not quoted here.

## Strategy backtests

```bash
python -m backend.scripts.benchmark_strategies --out-dir docs/benchmarks
```

The script downloads daily adjusted prices from Yahoo Finance with `yfinance` for
AAPL, AMZN, GOOGL, META, MSFT, NVDA, TSLA (1,651 bars each, 2020-06-01 to 2026-12-23),
loads them into a temporary SQLite database built from `db/schema.sql`, and calls
`run_backtest_background`, the same function the API uses. Initial capital is 100,000.
Strategy parameters are the registry defaults; the script fits nothing.
Each strategy trades all 7 tickers as one portfolio.

Costs, two scenarios:

- `repo_default`: what the API applies when a request has no cost parameters.
  Backtrader percentage commission `0.005` (0.5% per order) and no slippage.
- `low_cost`: a sensitivity case chosen for this benchmark, not a repo default.
  Commission 0.1% and slippage 2 bps (`slippage_bps=2`).

Periods: `full` 2022-01-03 to 2026-12-23, `first_half` 2022-01-03 to 2024-06-28,
`second_half` 2024-07-01 to 2026-12-23. Sharpe is computed from the stored daily equity
curve (rf = 0, annualised with sqrt(252)). The Sharpe the Backtrader analyzer stores in the
database is not used: Backtrader's `SharpeRatio` defaults to yearly returns with a 1%
risk-free rate, and the two numbers differ a lot (for `pairs_trading`: -8.01 stored, -0.01 from the curve).

Results with `repo_default` costs (return over full / first half / second half):

| Strategy | Return full / 1st half / 2nd half | Sharpe (full) | Max DD (full) | Trades (full) | Return full, `low_cost` | CPU s (full) |
|---|---|---:|---:|---:|---:|---:|
| charter_execution_model | -12.7% / +7.4% / -13.4% | -0.39 | 22.6% | 172 | -0.6% | 17.1 |
| concordance_regime_synthesis | -67.5% / -25.3% / -49.1% | -1.53 | 69.9% | 1341 | -12.4% | 66.0 |
| cross_sectional_ls | -56.2% / -32.6% / -36.6% | -2.92 | 54.8% | 741 | -23.0% | 1.1 |
| macd | -6.0% / +4.5% / -17.4% | -0.17 | 16.2% | 80 | +3.2% | 1.0 |
| mean_reversion | -1.6% / -0.2% / -1.3% | -0.20 | 5.6% | 129 | +5.2% | 1.5 |
| moving_average | +37.3% / +34.4% / +4.2% | 0.60 | 14.7% | 174 | +52.4% | 1.2 |
| pairs_trading | -0.0% / -0.2% / +0.2% | -0.01 | 0.4% | 14 | +0.5% | 1.3 |
| rl_directional (seed 0) | -56.1% / -33.6% / -29.4% | -6.44 | 55.5% | 2211 | -21.0% | 2.9 |
| rl_portfolio_allocator | +72.5% / +31.4% / +27.9% | 0.52 | 50.0% | 7 | +103.7% | 2.6 |
| strategy_432_donchian | +69.8% / +49.2% / +12.7% | 0.50 | 32.9% | 31 | +112.1% | 2.4 |
| ts_momentum | -33.5% / -13.7% / -23.7% | -2.44 | 32.7% | 1000 | -8.9% | 1.7 |
| volatility_targeting | -10.2% / -3.1% / -7.8% | -0.81 | 11.1% | 905 | -1.7% | 1.2 |
| equal-weight buy and hold, no costs | +112.1% / +57.5% / +44.0% | 0.63 | 49.0% | n/a | n/a | n/a |

`sentiment_ml` is not run: it needs trained models and news predictions that a price-only
database does not have. 72 of 72 runs (12 strategies x 3 periods x 2 cost scenarios) completed.
The other tables (including `low_cost` for every period) are in `docs/benchmarks/`.

Backtest time: 10 of the 12 strategies take 1 to 3 CPU seconds for the full window
(7 tickers, about 1,250 bars each, through the whole API code path including the SQLite
read and write). `charter_execution_model` takes 17 s and `concordance_regime_synthesis`
66 s. The whole 72-run sweep took 389 CPU seconds. Timings move by up to about 1.5x between
runs on the same machine; two earlier runs gave 15.7 s and 63.1 s for those two strategies.

### How to read these numbers

- Most strategies at default parameters lose money net of the repo's default costs.
  3 of 12 are positive over the full window, and 2 of those three
  (`rl_portfolio_allocator`, `strategy_432_donchian`) trade rarely (7 and 31 trades).
  No strategy exceeds equal-weight buy and hold on return in either cost scenario.
  Do not present these as profitable strategies.
- Cost assumptions drive the ranking. The default 0.5% commission per order is very high
  for liquid US stocks; the same strategies look much better at 0.1% plus 2 bps.
  The Backtrader path reads `commission_per_share` (0.005) as a percentage rate while the
  legacy signal engine reads it as dollars per share, so one setting means two different
  costs.
- This is not an out-of-sample test. Parameters were not fitted on this data by this
  script, but the repo has no train/validation split for the rule strategies, the
  authors may have chosen defaults after looking at recent prices, and the two halves
  are only a stability check. The universe is seven mega-cap stocks that are known to
  have done well, so buy and hold is flattered (survivorship and selection bias).
- Orders are placed on a bar's close and filled by Backtrader at the next bar's open
  (no cheat-on-close). I did not audit every strategy for look-ahead beyond that.
- `rl_directional` and `rl_portfolio_allocator` are small tabular or heuristic
  policies written without torch or gym, as their docstrings say. They are not deep
  reinforcement learning. `rl_directional` used an unseeded random generator, so its
  results changed on every run (full-window return -51.9% and -57.6% in two unseeded runs).
  This branch adds a `seed` parameter
  (default -1 keeps the old random behavior); the benchmark uses seed 0 and repeats exactly.
- Yahoo data changes slightly over time (adjustments, late corrections), so a re-run
  later can differ in the last digits. The JSON records a SHA-256 of the rounded close
  series (`242646fd0200fae1d7baa72dea835a27544157b22f4051a88ba57d7385d4ab6a` for the run above).
