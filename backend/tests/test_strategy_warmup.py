"""Strategies with long indicators must be able to trade from the first requested session."""
from __future__ import annotations

import asyncio
import json
import sqlite3
from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest

from backend.routes import backtest_engine
from backend.scripts.benchmark_strategies import curve_metrics, select
from backend.strategies import strategy_registry
from backend.tests.test_all_strategies_backtest_smoke import _param_defaults, _seed_prices


@pytest.mark.parametrize(
    "name, bars",
    [
        ("macd", 200),
        ("charter_execution_model", 205),
        ("concordance_regime_synthesis", 125),
        ("moving_average", 0),
    ],
)
def test_declared_warmup_fits_in_the_loaded_history(name, bars):
    strategy = strategy_registry.get(name)
    warmup = strategy.warmup_bars(_param_defaults(strategy))
    assert warmup == bars
    # 252 trading sessions per 365 calendar days
    assert backtest_engine._feed_lookback_days(30, warmup) * 252 / 365 >= warmup


def test_macd_records_equity_from_the_first_session(tmp_path):
    db_path = str(tmp_path / "macd.db")
    _seed_prices(db_path)
    params = {**_param_defaults(strategy_registry.get("macd")), "ticker": "AAPL"}
    with patch("backend.routes.backtest_engine.broadcast_websocket_message", new=AsyncMock()):
        asyncio.run(
            backtest_engine.run_backtest_background(
                backtest_id="bt_macd_warmup",
                strategy_name="macd",
                start_date=datetime(2024, 4, 1),
                end_date=datetime(2024, 8, 31),
                initial_capital=100_000.0,
                parameters=params,
                app_state={"database_path": db_path, "strategy_registry": strategy_registry},
            )
        )
    conn = sqlite3.connect(db_path)
    curve = json.loads(conn.execute("SELECT equity_curve FROM backtest_runs").fetchone()[0])
    conn.close()
    assert curve[0]["date"][:10] <= "2024-04-01"


def test_period_return_ignores_warmup_gains():
    values = {"2024-03-28": 100.0, "2024-04-01": 200.0, "2024-04-02": 210.0, "2024-04-03": 220.0}
    curve = [{"date": d, "value": v} for d, v in values.items()]
    assert curve_metrics(curve, "2024-04-01")["total_return"] == pytest.approx(0.10)


def test_select_rejects_unknown_names():
    assert select("b", {"a": 1, "b": 2}, "period") == {"b": 2}
    with pytest.raises(SystemExit):
        select("c", {"a": 1}, "period")
