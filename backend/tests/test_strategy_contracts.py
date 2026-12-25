import sqlite3
from datetime import datetime, timedelta

from backend.strategies.moving_average import MovingAverageStrategy


def test_forecast_contract_enforces_bounds():
    strategy = MovingAverageStrategy()
    output = strategy.forecast(
        parameters={},
        symbol="AAPL",
        as_of=datetime(2026, 5, 1),
        current_price=100.0,
        horizon_days=5,
    )
    assert output.symbol == "AAPL"
    assert output.horizon_days == 5
    assert 0.0 <= output.confidence <= 1.0


def _seeded_price_db(as_of: datetime) -> sqlite3.Connection:
    """In-memory price history: 30 days of decline, then a one-day jump (bullish MA cross)."""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE price_daily (ticker TEXT, date TEXT, close REAL)")
    closes = [100.0 - i for i in range(30)] + [300.0]
    start = as_of - timedelta(days=len(closes) - 1)
    conn.executemany(
        "INSERT INTO price_daily (ticker, date, close) VALUES (?, ?, ?)",
        [("AAPL", (start + timedelta(days=i)).date().isoformat(), c) for i, c in enumerate(closes)],
    )
    return conn


def test_generate_target_allocations_contract_bounds():
    # Hermetic: pass an explicit connection instead of relying on whatever database the
    # global app_state or ./data/backtest.db happens to point at (absent on a fresh checkout).
    as_of = datetime(2026, 5, 1)
    conn = _seeded_price_db(as_of)
    try:
        allocations = MovingAverageStrategy().generate_target_allocations(
            parameters={"max_position_pct": 0.1, "prediction_threshold": 0.001},
            symbols=["AAPL"],
            as_of=as_of,
            current_prices={"AAPL": 300.0},
            db_conn=conn,
        )
    finally:
        conn.close()
    assert allocations, "seeded bullish cross must produce an allocation"
    for allocation in allocations:
        assert -0.1 <= allocation.target_pct <= 0.1
        assert 0.0 <= allocation.confidence <= 1.0
