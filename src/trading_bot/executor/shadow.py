from __future__ import annotations

import logging
import uuid
from datetime import date

log = logging.getLogger(__name__)

from trading_bot.executor.base import Executor, TradeIntent
from trading_bot.state import (
    TradeRecord,
    append_trade,
    mark_trade_exited,
    read_open_trades,
)
from trading_bot.state.ledger import filter_due_for_exit
from trading_bot.tools import get_history
from trading_bot.tools.fees import TradeContext, compute_fees, yf_ticker_classify
from trading_bot.tools.fx import to_gbp_multiplier


_TIER = "shadow"

# Date from which ShadowExecutor uses live intraday / same-day verified
# fills with proper FX sizing and midday-TP fee accounting. Evolution
# metrics and dashboard views use this cutover to separate honest shadow
# telemetry from legacy distorted rows without fabricating past prices.
SHADOW_V2_CUTOVER_DATE = "2026-12-07"

# Conservative simulated slippage on shadow market entries (5 bps).
SHADOW_ENTRY_SLIPPAGE_BPS = 5.0


def _fetch_live_prices(tickers: list[str]) -> dict[str, float]:
    """Fetch live intraday prices (GBp-normalised for .L) via yfinance."""
    from trading_bot.executor.midday_take_profit import _current_prices_yf
    return _current_prices_yf(tickers)


def compute_exit_accounting(
    *,
    trade: dict,
    entry_price: float,
    exit_price: float,
    quantity: float,
    tier: str,
    prices_are_gbp: bool = False,
) -> tuple[float, float, float, dict]:
    """Compute net GBP P&L, raw price return %, total fees GBP, and fee breakdown.

    Shared by ShadowExecutor.exit_scheduled() and midday_take_profit._mark_exit()
    so every exit path applies identical FX conversion and fee deduction.
    """
    ticker = trade.get("ticker") or ""
    native_ccy = (trade.get("currency") or "USD").upper()
    exch = trade.get("exchange") or (yf_ticker_classify(ticker)[0] if ticker else "")
    if prices_are_gbp or native_ccy == "GBP":
        native_to_gbp = 1.0
    else:
        native_to_gbp = to_gbp_multiplier(native_ccy) or float(trade.get("entry_fx_rate") or 1.0)

    gross_pnl_gbp = (exit_price - entry_price) * quantity * native_to_gbp
    entry_notional_gbp = abs(entry_price * quantity * native_to_gbp)
    exit_notional_gbp = abs(exit_price * quantity * native_to_gbp)
    fees = compute_fees(TradeContext(
        tier=tier,
        currency=native_ccy,
        exchange=exch,
        instrument_type=trade.get("instrument_type") or "share",
        entry_notional_gbp=entry_notional_gbp,
        exit_notional_gbp=exit_notional_gbp,
        quantity=abs(quantity),
    ))
    fees_gbp = fees.total_gbp
    fees_breakdown = fees.as_dict()
    pnl_gbp = gross_pnl_gbp - fees_gbp
    pnl_pct = (exit_price / entry_price - 1.0) * 100.0 if entry_price > 0 else 0.0
    return pnl_gbp, pnl_pct, fees_gbp, fees_breakdown


class ShadowExecutor(Executor):
    """Records trades on paper using real market prices. No orders placed anywhere.

    Entry: prefers live intraday quote (+ slippage) so shadow matches real
    broker entry timing and cannot capture overnight gaps via yesterday's close.
    Falls back to today's verified open bar; refuses yesterday's close.
    Exit: uses today's verified bar or live intraday quote at EOD, computes
    FX-converted net-of-fee P&L.
    """

    def enter(
        self,
        intents: list[TradeIntent],
        *,
        strategy_id: str,
        region: str,
        capital_gbp: float,
        on_date: date,
    ) -> None:
        if not intents:
            return

        tickers = [i.ticker for i in intents]
        # Phase 11A — pull 22d history for price-sanity check; max_grace_days=0
        # ensures we never silently treat yesterday's cached bar as today's open.
        try:
            history = get_history(tickers, lookback_days=22, end_date=on_date, max_grace_days=0)
        except TypeError:
            # Back-compat for unit-test stubs that don't accept max_grace_days.
            history = get_history(tickers, lookback_days=22, end_date=on_date)
        live_prices = _fetch_live_prices(tickers)

        from trading_bot.tools.price_sanity import is_price_anomalous

        for intent in intents:
            bars = history.get(intent.ticker) or []
            live_px = live_prices.get(intent.ticker)
            if live_px is not None and live_px > 0:
                entry_price = live_px * (1.0 + SHADOW_ENTRY_SLIPPAGE_BPS / 10_000.0)
            elif bars and bars[-1].bar_date == on_date and bars[-1].open > 0:
                entry_price = bars[-1].open
            else:
                log.warning(
                    "%s: skipping shadow entry on %s — no live quote or %s open bar "
                    "(refusing yesterday's close to avoid overnight-gap look-ahead)",
                    strategy_id, intent.ticker, on_date.isoformat(),
                )
                continue

            # Phase 11A — drop on anomalous prices. Catches the
            # SNDK-at-$1407 case where yfinance returned a split-
            # not-adjusted close so the shadow filled at a fictional
            # notional 30× the real one.
            if bars:
                bad, reason = is_price_anomalous(close=entry_price, bars=bars)
                if bad:
                    log.warning(
                        "%s: skipping shadow entry on %s — %s",
                        strategy_id, intent.ticker, reason,
                    )
                    continue

            exch, ccy = yf_ticker_classify(intent.ticker)
            native_to_gbp = 1.0 if ccy == "GBP" else (to_gbp_multiplier(ccy) or 1.0)
            allocation_gbp = capital_gbp * (intent.allocation_pct / 100.0)
            allocation_native = allocation_gbp / native_to_gbp if native_to_gbp > 0 else allocation_gbp
            quantity = allocation_native / entry_price if entry_price > 0 else 0.0

            # Phase 12A — compute target_exit_date from hold_days.
            from trading_bot.tools.calendar import add_trading_days
            hold_days = max(1, int(intent.hold_days))
            # hold_days = total trading days the position is held.
            # hold_days=1 → exit today's close (no overnight).
            # hold_days=2 → one overnight, exit next trading day. Etc.
            target_exit = add_trading_days(on_date, hold_days - 1, region)
            record = TradeRecord(
                trade_id=str(uuid.uuid4()),
                strategy_id=strategy_id,
                region=region,
                tier=_TIER,
                ticker=intent.ticker,
                side="long",
                entry_date=on_date.isoformat(),
                entry_price=entry_price,
                quantity=quantity,
                allocation_pct=intent.allocation_pct,
                stop_loss_pct=intent.stop_loss_pct,
                take_profit_pct=intent.take_profit_pct,
                thesis=intent.thesis,
                currency=ccy,
                exchange=exch,
                instrument_type="share",
                entry_fx_rate=native_to_gbp,
                hold_days=hold_days,
                target_exit_date=target_exit.isoformat(),
            )
            append_trade(record)

    def exit_scheduled(
        self,
        *,
        strategy_id: str,
        region: str,
        on_date: date,
    ) -> list[dict]:
        # Sweep ALL open trades for this strategy+region, not just today's.
        # Tier-filter — after a shadow strategy gets demoted from a
        # broker tier, lingering shadow rows are this executor's job;
        # broker rows belong to the broker executor.
        open_trades = read_open_trades(
            strategy_id=strategy_id, region=region, tier=_TIER,
        )
        if not open_trades:
            return []

        # Phase 12A — only close trades whose target_exit_date is
        # on-or-before today. Legacy rows with no target exit today.
        due_trades = filter_due_for_exit(open_trades, on_date)
        held_over = len(open_trades) - len(due_trades)
        if held_over:
            log.info(
                "%s/%s: %d positions still within hold window — leaving open",
                strategy_id, region, held_over,
            )
        if not due_trades:
            return []
        open_trades = due_trades

        tickers = list({t["ticker"] for t in open_trades})
        try:
            history = get_history(tickers, lookback_days=1, end_date=on_date, max_grace_days=0)
        except TypeError:
            history = get_history(tickers, lookback_days=1, end_date=on_date)
        live_prices = _fetch_live_prices(tickers)

        closed: list[dict] = []
        for trade in open_trades:
            ticker = trade["ticker"]
            bars = history.get(ticker) or []
            today_bar = bars[-1] if (bars and bars[-1].bar_date == on_date) else None
            live_px = live_prices.get(ticker)
            if today_bar is None and (live_px is None or live_px <= 0):
                log.warning(
                    "shadow EOD: skipping %s/%s — no %s bar or live quote "
                    "(refusing stale prior-day close)",
                    strategy_id, ticker, on_date.isoformat(),
                )
                continue

            entry_price = float(trade["entry_price"])
            quantity = float(trade["quantity"])

            if today_bar is not None:
                day_high = max(today_bar.high, live_px) if (live_px and live_px > 0) else today_bar.high
                day_low = min(today_bar.low, live_px) if (live_px and live_px > 0) else today_bar.low
                day_close = live_px if (live_px and live_px > 0) else today_bar.close
            else:
                assert live_px is not None
                day_high = day_low = day_close = live_px

            exit_price, exit_reason = _resolve_exit(
                entry_price=entry_price,
                day_high=day_high,
                day_low=day_low,
                day_close=day_close,
                stop_loss_pct=trade.get("stop_loss_pct"),
                take_profit_pct=trade.get("take_profit_pct"),
            )

            # Corporate-action guard.
            if entry_price > 0 and exit_price > 0:
                implied_pct = (exit_price / entry_price - 1.0) * 100.0
                if abs(implied_pct) > 80.0:
                    log.warning(
                        "shadow EOD: refusing to close %s/%s — implied "
                        "%+.0f%% one-day return looks like an unreported "
                        "corporate action (entry %.4f → bar close %.4f). "
                        "Leaving trade open for next-session reconciliation.",
                        trade.get("strategy_id"), ticker,
                        implied_pct, entry_price, exit_price,
                    )
                    continue

            pnl_gbp, pnl_pct, fees_gbp, fees_breakdown = compute_exit_accounting(
                trade=trade,
                entry_price=entry_price,
                exit_price=exit_price,
                quantity=quantity,
                tier=_TIER,
            )

            outcome_notes, risks_observed = _templated_reflection(
                pnl_pct=pnl_pct, exit_reason=exit_reason, ticker=trade["ticker"]
            )

            mark_trade_exited(
                trade_id=trade["trade_id"],
                exit_date=on_date,
                exit_price=exit_price,
                pnl_gbp=pnl_gbp,
                pnl_pct=pnl_pct,
                exit_reason=exit_reason,
                outcome_notes=outcome_notes,
                risks_observed=risks_observed,
                fees_gbp=fees_gbp,
                fees_breakdown=fees_breakdown,
            )

            closed_row = {
                **trade,
                "exit_date": on_date.isoformat(),
                "exit_price": exit_price,
                "pnl_gbp": pnl_gbp,
                "pnl_pct": pnl_pct,
                "exit_reason": exit_reason,
                "outcome_notes": outcome_notes,
                "risks_observed": risks_observed,
                "fees_gbp": fees_gbp,
                "fees_breakdown": fees_breakdown,
            }
            closed.append(closed_row)
            # Phase 10A — track stop-driven exits for the cost gate
            try:
                from trading_bot.state.trail_exits import append_trail_exit
                append_trail_exit(closed_row)
            except Exception:
                pass
        return closed


def _templated_reflection(
    *, pnl_pct: float, exit_reason: str, ticker: str
) -> tuple[str, str]:
    """Templated outcome + risks text for Wave 1's rule-based control strategy.

    Wave 6's LLM reflection agent replaces this with real per-trade analysis
    that draws on the strategy's full reasoning chain and the day's market
    context. Keeping the templated path because it makes Wave 1 emails useful
    out of the box.
    """
    if exit_reason == "take_profit":
        outcome = (
            f"Take-profit hit at +{pnl_pct:.2f}%. Momentum thesis held — the prior "
            f"session's buying pressure carried through and {ticker} reached the target."
        )
    elif exit_reason == "stop":
        outcome = (
            f"Stopped out at {pnl_pct:+.2f}%. The setup reversed against us early; "
            f"the bracket stop limited the damage to the configured floor."
        )
    elif pnl_pct > 0.5:
        outcome = (
            f"Closed at {pnl_pct:+.2f}%. Follow-through on the previous-day strength held "
            f"into the close — clean momentum continuation."
        )
    elif pnl_pct < -0.5:
        outcome = (
            f"Closed at {pnl_pct:+.2f}%. Previous-day strength faded — likely profit-taking "
            f"or rotation out of the name. No catalyst either way; pure technical fade."
        )
    else:
        outcome = (
            f"Closed near flat at {pnl_pct:+.2f}%. Drifted sideways through the session — "
            f"no follow-through but no meaningful reversal either."
        )

    if pnl_pct > 0:
        risks = (
            "Rule-based control has no fundamental or news filter. Today's win is "
            "consistent with the strategy's design; watch concentration and sector "
            "balance across the basket."
        )
    else:
        risks = (
            "The rule-based control can't distinguish 'rallying on solid fundamentals' "
            "from 'rallying on a squeeze about to unwind.' This loss validates the case "
            "for news-aware and mean-reverter strategies that would have filtered it."
        )

    return outcome, risks


def _resolve_exit(
    *,
    entry_price: float,
    day_high: float,
    day_low: float,
    day_close: float,
    stop_loss_pct: float | None,
    take_profit_pct: float | None,
) -> tuple[float, str]:
    """Decide the exit fill price for a single position given the day's range.

    Conservative simulation:
    - If both stop and take-profit could have triggered intra-day, assume the worst
      (stop fires first). This avoids over-stating shadow P&L.
    - If only one triggered, that's the exit.
    - Otherwise, exit at the day's close.
    """
    stop_price = entry_price * (1 + stop_loss_pct / 100.0) if stop_loss_pct is not None else None
    target_price = (
        entry_price * (1 + take_profit_pct / 100.0) if take_profit_pct is not None else None
    )

    stop_hit = stop_price is not None and day_low <= stop_price
    target_hit = target_price is not None and day_high >= target_price

    if stop_hit and target_hit:
        return stop_price, "stop"  # type: ignore[return-value]
    if stop_hit:
        return stop_price, "stop"  # type: ignore[return-value]
    if target_hit:
        return target_price, "take_profit"  # type: ignore[return-value]
    return day_close, "scheduled"
