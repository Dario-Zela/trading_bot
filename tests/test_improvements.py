"""Regression tests for the Dec-2026 reliability, accounting, evolution,
risk-control, and sizing improvements."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, timedelta

from trading_bot.dashboard.build import _build_global_overview
from trading_bot.meta import evolution as ev
from trading_bot.meta.metrics import StrategyMetrics
from trading_bot.state import halt as halt_mod
from trading_bot.strategy.base import StrategyConfig
from trading_bot.strategy.sizing import adjust_picks


# ---------------------------------------------------------------------------
# 1. Dashboard global_overview buckets by actual trade tier
# ---------------------------------------------------------------------------

def test_global_overview_buckets_by_actual_trade_tier():
    entries = [
        {
            "id": "strat-a",
            "region": "us",
            "tier": "alpaca-paper",  # current tier is paper
            "executed": [
                # Historical shadow win must stay in shadow_simulation
                {"tier": "shadow", "entry_date": "2026-11-01", "exit_date": "2026-11-01", "pnl_gbp": 1000.0, "fees_gbp": 0.0},
                # Actual Alpaca paper loss must land in real_broker
                {"tier": "alpaca-paper", "entry_date": "2026-12-01", "exit_date": "2026-12-01", "pnl_gbp": -100.0, "fees_gbp": 10.0},
            ],
        },
        {
            "id": "strat-b",
            "region": "us",
            "tier": "shadow",  # demoted back to shadow
            "executed": [
                # Historical Alpaca loss must STILL count in real_broker
                {"tier": "alpaca-paper", "entry_date": "2026-11-15", "exit_date": "2026-11-15", "pnl_gbp": -250.0, "fees_gbp": 15.0},
            ],
        },
    ]
    ov = _build_global_overview(entries, as_of_iso="2026-12-01")
    assert ov["real_broker"]["alltime_n_trades"] == 2
    assert ov["real_broker"]["alltime_pnl_gbp"] == -350.0
    assert ov["real_broker"]["alltime_fees_gbp"] == 25.0
    assert ov["real_broker"]["alltime_gross_pnl_gbp"] == -325.0
    assert ov["shadow_simulation"]["alltime_n_trades"] == 1
    assert ov["shadow_simulation"]["alltime_pnl_gbp"] == 1000.0


# ---------------------------------------------------------------------------
# 2. Evolution backstop, deactivation, tenure, slug sanitisation, Tier-2 gate
# ---------------------------------------------------------------------------

def test_backstop_skips_evolution_frozen_and_enforces_floor():
    configs = {
        "ml-challenger": {
            "id": "ml-challenger",
            "active": True,
            "evolution_frozen": True,
            "runs_in": [{"region": "uk-eu", "tier": "shadow"}],
        },
        "weak-shadow": {
            "id": "weak-shadow",
            "active": True,
            "runs_in": [{"region": "uk-eu", "tier": "shadow"}],
        },
    }
    metrics = {
        ("ml-challenger", "uk-eu"): StrategyMetrics(
            strategy_id="ml-challenger", region="uk-eu", window_days=28,
            window_start="", window_end="", n_trades=20, n_predictions_graded=500, ic=0.20,
        ),
        ("weak-shadow", "uk-eu"): StrategyMetrics(
            strategy_id="weak-shadow", region="uk-eu", window_days=28,
            window_start="", window_end="", n_trades=1, n_predictions_graded=300, ic=0.10,
        ),
    }
    # Frozen ml-challenger is skipped; weak-shadow fails min trades floor -> idle slot
    assert ev._pick_highest_ic_shadow("uk-eu", metrics, configs) is None

    # Once weak-shadow has >= BACKSTOP_MIN_TRADES it becomes eligible
    metrics[("weak-shadow", "uk-eu")].n_trades = ev.BACKSTOP_MIN_TRADES
    pick = ev._pick_highest_ic_shadow("uk-eu", metrics, configs)
    assert pick is not None and pick[0] == "weak-shadow"


def test_deactivate_clears_paper_slots(monkeypatch):
    written: dict = {}
    cleared_slots: list[int] = []
    monkeypatch.setattr(ev, "_write_config", lambda sid, cfg: written.update(cfg))
    monkeypatch.setattr(ev, "_try_clear_slot", lambda slot: (cleared_slots.append(slot), True)[1])

    cfg = {
        "id": "zombie",
        "active": True,
        "runs_in": [
            {"region": "us", "tier": "alpaca-paper", "alpaca_slot": 3, "tier2_candidate": True},
            {"region": "uk-eu", "tier": "trading212-paper", "t212_slot": 1},
        ],
    }
    res = ev._do_deactivate("zombie", cfg, "retiring")
    assert res.applied is True
    assert cfg["active"] is False
    assert cleared_slots == [3]
    assert cfg["runs_in"][0]["tier"] == "shadow"
    assert cfg["runs_in"][0]["alpaca_slot"] is None
    assert cfg["runs_in"][0]["tier2_candidate"] is False
    assert cfg["runs_in"][1]["tier"] == "shadow"
    assert cfg["runs_in"][1]["t212_slot"] is None


def test_demotion_respects_minimum_tenure_unless_severe_drawdown():
    recent = (date.today() - timedelta(days=5)).isoformat()
    entry = {"region": "us", "tier": "alpaca-paper", "promoted_at": recent}
    m = StrategyMetrics(
        strategy_id="s", region="us", window_days=28, window_start="", window_end="",
        n_trades=12, hit_rate=0.25, max_drawdown_pct=-3.0, n_predictions_graded=200,
    )
    assert ev._meets_demotion(m, entry) is False

    # Severe drawdown overrides tenure guard
    m.max_drawdown_pct = -8.5
    assert ev._meets_demotion(m, entry) is True


def test_sanitize_variant_id_truncates_long_slug():
    slug = ev._sanitize_variant_id("mean-reverter-gap-industry-neutral-overnight-regime")
    assert len(slug) <= 41
    assert ev._SAFE_VARIANT_ID_RE.match(slug)


def test_tier2_gates_require_real_paper_evidence(monkeypatch):
    monkeypatch.setattr(ev, "_write_config", lambda sid, cfg: None)
    shadow_entry = {"region": "us", "tier": "shadow"}
    res = ev._do_mark_tier2("s", "us", {}, shadow_entry, "shadow win", {"thesis": "t"})
    assert res.applied is False

    paper_entry = {"region": "us", "tier": "alpaca-paper"}
    m_small = StrategyMetrics(
        strategy_id="s", region="us", window_days=28, window_start="", window_end="",
        real_paper_n_trades=12, real_paper_pnl_gbp=200.0, real_paper_hit_rate=0.58,
        max_drawdown_pct=-2.0, n_predictions_graded=500, ic=0.12,
    )
    ok, _ = ev._meets_tier2_request(m_small, paper_entry)
    assert ok is False

    m_ready = StrategyMetrics(
        strategy_id="s", region="us", window_days=28, window_start="", window_end="",
        real_paper_n_trades=35, real_paper_pnl_gbp=650.0, real_paper_hit_rate=0.54,
        max_drawdown_pct=-3.2, n_predictions_graded=600, ic=0.14,
    )
    ok, _ = ev._meets_tier2_request(m_ready, paper_entry)
    assert ok is True


# ---------------------------------------------------------------------------
# 3. Cumulative drawdown kill switch & throttling
# ---------------------------------------------------------------------------

def test_cumulative_drawdown_throttles_and_halts(tmp_path, monkeypatch):
    monkeypatch.setattr("trading_bot.state.paths.STATE_ROOT", tmp_path)
    monkeypatch.setattr(halt_mod, "STATE_ROOT", tmp_path)
    today = date(2026, 12, 7)

    # Series of small daily losses summing to -£700 on £10k capital (-7% DD)
    # Single day is only -1% (well above -3% 1-day limit), so triggers warning scale 0.5
    rows = [
        {"tier": "alpaca-paper", "exit_date": (today - timedelta(days=i)).isoformat(), "pnl_gbp": -100.0}
        for i in range(1, 8)
    ]
    (tmp_path / "ledger.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")

    assert halt_mod.evaluate_and_set_halt(today, total_live_capital_gbp=10_000.0) is None
    assert halt_mod.drawdown_size_scale(today, total_live_capital_gbp=10_000.0) == 0.5

    # Add 4 more days (-£1,100 total = -11% DD) -> trips hard cumulative halt
    rows += [
        {"tier": "alpaca-paper", "exit_date": (today - timedelta(days=i)).isoformat(), "pnl_gbp": -100.0}
        for i in range(8, 12)
    ]
    (tmp_path / "ledger.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")

    rec = halt_mod.evaluate_and_set_halt(today, total_live_capital_gbp=10_000.0)
    assert rec is not None and rec.halted is True
    assert "drawdown" in rec.reason.lower()


# ---------------------------------------------------------------------------
# 4. Cost gate horizon math & UK LSE stamp-duty 5-day floor
# ---------------------------------------------------------------------------

@dataclass
class _Cand:
    ticker: str
    close: float
    sma_20: float
    atr_14: float


def test_cost_gate_amortizes_cost_over_hold_days_and_enforces_lse_floor(monkeypatch):
    monkeypatch.setattr(
        "trading_bot.strategy.sizing.estimate_round_trip_cost_pct",
        lambda **kw: {"total_pct": 0.005},  # 0.5% round-trip cost
    )
    monkeypatch.setattr(
        "trading_bot.state.trail_exits.load_recent_trail_exits",
        lambda days=3: {},
    )
    cfg = StrategyConfig(
        id="test", display_name="Test", description="", implementation="llm",
        active=True, tier="shadow", region="uk-eu", capital_gbp=10_000.0,
        max_positions=5, max_position_pct=30.0, min_position_gbp=50.0,
        use_stops=True, use_take_profits=True, cost_gate_multiplier=3.0, hold_days=3,
    )
    # 3.0 × 0.5% = 1.5% threshold.
    # A 1.0% 1-day forecast fails for 1d, but for an LSE share (auto-enforced 5d hold),
    # 1.0% * sqrt(5) = 2.24% >= 1.5% -> passes with hold_days=5!
    picks_raw = [{"ticker": "AZN.L", "allocation_pct": 20.0, "hold_days": 1}]
    cands = [_Cand(ticker="AZN.L", close=100.0, sma_20=100.0, atr_14=2.0)]
    preds = {"AZN.L": {"predicted_return_pct": 1.0}}

    out, adjs = adjust_picks(picks_raw, candidates=cands, predictions=preds, cfg=cfg)
    assert len(out) == 1
    assert out[0]["hold_days"] == 5
    assert adjs[0].dropped is False
    assert adjs[0].hold_days == 5


# ---------------------------------------------------------------------------
# 5. Health check invariants
# ---------------------------------------------------------------------------

def test_health_check_detects_slot_invariants(tmp_path, monkeypatch):
    import importlib.util
    import sys
    spec = importlib.util.spec_from_file_location("health_check", "scripts/health_check.py")
    assert spec and spec.loader
    hc = importlib.util.module_from_spec(spec)
    sys.modules["health_check"] = hc
    spec.loader.exec_module(hc)

    sdir = tmp_path / "strategies"
    (sdir / "zombie").mkdir(parents=True)
    (sdir / "zombie" / "config.yaml").write_text(
        "id: zombie\nactive: false\nruns_in:\n  - {region: us, tier: alpaca-paper, alpaca_slot: 3}\n"
    )
    (sdir / "frozen-one").mkdir(parents=True)
    (sdir / "frozen-one" / "config.yaml").write_text(
        "id: frozen-one\nactive: true\nevolution_frozen: true\nruns_in:\n  - {region: uk-eu, tier: trading212-paper, t212_slot: 1}\n"
    )
    monkeypatch.setattr("trading_bot.strategy.registry._strategies_dir", lambda: sdir)

    findings = hc._check_slot_invariants()
    assert len(findings) == 2
    assert all(f.severity == "error" for f in findings)
