"""
Benchmark every registered strategy through the real backtest code path.

Downloads daily prices for a fixed universe with yfinance (or reads the prices in --db),
copies them into a throwaway SQLite database, then calls ``run_backtest_background`` (the
function the API runs) once per strategy x period x cost scenario. Writes a JSON file and a
Markdown table. The --db file never receives benchmark runs.

Usage (from the repository root):
  python -m backend.scripts.benchmark_strategies --out-dir docs/benchmarks

Notes on what the numbers mean are in docs/BENCHMARKS.md. Strategy parameters are the
registry defaults; nothing is fitted on the benchmark data by this script.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import logging
import math
import os
import sqlite3
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DEFAULT_TICKERS = ["AAPL", "AMZN", "GOOGL", "META", "MSFT", "NVDA", "TSLA"]
DATA_START = "2020-06-01"  # extra history so indicators can warm up before the first window
DATA_END = "2026-12-24"  # exclusive end passed to yfinance (last bar used is 2026-12-23)

PERIODS = {
    "full": ("2022-01-03", "2026-12-23"),
    "first_half": ("2022-01-03", "2024-06-28"),
    "second_half": ("2024-07-01", "2026-12-23"),
}

# "repo_default" = what the API does when a request carries no cost parameters:
# Backtrader percentage commission 0.005 (0.5% per order) and zero slippage.
# "low_cost" is a sensitivity case chosen for this benchmark, not a repo default.
COST_SCENARIOS = {
    "repo_default": {},
    "low_cost": {"commission_rate": 0.001, "slippage_bps": 2.0},
}

INITIAL_CAPITAL = 100_000.0
MAX_TICKERS = 10  # run_backtest_background trades at most the first 10 tickers
SKIP_STRATEGIES = {
    # Needs trained models and ingested news predictions that a price-only database lacks.
    "sentiment_ml": "requires trained models and news predictions (no price-only run possible)",
}


def download_prices(tickers: List[str]) -> pd.DataFrame:
    import yfinance as yf

    frames = []
    for ticker in tickers:
        df = yf.download(
            ticker, start=DATA_START, end=DATA_END, progress=False, auto_adjust=True
        )
        if df is None or df.empty:
            raise RuntimeError(f"No data returned for {ticker}")
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df = df.reset_index().rename(
            columns={
                "Date": "date",
                "Open": "open",
                "High": "high",
                "Low": "low",
                "Close": "close",
                "Volume": "volume",
            }
        )
        df["ticker"] = ticker
        df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
        frames.append(df[["ticker", "date", "open", "high", "low", "close", "volume"]])
    return pd.concat(frames, ignore_index=True)


def build_database(db_path: str, prices: pd.DataFrame) -> None:
    """Write schema and prices to a side file, then move it into place once complete."""
    from backend.db.variant_schema import ensure_variant_schema

    partial = f"{db_path}.partial-{os.getpid()}"
    Path(partial).unlink(missing_ok=True)
    conn = sqlite3.connect(partial)
    try:
        conn.executescript((ROOT / "db" / "schema.sql").read_text(encoding="utf-8"))
        ensure_variant_schema(conn)
        for ticker in sorted(prices["ticker"].unique()):
            conn.execute("INSERT OR IGNORE INTO tickers (ticker) VALUES (?)", (ticker,))
        conn.executemany(
            "INSERT OR REPLACE INTO price_daily (ticker, date, open, high, low, close, adjusted_close, volume) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (r.ticker, r.date, r.open, r.high, r.low, r.close, r.close, int(r.volume))
                for r in prices.itertuples(index=False)
            ],
        )
        conn.commit()
    finally:
        conn.close()
    os.replace(partial, db_path)


def copy_database(source: str, target: str) -> None:
    src, dst = sqlite3.connect(source), sqlite3.connect(target)
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()


def dataset_fingerprint(db_path: str) -> Dict[str, Any]:
    conn = sqlite3.connect(db_path)
    try:
        rows = conn.execute(
            "SELECT ticker, date, ROUND(close, 2) FROM price_daily ORDER BY ticker, date"
        ).fetchall()
        per_ticker = conn.execute(
            "SELECT ticker, COUNT(*), MIN(date), MAX(date) FROM price_daily GROUP BY ticker ORDER BY ticker"
        ).fetchall()
    finally:
        conn.close()
    digest = hashlib.sha256(json.dumps(rows).encode("utf-8")).hexdigest()
    return {
        "sha256_of_close_series": digest,
        "tickers": {t: {"bars": n, "first": a, "last": b} for t, n, a, b in per_ticker},
    }


def curve_metrics(curve: List[Dict[str, Any]], start_iso: str) -> Dict[str, float]:
    """Return, daily Sharpe (rf = 0, sqrt(252)) and max drawdown inside the period.

    The engine also trades on warmup bars before the period, so its own total return is
    not the period return. Measured from the first session's close to the last one's,
    like ``buy_and_hold``.
    """
    points = [(p["date"], float(p["value"])) for p in curve if str(p["date"])[:10] >= start_iso]
    if len(points) < 3:
        return {"total_return": 0.0, "sharpe_daily": 0.0, "max_drawdown": 0.0, "bars": len(points)}
    values = np.array([v for _, v in points], dtype=float)
    rets = np.diff(values) / np.maximum(values[:-1], 1e-9)
    sd = float(np.std(rets, ddof=1))
    sharpe = float(np.mean(rets) / sd * math.sqrt(252)) if sd > 0 else 0.0
    peak = np.maximum.accumulate(values)
    max_dd = float(np.max((peak - values) / np.maximum(peak, 1e-9)))
    return {
        "total_return": float(values[-1] / values[0] - 1.0),
        "sharpe_daily": sharpe,
        "max_drawdown": max_dd,
        "bars": len(points),
    }


def buy_and_hold(db_path: str, start: str, end: str) -> Dict[str, float]:
    """Equal-weight buy-and-hold of the universe, no costs, close-to-close."""
    conn = sqlite3.connect(db_path)
    try:
        df = pd.read_sql_query(
            "SELECT ticker, date, close FROM price_daily WHERE date >= ? AND date <= ?",
            conn,
            params=(start, end),
        )
    finally:
        conn.close()
    wide = df.pivot(index="date", columns="ticker", values="close").dropna().sort_index()
    norm = wide / wide.iloc[0]
    values = norm.mean(axis=1).to_numpy() * INITIAL_CAPITAL
    rets = np.diff(values) / values[:-1]
    peak = np.maximum.accumulate(values)
    return {
        "total_return": float(values[-1] / values[0] - 1.0),
        "sharpe_daily": float(np.mean(rets) / np.std(rets, ddof=1) * math.sqrt(252)),
        "max_drawdown": float(np.max((peak - values) / peak)),
    }


def strategy_params(strategy: Any) -> Dict[str, Any]:
    schema = getattr(strategy, "parameters_schema", None) or {}
    params = {
        key: meta["default"]
        for key, meta in schema.items()
        if isinstance(meta, dict) and "default" in meta
    }
    params["ticker"] = "AAPL"
    if strategy.name == "pairs_trading":
        params["pair_ticker"] = "MSFT"
    if "seed" in schema:
        params["seed"] = 0  # rl_directional is stochastic; fix the seed so runs repeat
    return params


async def run_one(
    strategy_name: str,
    db_path: str,
    start: str,
    end: str,
    costs: Dict[str, Any],
    app_state: Dict[str, Any],
) -> Dict[str, Any]:
    from backend.routes.backtest_engine import run_backtest_background

    strategy = app_state["strategy_registry"].get(strategy_name)
    params = {**strategy_params(strategy), **costs}
    backtest_id = f"bench_{strategy_name}_{start}_{end}_{len(costs)}_{time.time_ns()}"
    t0 = time.perf_counter()
    c0 = time.process_time()
    await run_backtest_background(
        backtest_id=backtest_id,
        strategy_name=strategy_name,
        start_date=datetime.fromisoformat(start),
        end_date=datetime.fromisoformat(end),
        initial_capital=INITIAL_CAPITAL,
        parameters=params,
        app_state=app_state,
    )
    wall = time.perf_counter() - t0
    cpu = time.process_time() - c0

    conn = sqlite3.connect(db_path)
    try:
        row = conn.execute(
            "SELECT final_value, total_return, annualized_return, sharpe_ratio, max_drawdown, "
            "win_rate, total_trades, volatility, equity_curve, metrics "
            "FROM backtest_runs WHERE client_backtest_id = ?",
            (backtest_id,),
        ).fetchone()
    finally:
        conn.close()
    metrics = json.loads(row[9]) if row and row[9] else {}
    if not row or metrics.get("status") != "completed":
        return {
            "status": "failed",
            "error": metrics.get("error", "no row"),
            "wall_seconds": wall,
            "cpu_seconds": cpu,
        }
    curve = json.loads(row[8]) if row[8] else []
    own = curve_metrics(curve, start)
    return {
        "status": "completed",
        "wall_seconds": round(wall, 3),
        "cpu_seconds": round(cpu, 3),
        "total_return": own["total_return"],
        "total_return_with_warmup": row[1],
        "annualized_return": row[2],
        "sharpe_repo": row[3],
        "sharpe_daily": own["sharpe_daily"],
        "max_drawdown_repo": row[4],
        "max_drawdown_curve": own["max_drawdown"],
        "win_rate": row[5],
        "total_trades": row[6],
        "volatility": row[7],
        "curve_bars": own["bars"],
    }


def select(requested: Optional[str], known: Dict[str, Any], label: str) -> Dict[str, Any]:
    """Keep the comma-separated names in ``requested`` (all when empty); reject unknown ones."""
    names = [n.strip() for n in requested.split(",") if n.strip()] if requested else list(known)
    unknown = [n for n in names if n not in known]
    if unknown:
        raise SystemExit(f"Unknown {label}: {', '.join(unknown)}. Expected: {', '.join(known)}")
    return {n: known[n] for n in names}


async def run_all(
    args: argparse.Namespace, db_path: str, periods: Dict[str, Any], scenarios: Dict[str, Any]
) -> Dict[str, Any]:
    from backend.main import app_state
    from backend.strategies import strategy_registry

    app_state["database_path"] = db_path
    app_state["strategy_registry"] = strategy_registry
    names = sorted(s["name"] for s in strategy_registry.list(catalog_only=False))
    selected = args.strategies.split(",") if args.strategies else names

    results: Dict[str, Any] = {}
    for name in selected:
        if name in SKIP_STRATEGIES:
            results[name] = {"skipped": SKIP_STRATEGIES[name]}
            continue
        results[name] = {}
        for scenario, costs in scenarios.items():
            results[name][scenario] = {}
            for period, (start, end) in periods.items():
                res = await run_one(name, db_path, start, end, costs, app_state)
                results[name][scenario][period] = res
                print(
                    f"{name:30s} {scenario:12s} {period:12s} {res['status']:9s} "
                    f"cpu={res['cpu_seconds']:.1f}s wall={res['wall_seconds']:.1f}s "
                    f"ret={res.get('total_return', float('nan')):+.3f}",
                    flush=True,
                )

    benchmarks = {p: buy_and_hold(db_path, s, e) for p, (s, e) in periods.items()}
    return {"strategies": results, "buy_and_hold_equal_weight": benchmarks, "registered": names}


def markdown_table(payload: Dict[str, Any], scenario: str) -> str:
    lines = [
        "| Strategy | Period | Return | Sharpe (daily, rf=0) | Max DD | Trades | CPU (s) | Wall (s) |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, by_scn in sorted(payload["strategies"].items()):
        if "skipped" in by_scn:
            lines.append(f"| {name} | skipped: {by_scn['skipped']} | | | | | | |")
            continue
        for period, r in by_scn.get(scenario, {}).items():
            if r["status"] != "completed":
                lines.append(f"| {name} | {period} | failed: {r['error'][:60]} | | | | {r['cpu_seconds']:.1f} | {r['wall_seconds']:.1f} |")
                continue
            lines.append(
                f"| {name} | {period} | {r['total_return']*100:+.1f}% | {r['sharpe_daily']:.2f} | "
                f"{r['max_drawdown_curve']*100:.1f}% | {r['total_trades']} | {r['cpu_seconds']:.1f} | {r['wall_seconds']:.1f} |"
            )
    for period, b in payload["buy_and_hold_equal_weight"].items():
        lines.append(
            f"| equal-weight buy and hold (no costs) | {period} | {b['total_return']*100:+.1f}% | "
            f"{b['sharpe_daily']:.2f} | {b['max_drawdown']*100:.1f}% | n/a | n/a | n/a |"
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--db",
        help="SQLite price database. Read if it exists; otherwise prices are downloaded into it",
    )
    parser.add_argument("--tickers", default=",".join(DEFAULT_TICKERS))
    parser.add_argument("--out-dir", default="docs/benchmarks")
    parser.add_argument("--strategies", help="Comma-separated subset (default: all registered)")
    parser.add_argument("--periods", help="Comma-separated subset of: " + ",".join(PERIODS))
    parser.add_argument("--scenarios", help="Comma-separated subset of: " + ",".join(COST_SCENARIOS))
    args = parser.parse_args()

    logging.disable(logging.INFO)
    tickers = [t.strip().upper() for t in args.tickers.split(",") if t.strip()]

    periods = select(args.periods, PERIODS, "period")
    scenarios = select(args.scenarios, COST_SCENARIOS, "scenario")

    tmp = tempfile.TemporaryDirectory()
    source = args.db or str(Path(tmp.name) / "prices.db")
    if not Path(source).exists():
        if len(tickers) > MAX_TICKERS:
            raise SystemExit(f"{len(tickers)} tickers given; the backtest engine trades at most {MAX_TICKERS}")
        print(f"Downloading prices for {tickers} with yfinance ...", flush=True)
        build_database(source, download_prices(tickers))
    db_path = str(Path(tmp.name) / "benchmark.db")
    copy_database(source, db_path)
    dataset = dataset_fingerprint(db_path)
    if len(dataset["tickers"]) > MAX_TICKERS:
        raise SystemExit(
            f"{source} holds {len(dataset['tickers'])} tickers; the backtest engine trades at most {MAX_TICKERS}"
        )

    payload = asyncio.run(run_all(args, db_path, periods, scenarios))
    payload["meta"] = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "initial_capital": INITIAL_CAPITAL,
        "periods": periods,
        "cost_scenarios": scenarios,
        "dataset": dataset,
        "python": sys.version.split()[0],
        "platform": sys.platform,
    }

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "strategy_benchmark.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    tables = [f"### Scenario: {s}\n\n{markdown_table(payload, s)}\n" for s in scenarios]
    (out_dir / "strategy_benchmark.md").write_text("\n".join(tables), encoding="utf-8")
    print(f"Wrote {out_dir / 'strategy_benchmark.json'} and strategy_benchmark.md")
    tmp.cleanup()


if __name__ == "__main__":
    main()
