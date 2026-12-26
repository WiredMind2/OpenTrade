# Measured results

Everything below was produced by running the commands shown, with Python 3.11.9 on
Windows 11 (the Docker image uses Python 3.11 too). Nothing is estimated. Backend tests,
coverage and strategy backtests were measured on 2026-12-26; repository size and frontend
on 2026-12-25.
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

Result on this branch: `361 passed, 2 skipped, 35 warnings in 239.67s`
(`tests/`: 249 passed; `backend/tests/`: 112 passed, 2 skipped).
The 2 skips are `sentiment_ml` API tests that skip themselves on purpose.

Backend coverage (`.coveragerc`: source `backend/`, test files excluded):
`TOTAL  10570  4329  59%` (statements, missed, covered). The total includes the benchmark
script (198 statements, 27% covered), which a test now imports. Backtest engine
`backend/services/backtrader_engine.py` is at 87%, `backend/routes/backtest_engine.py` at 52%.
Coverage of the strategy modules ranges from 19% (`macd`) to 86% (`moving_average`).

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
This run read the prices downloaded on 2026-12-25 (`--db`) instead of downloading them again.

Costs, two scenarios:

- `repo_default`: what the API applies when a request has no cost parameters.
  Backtrader percentage commission `0.005` (0.5% per order) and no slippage.
- `low_cost`: a sensitivity case chosen for this benchmark, not a repo default.
  Commission 0.1% (`commission_rate=0.001`) and slippage 2 bps (`slippage_bps=2`).

`build_run_config` in `backend/services/backtrader_engine.py` reads `commission_rate` first
and falls back to `commission_per_share` (0.005) only when it is absent. It uses either one
as a percentage rate. So `repo_default` pays 0.5% per order and `low_cost` really pays 0.1%.

Periods: `full` 2022-01-03 to 2026-12-23, `first_half` 2022-01-03 to 2024-06-28,
`second_half` 2024-07-01 to 2026-12-23.

Return, Sharpe and max drawdown all come from the stored daily equity curve, cut to the
period. The return runs from the first session's close to the last session's close, like the
buy-and-hold line. The engine's own total return is not used: the engine loads price history
before the period, and most strategies already trade on it. That figure stays in the JSON as
`total_return_with_warmup`. The largest gap over the full window is `strategy_432_donchian`
(+69.8% with warmup, +61.0% inside the period). A strategy can therefore enter the period
with open positions, and the trade counts below include trades made during warmup.

Sharpe uses rf = 0 and is annualised with sqrt(252). The Sharpe the Backtrader analyzer
stores in the database is not used: Backtrader's `SharpeRatio` defaults to yearly returns
with a 1% risk-free rate, and the two numbers differ a lot (for `pairs_trading`: -8.01
stored, -0.01 from the curve).

### Warmup fix

The engine used to load about 90 calendar days of prices before the period. `macd` needs 200
bars, `charter_execution_model` 205 and `concordance_regime_synthesis` 125, so they could not
trade in the first months of a backtest: `macd` recorded 1,112 of the 1,249 sessions. Each of
these strategies now declares its need with `warmup_bars`, and the engine loads enough history
for it. All 12 strategies now record 1,249 sessions over the full window. The three fixed
strategies do worse than in the first version of this page (default costs, full window):
`macd` -6.0% to -14.4%, `charter_execution_model` -12.7% to -19.4%,
`concordance_regime_synthesis` -67.5% to -74.2%.

Results with `repo_default` costs (return over full / first half / second half):

| Strategy | Return full / 1st half / 2nd half | Sharpe (full) | Max DD (full) | Trades (full) | Return full, `low_cost` | CPU s (full) |
|---|---|---:|---:|---:|---:|---:|
| charter_execution_model | -19.4% / -1.0% / -19.5% | -0.55 | 22.5% | 196 | -6.7% | 39.7 |
| concordance_regime_synthesis | -74.2% / -41.1% / -55.4% | -1.78 | 74.3% | 1443 | -26.1% | 143.5 |
| cross_sectional_ls | -54.7% / -30.3% / -35.3% | -2.92 | 54.8% | 741 | -22.0% | 3.5 |
| macd | -14.4% / -4.9% / -9.2% | -0.42 | 16.2% | 92 | -5.6% | 3.2 |
| mean_reversion | -3.2% / -1.9% / -1.3% | -0.20 | 5.6% | 129 | +3.2% | 2.7 |
| moving_average | +37.3% / +34.4% / +1.9% | 0.60 | 14.7% | 174 | +52.3% | 2.4 |
| pairs_trading | -0.0% / -0.2% / +0.2% | -0.01 | 0.4% | 14 | +0.5% | 2.6 |
| rl_directional (seed 0) | -55.5% / -32.6% / -28.7% | -6.44 | 55.5% | 2211 | -20.7% | 5.7 |
| rl_portfolio_allocator | +72.5% / +31.4% / +27.9% | 0.52 | 50.0% | 7 | +103.7% | 6.4 |
| strategy_432_donchian | +61.0% / +41.5% / +13.1% | 0.50 | 32.9% | 31 | +99.8% | 5.4 |
| ts_momentum | -32.6% / -12.5% / -23.3% | -2.44 | 32.7% | 1000 | -8.7% | 3.8 |
| volatility_targeting | -9.3% / -2.1% / -7.7% | -0.81 | 11.1% | 905 | -1.3% | 3.2 |
| equal-weight buy and hold, no costs | +112.1% / +57.5% / +44.0% | 0.63 | 49.0% | n/a | n/a | n/a |

`sentiment_ml` is not run: it needs trained models and news predictions that a price-only
database does not have. 72 of 72 runs (12 strategies x 3 periods x 2 cost scenarios) completed.
The other tables (including `low_cost` for every period) are in `docs/benchmarks/`.

Backtest time in this run: 10 of the 12 strategies take 2 to 6 CPU seconds for the full
window (7 tickers, about 1,250 bars each, through the whole API code path including the SQLite
read and write). `charter_execution_model` takes 40 s and `concordance_regime_synthesis`
143 s. The whole 72-run sweep took 889 CPU seconds. Timings depend heavily on the state of the
machine: the same code ran the `charter_execution_model` full window in 17.3 s earlier the
same day, and the 2026-12-25 sweep took 389 CPU seconds. Treat them as orders of magnitude.

### How to read these numbers

- Most strategies at default parameters lose money net of the repo's default costs.
  3 of 12 are positive over the full window (5 of 12 with `low_cost`), and 2 of those three
  (`rl_portfolio_allocator`, `strategy_432_donchian`) trade rarely (7 and 31 trades).
  No strategy exceeds equal-weight buy and hold on return, in any of the three periods or
  either cost scenario. On full-window Sharpe none does at default costs; with `low_cost`,
  `moving_average` (0.78) and `strategy_432_donchian` (0.67) are above buy and hold (0.63).
  Do not present these as profitable strategies.
- Cost assumptions change the size of the results much more than their order. The default
  0.5% commission per order is very high for liquid US stocks. At 0.1% plus 2 bps every
  strategy does better (`concordance_regime_synthesis` goes from -74.2% to -26.1%), but the
  full-window ranking only swaps two neighbouring pairs.
- The legacy signal engine reads `commission_per_share` as dollars per share, while the
  Backtrader path uses it as a percentage rate when `commission_rate` is absent. That one
  setting therefore means two different costs.
- `strategy_432_donchian` has a 200-bar EMA filter but does not declare it as warmup. It is
  not blocked: it shortens the EMA to the history available, so its first months use a
  shorter filter than configured. This branch does not change that.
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
  results changed on every run (full-window engine return -51.9% and -57.6% in two unseeded runs).
  This branch adds a `seed` parameter
  (default -1; any negative value keeps the old random behavior); the benchmark uses seed 0 and repeats exactly.
- Yahoo data changes slightly over time (adjustments, late corrections), so a re-run
  later can differ in the last digits. The JSON records a SHA-256 of the rounded close
  series (`242646fd0200fae1d7baa72dea835a27544157b22f4051a88ba57d7385d4ab6a` for the run above).
