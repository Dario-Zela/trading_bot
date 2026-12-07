"""Phase 8F — daily-loss kill switch.

A simple file-based gate at `state/halt.json`. When yesterday's
live-tier P&L is materially negative, the entry pass for today writes
this file and refuses to open new positions on any live-tier
strategy. Existing positions still exit on schedule (we don't trap
ourselves in losing trades; we just stop *adding* new ones).

Manual unhalt: delete the file (locally) or via a PR. The dashboard
surfaces halt status so it's not silent.

Threshold is conservative by default (-3% of total live capital) — it
catches news-shock days while leaving normal volatility alone.
"""
from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass
from datetime import date, datetime, timezone
from pathlib import Path

from trading_bot.state.paths import STATE_ROOT

log = logging.getLogger(__name__)


# Default threshold: halt if yesterday's live-tier P&L < -3% of capital
DEFAULT_LOSS_THRESHOLD_PCT = -3.0
# Cumulative rolling peak-to-trough live drawdown breakers
CUMULATIVE_WARN_DRAWDOWN_PCT = -6.0   # halve position sizing
CUMULATIVE_HALT_DRAWDOWN_PCT = -10.0  # hard halt new live entries
DRAWDOWN_LOOKBACK_DAYS = 28
# Tiers that count as "live" for the kill switch. shadow is excluded —
# it's a simulation, not real money risk.
LIVE_TIERS = {"alpaca-paper", "trading212-paper", "t212-live"}


@dataclass
class HaltRecord:
    halted: bool
    reason: str
    set_at: str
    yesterday_pnl_gbp: float
    yesterday_pnl_pct: float
    capital_gbp: float


def halt_path() -> Path:
    return STATE_ROOT / "halt.json"


def _halt_history_path() -> Path:
    return STATE_ROOT / "halt_history.jsonl"


def _append_halt_event(event: dict) -> None:
    """Phase 10B — append a halt set/clear event to the history log so
    the weekly evolution agent can see how often the bot has tripped."""
    p = _halt_history_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    try:
        with p.open("a") as f:
            f.write(json.dumps(event) + "\n")
    except OSError as e:
        log.warning("halt_history write failed: %s", e)


def load_halt_history(*, days: int = 14) -> list[dict]:
    """Read recent halt events for the evolution agent."""
    p = _halt_history_path()
    if not p.exists():
        return []
    from datetime import timedelta
    cutoff = (date.today() - timedelta(days=days)).isoformat()
    out: list[dict] = []
    try:
        with p.open() as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    ev = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if (ev.get("at") or "")[:10] >= cutoff:
                    out.append(ev)
    except OSError:
        return []
    return out


def is_halted() -> tuple[bool, HaltRecord | None]:
    """Return (halted, record). Empty/missing file → not halted."""
    p = halt_path()
    if not p.exists():
        return False, None
    try:
        data = json.loads(p.read_text())
    except json.JSONDecodeError:
        log.warning("halt.json is corrupt — treating as halted to be safe")
        return True, None
    halted = bool(data.get("halted", False))
    rec = None
    # Phase 10C — robust to schema drift: explicit per-field defaults.
    from dataclasses import fields as _fields, MISSING
    try:
        kwargs = {}
        for f in _fields(HaltRecord):
            if f.name in data:
                kwargs[f.name] = data[f.name]
            elif f.default is not MISSING:
                kwargs[f.name] = f.default
            elif f.default_factory is not MISSING:    # type: ignore[misc]
                kwargs[f.name] = f.default_factory()
            else:
                kwargs[f.name] = "" if f.type is str else 0
        rec = HaltRecord(**kwargs)
    except Exception:
        pass
    return halted, rec


def evaluate_and_set_halt(
    today: date,
    *,
    total_live_capital_gbp: float,
    threshold_pct: float = DEFAULT_LOSS_THRESHOLD_PCT,
    cumulative_halt_pct: float = CUMULATIVE_HALT_DRAWDOWN_PCT,
) -> HaltRecord | None:
    """Check yesterday's single-day live P&L AND rolling 28-day peak-to-trough
    live drawdown. Trips state/halt.json if either breaches its threshold."""
    existing_halted, _ = is_halted()
    if existing_halted:
        log.warning("Kill switch already engaged; entry will skip live-tier strategies")
        return None

    if total_live_capital_gbp <= 0:
        return None

    yesterday_pnl = _yesterday_live_pnl(today)
    pnl_pct = (yesterday_pnl / total_live_capital_gbp) * 100.0
    dd_gbp, dd_pct = _rolling_live_drawdown(today, total_live_capital_gbp)

    trigger_reason: str | None = None
    if pnl_pct <= threshold_pct:
        trigger_reason = (
            f"Yesterday's live-tier P&L of £{yesterday_pnl:+,.2f} "
            f"({pnl_pct:+.2f}%) breached the {threshold_pct:.1f}% single-day loss "
            f"threshold. Entry halted for live-tier strategies. Resolve "
            f"by reviewing the day and deleting state/halt.json."
        )
    elif dd_pct <= cumulative_halt_pct:
        trigger_reason = (
            f"Rolling {DRAWDOWN_LOOKBACK_DAYS}d live-tier drawdown of £{dd_gbp:+,.2f} "
            f"({dd_pct:+.2f}%) breached the {cumulative_halt_pct:.1f}% cumulative "
            f"drawdown threshold. Entry halted for live-tier strategies. Resolve "
            f"by reviewing recent fills and deleting state/halt.json."
        )

    if trigger_reason:
        rec = HaltRecord(
            halted=True,
            reason=trigger_reason,
            set_at=datetime.now(timezone.utc).isoformat(),
            yesterday_pnl_gbp=round(yesterday_pnl, 2),
            yesterday_pnl_pct=round(pnl_pct, 3),
            capital_gbp=round(total_live_capital_gbp, 2),
        )
        halt_path().write_text(json.dumps(asdict(rec), indent=2))
        _append_halt_event({
            "type": "set",
            "at": rec.set_at,
            "yesterday_pnl_gbp": rec.yesterday_pnl_gbp,
            "yesterday_pnl_pct": rec.yesterday_pnl_pct,
            "rolling_dd_pct": round(dd_pct, 3),
            "reason": rec.reason,
        })
        log.error("KILL SWITCH ENGAGED: %s", rec.reason)
        return rec

    log.info(
        "Kill-switch check: yesterday %+.2f%% (limit %+.2f%%), %dd DD %+.2f%% (limit %+.2f%%) — OK",
        pnl_pct, threshold_pct, DRAWDOWN_LOOKBACK_DAYS, dd_pct, cumulative_halt_pct,
    )
    return None


def drawdown_size_scale(
    today: date,
    *,
    total_live_capital_gbp: float,
    warn_pct: float = CUMULATIVE_WARN_DRAWDOWN_PCT,
) -> float:
    """Return 0.5 when rolling live drawdown is in the warning band (<= -6%),
    otherwise 1.0. Lets the bot throttle risk automatically before hard halt."""
    if total_live_capital_gbp <= 0:
        return 1.0
    _, dd_pct = _rolling_live_drawdown(today, total_live_capital_gbp)
    if dd_pct <= warn_pct:
        log.warning(
            "Rolling %dd live drawdown %.2f%% <= %.1f%% — halving live position sizes",
            DRAWDOWN_LOOKBACK_DAYS, dd_pct, warn_pct,
        )
        return 0.5
    return 1.0


def _rolling_live_drawdown(
    today: date,
    total_live_capital_gbp: float,
    lookback_days: int = DRAWDOWN_LOOKBACK_DAYS,
) -> tuple[float, float]:
    """Peak-to-trough drawdown (GBP, %) over closed live-tier trades in the window."""
    from datetime import timedelta
    from trading_bot.state.paths import ledger_path
    p = ledger_path()
    if not p.exists() or total_live_capital_gbp <= 0:
        return 0.0, 0.0
    cutoff = (today - timedelta(days=lookback_days)).isoformat()
    iso_today = today.isoformat()
    rows: list[tuple[str, float]] = []
    with p.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            ed = rec.get("exit_date")
            if not ed or ed < cutoff or ed >= iso_today:
                continue
            if rec.get("tier") not in LIVE_TIERS:
                continue
            if rec.get("exit_reason") in ("cancelled", "cleared"):
                continue
            rows.append((ed, float(rec.get("pnl_gbp") or 0.0)))
    if not rows:
        return 0.0, 0.0
    rows.sort(key=lambda x: x[0])
    cum = peak = max_dd = 0.0
    for _, pnl in rows:
        cum += pnl
        peak = max(peak, cum)
        max_dd = min(max_dd, cum - peak)
    return round(max_dd, 2), round((max_dd / total_live_capital_gbp) * 100.0, 3)


def _yesterday_live_pnl(today: date) -> float:
    """Sum pnl_gbp (net of fees) across all live-tier ledger rows that
    exited yesterday or the most recent prior trading day."""
    from trading_bot.state.paths import ledger_path
    p = ledger_path()
    if not p.exists():
        return 0.0
    iso_today = today.isoformat()
    # Find the most recent prior exit_date (yesterday in the
    # calendar-trading-day sense — skips weekends/holidays)
    seen_dates = set()
    rows = []
    with p.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            ed = rec.get("exit_date")
            if not ed or ed >= iso_today:
                continue
            if rec.get("tier") not in LIVE_TIERS:
                continue
            seen_dates.add(ed)
            rows.append(rec)
    if not seen_dates:
        return 0.0
    last_day = max(seen_dates)
    return sum(float(r.get("pnl_gbp") or 0) for r in rows if r.get("exit_date") == last_day)


def clear_halt() -> None:
    """Manual / scripted unhalt. Removes the halt file."""
    p = halt_path()
    if p.exists():
        p.unlink()
        _append_halt_event({
            "type": "clear",
            "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        })
        log.info("Kill switch cleared (halt.json removed)")
