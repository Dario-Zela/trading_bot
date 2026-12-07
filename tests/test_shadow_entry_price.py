"""Shadow same-day round-trips were silently writing pnl=0.0.

The bug: `_prefilter` style — entry used `bars[-1].close` for the
entry price, exit used the same `.close` for the same bar, so on
1-day holds entry_price == exit_price and the simulator wrote
pnl=0 regardless of what the price actually did during the session
(observed across every shadow exit on 2026-05-26 — CODX, INTC,
MDB, the control microcaps all came back pnl=0.0).

Fix: when today's bar is available at entry time, use bar.open as
the entry price so entry (open) and exit (close) sit on different
sides of the day's range.
"""
from __future__ import annotations

import uuid
from datetime import date

import pytest

from trading_bot.executor.shadow import ShadowExecutor
from trading_bot.executor.base import TradeIntent
from trading_bot.tools.history import Bar


def _bar(d: date, *, open_: float, close: float, high: float | None = None, low: float | None = None) -> Bar:
    return Bar(
        ticker="FAKE",
        bar_date=d,
        open=open_,
        high=high if high is not None else max(open_, close),
        low=low if low is not None else min(open_, close),
        close=close,
        volume=1_000_000,
    )


def _intent(ticker: str = "FAKE", hold_days: int = 1) -> TradeIntent:
    return TradeIntent(
        ticker=ticker, allocation_pct=10.0,
        stop_loss_pct=-3.0, take_profit_pct=3.0,
        thesis="test", hold_days=hold_days,
    )


def test_shadow_entry_uses_today_open_when_today_bar_available(monkeypatch, tmp_path):
    """Today's bar present at entry (and no live quote) → entry_price = today.open,
    NOT today.close. Also converts GBP allocation to native currency for quantity."""
    today = date(2026, 5, 27)
    fake_bars = {"FAKE": [_bar(today, open_=100.0, close=103.0)]}
    monkeypatch.setattr(
        "trading_bot.executor.shadow.get_history",
        lambda tickers, lookback_days, end_date, **kw: fake_bars,
    )
    monkeypatch.setattr(
        "trading_bot.executor.shadow._fetch_live_prices",
        lambda tickers: {},
    )
    monkeypatch.setattr(
        "trading_bot.executor.shadow.to_gbp_multiplier",
        lambda ccy: 0.8 if ccy == "USD" else 1.0,
    )
    monkeypatch.setattr(
        "trading_bot.tools.price_sanity.is_price_anomalous",
        lambda close, bars: (False, ""),
    )
    written: list = []
    monkeypatch.setattr(
        "trading_bot.executor.shadow.append_trade",
        lambda record: written.append(record),
    )

    ShadowExecutor().enter(
        [_intent()], strategy_id="x", region="us",
        capital_gbp=1000.0, on_date=today,
    )

    assert len(written) == 1
    assert written[0].entry_price == 100.0
    # £100 / 0.8 = $125 → 1.25 shares @ $100
    assert abs(written[0].quantity - 1.25) < 1e-9
    assert written[0].entry_fx_rate == 0.8


def test_shadow_entry_refuses_prev_close_when_today_bar_and_live_quote_missing(monkeypatch):
    """Never fall back to yesterday's close — doing so creates overnight-gap
    look-ahead bias on morning news gappers."""
    today = date(2026, 5, 27)
    yesterday = date(2026, 5, 26)
    fake_bars = {"FAKE": [_bar(yesterday, open_=98.0, close=100.0)]}
    monkeypatch.setattr(
        "trading_bot.executor.shadow.get_history",
        lambda tickers, lookback_days, end_date, **kw: fake_bars,
    )
    monkeypatch.setattr(
        "trading_bot.executor.shadow._fetch_live_prices",
        lambda tickers: {},
    )
    written: list = []
    monkeypatch.setattr(
        "trading_bot.executor.shadow.append_trade",
        lambda record: written.append(record),
    )

    ShadowExecutor().enter(
        [_intent()], strategy_id="x", region="us",
        capital_gbp=1000.0, on_date=today,
    )

    assert written == []


def test_shadow_entry_prefers_live_quote_with_slippage(monkeypatch):
    """When live intraday quote is available, enter at live price + slippage."""
    today = date(2026, 5, 27)
    yesterday = date(2026, 5, 26)
    fake_bars = {"FAKE": [_bar(yesterday, open_=98.0, close=100.0)]}
    monkeypatch.setattr(
        "trading_bot.executor.shadow.get_history",
        lambda tickers, lookback_days, end_date, **kw: fake_bars,
    )
    monkeypatch.setattr(
        "trading_bot.executor.shadow._fetch_live_prices",
        lambda tickers: {"FAKE": 105.0},
    )
    monkeypatch.setattr(
        "trading_bot.executor.shadow.to_gbp_multiplier",
        lambda ccy: 1.0,
    )
    monkeypatch.setattr(
        "trading_bot.tools.price_sanity.is_price_anomalous",
        lambda close, bars: (False, ""),
    )
    written: list = []
    monkeypatch.setattr(
        "trading_bot.executor.shadow.append_trade",
        lambda record: written.append(record),
    )

    ShadowExecutor().enter(
        [_intent()], strategy_id="x", region="us",
        capital_gbp=1000.0, on_date=today,
    )

    assert len(written) == 1
    assert abs(written[0].entry_price - 105.0 * 1.0005) < 1e-6


def test_shadow_exit_refuses_stale_prior_day_bar(monkeypatch):
    """If today's bar and live quote are both unavailable at EOD, leave open
    rather than booking a fake entry==exit 0%-move fee burn."""
    today = date(2026, 5, 27)
    yesterday = date(2026, 5, 26)
    open_trade = {
        "trade_id": "t-stale", "strategy_id": "x", "region": "us", "tier": "shadow",
        "ticker": "FAKE", "entry_date": today.isoformat(), "entry_price": 100.0,
        "quantity": 1.0, "currency": "USD", "exchange": "NASDAQ",
        "target_exit_date": today.isoformat(), "hold_days": 1,
    }
    monkeypatch.setattr(
        "trading_bot.executor.shadow.read_open_trades",
        lambda **kw: [open_trade],
    )
    monkeypatch.setattr(
        "trading_bot.executor.shadow.get_history",
        lambda tickers, lookback_days, end_date, **kw: {"FAKE": [_bar(yesterday, open_=99.0, close=100.0)]},
    )
    monkeypatch.setattr(
        "trading_bot.executor.shadow._fetch_live_prices",
        lambda tickers: {},
    )
    exited: list = []
    monkeypatch.setattr(
        "trading_bot.executor.shadow.mark_trade_exited",
        lambda **kw: exited.append(kw),
    )

    closed = ShadowExecutor().exit_scheduled(strategy_id="x", region="us", on_date=today)
    assert closed == []
    assert exited == []
