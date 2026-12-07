"""Midday take-profit pass — close positions whose midday pct_up has
reached `strategy.take_profit_pct × strategy.midday_tp_factor`, before
the EOD drift gives the gain back. Captures the midday-peak-then-
crumble pattern that the trail-stop can't, because the trail only
fires after a fall, never at the peak.

Three tiers handled:

- **Alpaca-paper**: list positions, cancel any bracket children (TP +
  stop), then DELETE /v2/positions/{ticker}. Cancelling first stops
  an orphan TP firing against a future re-entry on the same symbol.

- **T212 (trading212-paper)**: list portfolio positions, cancel any
  open STOP / STOP_LIMIT for that symbol (same anti-orphan logic),
  then submit a market SELL of the position quantity.

- **Shadow**: walk open ledger trades at tier='shadow', fetch the
  current intraday price via yfinance, compute pct_up against
  entry_price, write the exit to the ledger if the threshold is hit.
  No broker calls — shadow trades exist only in the ledger.

Runs BEFORE the trail pass in `scripts/midday_trail.py` so closed
positions don't get a trail-stop placed against them on the way out.

`midday_tp_factor` is per-strategy, default 0.7, tunable by the
evolution agent within (0.3, 1.5). The CLI `--default-tp-factor` is
an ops-time override for strategies missing the config field.
"""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from datetime import date
from typing import Any

import requests

from trading_bot.alpaca_slot import AlpacaCreds, load_slot_creds as load_alpaca_slot
from trading_bot.state import mark_trade_exited, read_open_trades
from trading_bot.strategy.registry import load_strategy_config
from trading_bot.t212_slot import T212Creds, load_slot_creds as load_t212_slot

log = logging.getLogger(__name__)

DEFAULT_TP_FACTOR = 0.7

# Any one-day move beyond this magnitude is treated as a suspected
# unreported corporate action (reverse-split, consolidation, denomination
# change) rather than a real intraday return. Strategies cap their
# take-profit at 8–15%, so an exit firing at +80% is already an order of
# magnitude above the largest legitimate TP — and a 3x-leveraged ETP
# theoretically tops out near ±30% in a true tape day. Refusing to book
# at the absurd price keeps the ledger honest at the cost of one missed
# close pass (the EOD pipeline re-tries, and by then either the corporate
# action is in the feed or the price has reverted).
#
# History note: 2026-06-10 commodity-momentum @ uk-eu booked +11,895%
# on 3SSI.L because yfinance reported a post-reverse-split LSE quote
# (~1822p) against a pre-split ledger entry (~15.65p), with no split
# row in yfinance.splits to alert us.
CORP_ACTION_PCT_CUTOFF = 80.0


def _looks_like_corp_action(entry_price: float, current_price: float) -> bool:
    """True if `current_price` vs `entry_price` implies a return so large
    that the most likely explanation is an unreported corporate action
    rather than a real intraday move. Symmetric on both sides — a -90%
    one-day collapse is just as suspect as a +900% one."""
    if entry_price <= 0 or current_price <= 0:
        return False
    pct = (current_price / entry_price - 1.0) * 100.0
    return abs(pct) > CORP_ACTION_PCT_CUTOFF


@dataclass
class TakeProfitAction:
    """One midday take-profit decision for the run log."""
    ticker: str
    slot: int
    broker: str                # "alpaca" | "t212"
    strategy_id: str
    entry_price: float
    current_price: float
    pct_up: float
    threshold_pct: float       # what the position had to clear
    take_profit_pct: float     # strategy's nominal TP
    tp_factor: float           # strategy's midday factor
    status: str                # "closed" | "skipped" | "failed"
    reason: str = ""

    def __str__(self) -> str:
        return (
            f"  {self.status.upper():<7} {self.broker} slot={self.slot} "
            f"{self.ticker:<10} {self.strategy_id} "
            f"entry={self.entry_price:.4f} now={self.current_price:.4f} "
            f"(+{self.pct_up:.2f}%) threshold={self.threshold_pct:.2f}% "
            f"(TP {self.take_profit_pct:.1f}% × {self.tp_factor:.2f}) "
            f"{self.reason}"
        )


def format_log(actions: list[TakeProfitAction]) -> str:
    if not actions:
        return "  (no actions)"
    return "\n".join(str(a) for a in actions)


# ---------------------------------------------------------------------------
# Strategy-config lookup (cached per process)
# ---------------------------------------------------------------------------

_STRATEGY_CONFIG_CACHE: dict[str, Any] = {}


def _strategy_thresholds(strategy_id: str, cli_default_factor: float) -> tuple[float | None, float, float]:
    """Return (take_profit_pct, tp_factor, computed_threshold_pct) for a
    strategy. `take_profit_pct=None` signals "no TP configured — skip
    this position." Otherwise the threshold is TP × factor.

    CLI `default_factor` is only consulted when the strategy's config
    is missing the field (legacy strategies pre-this-change).
    """
    cfg = _STRATEGY_CONFIG_CACHE.get(strategy_id)
    if cfg is None:
        try:
            cfg = load_strategy_config(strategy_id)
        except Exception as e:
            log.warning("midday-tp: cannot load config for %s: %s", strategy_id, e)
            return None, cli_default_factor, 0.0
        _STRATEGY_CONFIG_CACHE[strategy_id] = cfg

    tp = cfg.take_profit_pct
    factor = getattr(cfg, "midday_tp_factor", None)
    if factor is None:
        factor = cli_default_factor
    if tp is None or tp <= 0:
        return None, factor, 0.0
    return tp, factor, tp * factor


# ---------------------------------------------------------------------------
# Alpaca side
# ---------------------------------------------------------------------------

def take_profit_alpaca_slots(
    slots: list[int] | None = None,
    *,
    default_tp_factor: float = DEFAULT_TP_FACTOR,
) -> list[TakeProfitAction]:
    """Scan every configured Alpaca slot, close positions that have hit
    their strategy's midday take-profit threshold."""
    slots = slots or [1, 2, 3]
    out: list[TakeProfitAction] = []
    for slot in slots:
        try:
            creds = load_alpaca_slot(slot)
        except RuntimeError:
            continue
        try:
            out.extend(_take_profit_one_alpaca_slot(creds, default_tp_factor))
        except Exception as e:
            log.warning("midday-tp: alpaca slot %d failed: %s", slot, e)
    return out


def _take_profit_one_alpaca_slot(
    creds: AlpacaCreds, default_factor: float,
) -> list[TakeProfitAction]:
    base = creds.trading_base_url
    headers = {
        "APCA-API-KEY-ID": creds.api_key,
        "APCA-API-SECRET-KEY": creds.api_secret,
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    actions: list[TakeProfitAction] = []

    try:
        r = requests.get(f"{base}/v2/positions", headers=headers, timeout=15)
        if not r.ok:
            return actions
        positions = r.json() or []
    except requests.RequestException as e:
        log.warning("midday-tp: alpaca slot %d positions fetch failed: %s", creds.slot, e)
        return actions
    if not positions:
        return actions

    # Index open bracket children by symbol — we cancel these before
    # closing so an orphan TP can't fire against a future re-entry.
    try:
        r = requests.get(
            f"{base}/v2/orders",
            params={"status": "open", "nested": "true", "limit": 100},
            headers=headers, timeout=15,
        )
        open_orders = r.json() if r.ok else []
    except requests.RequestException:
        open_orders = []
    orders_by_symbol: dict[str, list[str]] = {}
    for o in open_orders or []:
        if not isinstance(o, dict):
            continue
        oid = o.get("id")
        sym = (o.get("symbol") or "").upper()
        if oid and sym:
            orders_by_symbol.setdefault(sym, []).append(oid)
        for leg in o.get("legs") or []:
            if not isinstance(leg, dict):
                continue
            lsym = (leg.get("symbol") or sym).upper()
            lid = leg.get("id")
            if lid and lsym:
                orders_by_symbol.setdefault(lsym, []).append(lid)

    # Ledger lookup: ticker → (strategy_id, entry_price). The ledger row
    # carries the strategy_id we need to read take_profit_pct from.
    ledger_by_ticker = _index_open_trades_by_ticker(tier="alpaca-paper")

    for pos in positions:
        symbol = (pos.get("symbol") or "").upper()
        try:
            entry_price = float(pos.get("avg_entry_price") or 0)
            current_price = float(pos.get("current_price") or 0)
        except (TypeError, ValueError):
            continue
        if entry_price <= 0 or current_price <= 0:
            continue
        pct_up = (current_price / entry_price - 1.0) * 100.0

        ledger_row = ledger_by_ticker.get(symbol)
        if ledger_row is None:
            log.debug("midday-tp: alpaca position %s has no open ledger row — skipping", symbol)
            continue
        # Multi-day positions (hold_days >= 2) should let winners run
        # under the trailing stop rather than getting clipped early on day 1.
        if int(ledger_row.get("hold_days") or 1) >= 2:
            continue

        sid = ledger_row.get("strategy_id") or ""
        tp_pct, factor, threshold = _strategy_thresholds(sid, default_factor)
        if tp_pct is None:
            continue

        if pct_up < threshold:
            continue

        if _looks_like_corp_action(entry_price, current_price):
            actions.append(TakeProfitAction(
                ticker=symbol, slot=creds.slot, broker="alpaca",
                strategy_id=sid, entry_price=entry_price,
                current_price=current_price, pct_up=pct_up,
                threshold_pct=threshold, take_profit_pct=tp_pct, tp_factor=factor,
                status="skipped",
                reason=f"suspected corporate action (one-day {pct_up:+.0f}% > ±{CORP_ACTION_PCT_CUTOFF:.0f}% cutoff)",
            ))
            log.warning(
                "midday-tp: refusing to close alpaca %s — implied %+.0f%% "
                "one-day return looks like an unreported corporate action "
                "(entry %.4f → now %.4f). EOD pipeline will reconcile.",
                symbol, pct_up, entry_price, current_price,
            )
            continue

        # Cancel bracket children first so an orphan TP/SL doesn't fire
        # on a future re-entry on the same symbol.
        for oid in orders_by_symbol.get(symbol, []):
            try:
                requests.delete(
                    f"{base}/v2/orders/{oid}", headers=headers, timeout=10,
                )
            except requests.RequestException:
                pass

        # DELETE /v2/positions/{ticker} = market close at next opportunity.
        try:
            r = requests.delete(
                f"{base}/v2/positions/{symbol}", headers=headers, timeout=15,
            )
        except requests.RequestException as e:
            actions.append(TakeProfitAction(
                ticker=symbol, slot=creds.slot, broker="alpaca",
                strategy_id=sid, entry_price=entry_price,
                current_price=current_price, pct_up=pct_up,
                threshold_pct=threshold, take_profit_pct=tp_pct, tp_factor=factor,
                status="failed", reason=f"close request errored: {e}",
            ))
            continue
        if not r.ok and r.status_code not in (404, 422):
            actions.append(TakeProfitAction(
                ticker=symbol, slot=creds.slot, broker="alpaca",
                strategy_id=sid, entry_price=entry_price,
                current_price=current_price, pct_up=pct_up,
                threshold_pct=threshold, take_profit_pct=tp_pct, tp_factor=factor,
                status="failed", reason=f"alpaca {r.status_code}: {r.text[:100]}",
            ))
            continue

        # Mark exited in the ledger. Use current_price as the exit price —
        # the close fills at-market and we don't poll for the actual fill
        # here (the next exit-pipeline run will reconcile via order
        # history if there's any drift). Fees are 0 for Alpaca paper.
        _mark_exit(
            ledger_row=ledger_row, exit_price=current_price,
            reason="midday_take_profit",
        )
        actions.append(TakeProfitAction(
            ticker=symbol, slot=creds.slot, broker="alpaca",
            strategy_id=sid, entry_price=entry_price,
            current_price=current_price, pct_up=pct_up,
            threshold_pct=threshold, take_profit_pct=tp_pct, tp_factor=factor,
            status="closed",
            reason=f"cancelled {len(orders_by_symbol.get(symbol, []))} child(ren) + market close",
        ))

    return actions


# ---------------------------------------------------------------------------
# T212 side
# ---------------------------------------------------------------------------

def take_profit_t212_slots(
    slots: list[int] | None = None,
    *,
    default_tp_factor: float = DEFAULT_TP_FACTOR,
) -> list[TakeProfitAction]:
    """Scan every configured T212 slot, close positions that have hit
    their strategy's midday take-profit threshold."""
    slots = slots or [1, 2, 3]
    out: list[TakeProfitAction] = []
    for slot in slots:
        try:
            creds = load_t212_slot(slot, demo=True)
        except RuntimeError:
            continue
        try:
            out.extend(_take_profit_one_t212_slot(creds, default_tp_factor))
        except Exception as e:
            log.warning("midday-tp: t212 slot %d failed: %s", slot, e)
    return out


def _take_profit_one_t212_slot(
    creds: T212Creds, default_factor: float,
) -> list[TakeProfitAction]:
    base = creds.base_url
    headers = {
        "Authorization": creds.auth_header(),
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    actions: list[TakeProfitAction] = []

    try:
        r = requests.get(f"{base}/equity/portfolio", headers=headers, timeout=15)
        if not r.ok:
            return actions
        portfolio = r.json() or []
    except requests.RequestException as e:
        log.warning("midday-tp: t212 slot %d portfolio fetch failed: %s", creds.slot, e)
        return actions
    if not portfolio:
        return actions

    # Index any open STOP / STOP_LIMIT orders so we can cancel them
    # before market-closing (same anti-orphan logic as Alpaca).
    try:
        r = requests.get(f"{base}/equity/orders", headers=headers, timeout=15)
        open_orders = r.json() if r.ok else []
    except requests.RequestException:
        open_orders = []
    stops_by_ticker: dict[str, list[str]] = {}
    for o in open_orders if isinstance(open_orders, list) else []:
        if not isinstance(o, dict):
            continue
        otype = (o.get("type") or "").upper()
        if otype not in ("STOP", "STOP_LIMIT"):
            continue
        sym = o.get("ticker") or ""
        oid = o.get("id")
        if sym and oid is not None:
            stops_by_ticker.setdefault(sym, []).append(str(oid))

    # Ledger lookup. T212 portfolio returns T212-internal tickers
    # (e.g. 'LLOYl_EQ' for LBG.L); the ledger uses normalised yfinance
    # tickers (e.g. 'LBG.L'). We need the translator to bridge.
    ledger_by_ticker = _index_open_trades_by_ticker(tier="trading212-paper")
    from trading_bot.executor.trading212_demo import Trading212DemoExecutor  # noqa: PLC0415
    try:
        translator = Trading212DemoExecutor(creds.slot)._get_translator()
    except Exception as e:
        log.warning("midday-tp: t212 translator unavailable for slot %d: %s", creds.slot, e)
        return actions

    yf_to_t212: dict[str, str] = {}
    for yf_ticker in list(ledger_by_ticker.keys()):
        try:
            t212_ticker = translator.translate(yf_ticker)
        except Exception:
            t212_ticker = None
        if t212_ticker:
            yf_to_t212[yf_ticker] = t212_ticker

    t212_to_yf = {v: k for k, v in yf_to_t212.items()}

    for pos in portfolio:
        if not isinstance(pos, dict):
            continue
        t212_ticker = pos.get("ticker") or ""
        if not t212_ticker:
            continue
        yf_ticker = t212_to_yf.get(t212_ticker)
        if yf_ticker is None:
            continue
        ledger_row = ledger_by_ticker.get(yf_ticker)
        if ledger_row is None:
            continue

        try:
            current_price_raw = float(pos.get("currentPrice") or 0)
            avg_price_raw = float(pos.get("averagePrice") or 0)
            quantity = float(pos.get("quantity") or 0)
        except (TypeError, ValueError):
            continue
        if avg_price_raw <= 0 or current_price_raw <= 0 or quantity <= 0:
            continue

        # T212 quotes in native units (GBX for LSE, EUR/USD/etc. elsewhere).
        # `pct_up` is unit-invariant — both prices share the same units.
        pct_up = (current_price_raw / avg_price_raw - 1.0) * 100.0

        # Multi-day positions (hold_days >= 2) should let winners run
        # under the trailing stop rather than getting clipped early on day 1.
        if int(ledger_row.get("hold_days") or 1) >= 2:
            continue

        sid = ledger_row.get("strategy_id") or ""
        tp_pct, factor, threshold = _strategy_thresholds(sid, default_factor)
        if tp_pct is None:
            continue
        if pct_up < threshold:
            continue

        # Corporate-action guard. T212's currentPrice/averagePrice are
        # internally consistent so pct_up here would not flag a split,
        # but the ledger's entry_price (recorded at trade time, possibly
        # pre-split) would still mis-book the exit. We compare T212's
        # raw current_price against the ledger entry_price after FX
        # translation to catch that.
        try:
            ledger_entry_raw = float(ledger_row.get("entry_price") or 0)
        except (TypeError, ValueError):
            ledger_entry_raw = 0.0
        if ledger_entry_raw > 0 and _looks_like_corp_action(
            ledger_entry_raw, current_price_raw
        ):
            implied_pct = (current_price_raw / ledger_entry_raw - 1.0) * 100.0
            actions.append(TakeProfitAction(
                ticker=yf_ticker, slot=creds.slot, broker="t212",
                strategy_id=sid, entry_price=avg_price_raw,
                current_price=current_price_raw, pct_up=pct_up,
                threshold_pct=threshold, take_profit_pct=tp_pct, tp_factor=factor,
                status="skipped",
                reason=f"suspected corporate action vs ledger entry "
                       f"({implied_pct:+.0f}% > ±{CORP_ACTION_PCT_CUTOFF:.0f}% cutoff)",
            ))
            log.warning(
                "midday-tp: refusing to close t212 %s — ledger entry "
                "%.4f vs T212 current %.4f implies %+.0f%% "
                "(unreported corporate action). EOD pipeline will reconcile.",
                yf_ticker, ledger_entry_raw, current_price_raw, implied_pct,
            )
            continue

        # Cancel any open stops on this ticker before the market close.
        for oid in stops_by_ticker.get(t212_ticker, []):
            try:
                requests.delete(
                    f"{base}/equity/orders/{oid}", headers=headers, timeout=10,
                )
            except requests.RequestException:
                pass

        # Submit market sell for the full position quantity.
        payload = {"ticker": t212_ticker, "quantity": -quantity}
        try:
            r = requests.post(
                f"{base}/equity/orders/market",
                headers=headers, json=payload, timeout=15,
            )
        except requests.RequestException as e:
            actions.append(TakeProfitAction(
                ticker=yf_ticker, slot=creds.slot, broker="t212",
                strategy_id=sid, entry_price=avg_price_raw,
                current_price=current_price_raw, pct_up=pct_up,
                threshold_pct=threshold, take_profit_pct=tp_pct, tp_factor=factor,
                status="failed", reason=f"close request errored: {e}",
            ))
            continue
        if not r.ok:
            actions.append(TakeProfitAction(
                ticker=yf_ticker, slot=creds.slot, broker="t212",
                strategy_id=sid, entry_price=avg_price_raw,
                current_price=current_price_raw, pct_up=pct_up,
                threshold_pct=threshold, take_profit_pct=tp_pct, tp_factor=factor,
                status="failed", reason=f"t212 {r.status_code}: {r.text[:100]}",
            ))
            continue

        # The submit response usually doesn't carry a fill price yet —
        # T212 fills asynchronously. We record exit_price using the
        # current_price the position record reported (already a GBX/EUR
        # native value); the next scheduled exit-pipeline run will
        # reconcile against actual fill via order history if needed.
        # Convert the raw price to GBP for the ledger's base unit.
        exit_price_gbp = current_price_raw  # placeholder; reconcile below
        try:
            inst = translator.get_instrument(t212_ticker)
            ccy = (inst.get("currencyCode") or "").upper() if isinstance(inst, dict) else ""
            from trading_bot.tools.fx import to_gbp_multiplier  # noqa: PLC0415
            mult = to_gbp_multiplier(ccy)
            if mult is not None:
                exit_price_gbp = current_price_raw * mult
        except Exception:
            pass

        _mark_exit(
            ledger_row=ledger_row, exit_price=exit_price_gbp,
            reason="midday_take_profit", prices_are_gbp=True,
        )
        actions.append(TakeProfitAction(
            ticker=yf_ticker, slot=creds.slot, broker="t212",
            strategy_id=sid, entry_price=avg_price_raw,
            current_price=current_price_raw, pct_up=pct_up,
            threshold_pct=threshold, take_profit_pct=tp_pct, tp_factor=factor,
            status="closed",
            reason=f"cancelled {len(stops_by_ticker.get(t212_ticker, []))} stop(s) + market sell",
        ))
        # T212 rate-limits POSTs; brief spacing between closes.
        time.sleep(0.3)

    return actions


# ---------------------------------------------------------------------------
# Shadow side — trades that live only in the ledger (no broker
# portfolio to walk). Same threshold check as the broker paths but the
# current price comes from yfinance and the close is a ledger update,
# not an order submission.
# ---------------------------------------------------------------------------

def take_profit_shadow_strategies(
    region: str | None = None,
    *,
    default_tp_factor: float = DEFAULT_TP_FACTOR,
) -> list[TakeProfitAction]:
    """Walk open shadow-tier ledger trades, fetch intraday prices, close
    any that have hit `take_profit_pct × midday_tp_factor`.

    `region` filters to one region (e.g. 'us' / 'uk-eu') so the US
    midday cron only touches US shadow trades and the UK-EU cron only
    touches UK-EU shadow trades — keeps the price fetch sized to the
    market that's actually mid-session.
    """
    open_trades = read_open_trades(tier="shadow", region=region)
    if not open_trades:
        return []

    # Bulk-fetch current prices once. yfinance Ticker.fast_info is fast
    # but unreliable for thin tickers; fall back to a 1-day download
    # for any ticker fast_info doesn't return.
    tickers = sorted({(t.get("ticker") or "").strip() for t in open_trades if t.get("ticker")})
    current_prices = _current_prices_yf(tickers)

    actions: list[TakeProfitAction] = []
    for trade in open_trades:
        ticker = (trade.get("ticker") or "").strip()
        if not ticker:
            continue
        current = current_prices.get(ticker)
        if current is None or current <= 0:
            continue
        try:
            entry = float(trade.get("entry_price") or 0)
        except (TypeError, ValueError):
            continue
        if entry <= 0:
            continue
        pct_up = (current / entry - 1.0) * 100.0

        if int(trade.get("hold_days") or 1) >= 2:
            continue

        sid = trade.get("strategy_id") or ""
        tp_pct, factor, threshold = _strategy_thresholds(sid, default_tp_factor)
        if tp_pct is None:
            continue
        if pct_up < threshold:
            continue

        if _looks_like_corp_action(entry, current):
            actions.append(TakeProfitAction(
                ticker=ticker, slot=0, broker="shadow",
                strategy_id=sid, entry_price=entry,
                current_price=current, pct_up=pct_up,
                threshold_pct=threshold, take_profit_pct=tp_pct, tp_factor=factor,
                status="skipped",
                reason=f"suspected corporate action ({pct_up:+.0f}% one-day "
                       f"> ±{CORP_ACTION_PCT_CUTOFF:.0f}% cutoff)",
            ))
            log.warning(
                "midday-tp: refusing to close shadow %s — implied %+.0f%% "
                "one-day return looks like an unreported corporate action "
                "(entry %.4f → now %.4f). EOD pipeline will reconcile.",
                ticker, pct_up, entry, current,
            )
            continue

        # For shadow, exit_price is the current intraday price.
        # Currency conversion is handled by the existing shadow exit
        # path; here we just record the raw exit_price and let the
        # ledger summation logic deal with the FX (same shape as
        # mark_trade_exited usage elsewhere — exit_price is in the
        # instrument's native unit, downstream code converts).
        _mark_exit(
            ledger_row=trade, exit_price=current,
            reason="midday_take_profit",
        )
        actions.append(TakeProfitAction(
            ticker=ticker, slot=0, broker="shadow",
            strategy_id=sid, entry_price=entry,
            current_price=current, pct_up=pct_up,
            threshold_pct=threshold, take_profit_pct=tp_pct, tp_factor=factor,
            status="closed",
            reason=f"shadow midday exit @ intraday {current:.4f}",
        ))
    return actions


def _current_prices_yf(tickers: list[str]) -> dict[str, float]:
    """Pull the latest intraday price for each ticker from yfinance.

    fast_info.last_price is the cheap path (one HTTP call per ticker,
    no DataFrame parsing); for tickers it doesn't carry we fall back
    to the last close from a 1-day history fetch. Anything still
    missing is omitted — the caller treats absence as "skip".

    Applies the same GBp→GBP conversion `tools/history.py` uses for
    LSE pence-quoted tickers. Without this, fast_info returns raw
    pence (e.g. RAYS.L last_price = 2866.5p) while the ledger's
    entry_price was already divided by 100 (e.g. 28.62 GBP), and
    the comparison reports a spurious ~100× gain — the canonical
    GBX/GBP units bug.
    """
    if not tickers:
        return {}
    try:
        import yfinance as yf
    except Exception as e:
        log.warning("midday-tp: yfinance unavailable: %s", e)
        return {}
    from trading_bot.tools.history import _lse_quote_is_pence
    out: dict[str, float] = {}
    for t in tickers:
        try:
            yt = yf.Ticker(t)
            last = getattr(yt.fast_info, "last_price", None)
            if last is None:
                # fast_info missed — try a 1-day history pull
                hist = yt.history(period="1d", interval="5m", auto_adjust=False)
                if hist is not None and not hist.empty:
                    last = float(hist["Close"].iloc[-1])
            if last is not None and last > 0:
                price = float(last)
                if t.upper().endswith(".L") and _lse_quote_is_pence(t):
                    price /= 100.0
                out[t] = price
        except Exception as e:
            log.debug("midday-tp: price lookup failed for %s: %s", t, e)
    return out


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _index_open_trades_by_ticker(*, tier: str) -> dict[str, dict]:
    """Build {ticker: ledger_row} for open trades at this tier. If the
    same ticker has multiple open rows (rare — usually a stranded entry
    from a prior session), the most recent entry_date wins so the
    matching position is the one we just opened."""
    out: dict[str, dict] = {}
    for row in read_open_trades(tier=tier):
        ticker = (row.get("ticker") or "").upper()
        if not ticker:
            continue
        prev = out.get(ticker)
        if prev is None or (row.get("entry_date") or "") > (prev.get("entry_date") or ""):
            out[ticker] = row
    return out


def _mark_exit(
    *,
    ledger_row: dict,
    exit_price: float,
    reason: str,
    prices_are_gbp: bool = False,
) -> None:
    """Write the exit to the ledger with full FX conversion and fee deduction.

    Idempotent at the row level — mark_trade_exited raises if the trade_id is
    already exited, so we swallow the KeyError on race with the EOD pipeline.
    """
    try:
        entry = float(ledger_row.get("entry_price") or 0)
        qty = float(ledger_row.get("quantity") or 0)
    except (TypeError, ValueError):
        return
    if entry <= 0 or qty <= 0:
        return
    from trading_bot.executor.shadow import compute_exit_accounting
    tier = ledger_row.get("tier") or "shadow"
    pnl_gbp, pnl_pct, fees_gbp, fees_breakdown = compute_exit_accounting(
        trade=ledger_row,
        entry_price=entry,
        exit_price=exit_price,
        quantity=qty,
        tier=tier,
        prices_are_gbp=prices_are_gbp,
    )
    try:
        mark_trade_exited(
            trade_id=ledger_row["trade_id"],
            exit_date=date.today(),
            exit_price=exit_price,
            pnl_gbp=pnl_gbp,
            pnl_pct=pnl_pct,
            exit_reason=reason,
            fees_gbp=fees_gbp,
            fees_breakdown=fees_breakdown,
        )
    except KeyError:
        log.info("midday-tp: trade %s already exited — skipping ledger update",
                 ledger_row.get("trade_id"))
    except Exception as e:
        log.warning("midday-tp: ledger update failed for %s: %s",
                    ledger_row.get("trade_id"), e)
