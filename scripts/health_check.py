"""Phase 9F — nightly bot-health check.

Flags anything that looks wrong without scrolling through GH Actions
manually. Sends a single summary email if there's anything to flag;
silent if all good.

Checks:
- Recent workflow runs that failed
- Ledger staleness (no new entries / exits in N days vs expected)
- Predictions log corruption (unparseable JSONL rows)
- Halt file state (Phase 8F)
- State directory growth (Phase 7 archive sanity)

Run by `.github/workflows/health-check.yml` daily.
"""
from __future__ import annotations

import argparse
import gzip
import json
import logging
import os
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests

from trading_bot.state.paths import STATE_ROOT, ledger_path, predictions_path


log = logging.getLogger("health_check")


@dataclass
class HealthFinding:
    severity: str          # "info" | "warning" | "error"
    category: str          # short label
    message: str           # one-line human-readable

    def __str__(self) -> str:
        icon = {"error": "🔴", "warning": "🟡", "info": "🔵"}.get(self.severity, "•")
        return f"{icon} [{self.category}] {self.message}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Nightly bot-health check.")
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "Dario-Zela/trading_bot"))
    parser.add_argument("--ledger-stale-days", type=int, default=3,
                        help="Warn if the ledger has no new entries in this many days "
                        "(default 3; Mon-Fri only).")
    parser.add_argument("--send-email", action="store_true",
                        help="Send a summary email if findings exist. Without this flag, "
                        "just print findings to stdout.")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-7s %(message)s")

    findings: list[HealthFinding] = []
    findings.extend(_check_workflow_failures(args.repo))
    findings.extend(_check_ledger_staleness(args.ledger_stale_days))
    findings.extend(_check_paper_tier_staleness())
    findings.extend(_check_slot_invariants())
    findings.extend(_check_stranded_open_trades())
    findings.extend(_check_shadow_integrity())
    findings.extend(_check_predictions_corruption())
    findings.extend(_check_halt_state())
    findings.extend(_check_state_growth())
    findings.extend(_check_git_file_sizes())
    findings.extend(_check_prediction_archive())

    if not findings:
        print("All clear — no health findings.")
        return 0

    print(f"\nHealth findings: {len(findings)} (severity counts: "
          f"{sum(1 for f in findings if f.severity == 'error')} error, "
          f"{sum(1 for f in findings if f.severity == 'warning')} warning, "
          f"{sum(1 for f in findings if f.severity == 'info')} info)\n")
    for f in findings:
        print(f)
    print()

    if args.send_email:
        _send_summary_email(findings)

    # Exit non-zero only on errors so warnings don't fail the CI job
    if any(f.severity == "error" for f in findings):
        return 1
    return 0


# ---------------------------------------------------------------------------
# Individual checks
# ---------------------------------------------------------------------------

def _check_workflow_failures(repo: str) -> list[HealthFinding]:
    """Query GitHub's API for workflow runs in the last 24h. Flag any
    failed / cancelled runs (excluding manual-cancel workflows like
    midday-trail when nothing was queued)."""
    out: list[HealthFinding] = []
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        out.append(HealthFinding("info", "workflows",
            "GITHUB_TOKEN not set — workflow-status check skipped"))
        return out
    cutoff = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()
    try:
        r = requests.get(
            f"https://api.github.com/repos/{repo}/actions/runs",
            params={"created": f">={cutoff[:10]}", "per_page": 50},
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=15,
        )
    except requests.RequestException as e:
        out.append(HealthFinding("warning", "workflows", f"API fetch failed: {e}"))
        return out
    if not r.ok:
        out.append(HealthFinding("warning", "workflows", f"API returned {r.status_code}: {r.text[:120]}"))
        return out
    body = r.json() or {}
    runs = body.get("workflow_runs") or []
    bad = [run for run in runs if run.get("conclusion") in ("failure", "cancelled", "timed_out")]
    # Don't flag pages-build-deployment churn or our own midday-trail
    # cancellation patterns. Also exclude the health-check workflow
    # itself: it exits 1 when it finds errors, which then gets counted
    # as a failure by the next run — a self-perpetuating loop where
    # one bad day pins the bot as "unhealthy" indefinitely.
    bad = [
        run for run in bad
        if "pages-build" not in (run.get("name") or "")
        and (run.get("name") or "").strip().lower() != "health check"
    ]
    if bad:
        names = ", ".join(sorted({run.get("name", "?") for run in bad}))
        out.append(HealthFinding(
            "error", "workflows",
            f"{len(bad)} failed/cancelled runs in last 24h: {names}",
        ))
    return out


def _check_ledger_staleness(threshold_days: int) -> list[HealthFinding]:
    """Most recent entry_date in the ledger; warn if older than threshold."""
    p = ledger_path()
    if not p.exists():
        return [HealthFinding("info", "ledger", "ledger.jsonl not yet created")]
    latest_iso: str = ""
    try:
        with p.open() as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                ed = rec.get("entry_date", "")
                if ed and ed > latest_iso:
                    latest_iso = ed
    except OSError as e:
        return [HealthFinding("error", "ledger", f"could not read ledger: {e}")]
    if not latest_iso:
        return [HealthFinding("warning", "ledger", "no entries in ledger")]
    try:
        latest = date.fromisoformat(latest_iso)
    except ValueError:
        return [HealthFinding("warning", "ledger", f"latest entry_date unparseable: {latest_iso}")]
    age = (date.today() - latest).days
    if age > threshold_days:
        return [HealthFinding(
            "warning", "ledger",
            f"most recent entry was {age} days ago ({latest_iso}); expected ≤ {threshold_days}",
        )]
    return []


def _check_predictions_corruption() -> list[HealthFinding]:
    """Flag unparseable rows in the prediction stores: the primary flat file
    (state/predictions.jsonl — drives IC / metrics / the demotion gate, and
    is rewritten in place by reflection so most at risk of a torn write) plus
    the per-source files under state/predictions/ (news, macro)."""
    out: list[HealthFinding] = []
    files = [predictions_path()] + sorted((STATE_ROOT / "predictions").glob("*.jsonl"))
    for p in files:
        if not p.exists():
            continue
        bad_lines = 0
        try:
            with p.open() as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        json.loads(line)
                    except json.JSONDecodeError:
                        bad_lines += 1
        except OSError as e:
            out.append(HealthFinding("error", "predictions",
                f"{p.name}: could not read ({e})"))
            continue
        if bad_lines:
            out.append(HealthFinding("error", "predictions",
                f"{p.name}: {bad_lines} unparseable rows"))
    return out


def _check_halt_state() -> list[HealthFinding]:
    """Surface kill-switch state. Halted = error severity so it's prominent
    in the email."""
    try:
        from trading_bot.state.halt import is_halted
        halted, rec = is_halted()
    except Exception as e:
        return [HealthFinding("warning", "kill-switch", f"halt check failed: {e}")]
    if halted:
        reason = (rec.reason if rec else "(no record)")[:200]
        return [HealthFinding("error", "kill-switch",
            f"KILL SWITCH ENGAGED — live-tier entries blocked. Reason: {reason}")]
    return []


def _check_state_growth() -> list[HealthFinding]:
    """Sanity-check on docs/state size. If docs/news has > 365 day-dirs,
    archive-trim hasn't run for a year."""
    out: list[HealthFinding] = []
    news_dir = Path("docs") / "news"
    if news_dir.exists():
        n_dirs = sum(1 for c in news_dir.iterdir() if c.is_dir())
        if n_dirs > 200:
            out.append(HealthFinding(
                "warning", "archive",
                f"docs/news has {n_dirs} edition dirs — archive-trim may need attention",
            ))
    macro_dir = Path("docs") / "macro"
    if macro_dir.exists():
        n_dirs = sum(1 for c in macro_dir.iterdir() if c.is_dir())
        if n_dirs > 60:
            out.append(HealthFinding(
                "warning", "archive",
                f"docs/macro has {n_dirs} edition dirs — archive-trim may need attention",
            ))
    return out


# GitHub hard-rejects any pushed file over 100 MB and warns at 50 MB.
# When state/predictions.jsonl and docs/data.json crossed that line in
# August 2026, every pipeline push was rejected for 11 days — the runs
# looked like they worked, then silently threw their state away, and the
# only symptom was the dashboard going stale. Catch it at 60 MB, while
# there is still a week of headroom to act.
_GH_HARD_LIMIT_BYTES = 100 * 1000 * 1000
_SIZE_WARN_BYTES = 60 * 1000 * 1000
_SIZE_ERROR_BYTES = 90 * 1000 * 1000


def _check_git_file_sizes() -> list[HealthFinding]:
    """Flag tracked files approaching GitHub's 100 MB per-file push limit."""
    out: list[HealthFinding] = []
    try:
        tracked = subprocess.run(
            ["git", "ls-files", "-z"],
            capture_output=True, text=True, timeout=60, check=True,
        ).stdout.split("\0")
    except (OSError, subprocess.SubprocessError) as e:
        log.warning("could not list tracked files: %s", e)
        return out

    for rel in tracked:
        if not rel:
            continue
        try:
            size = Path(rel).stat().st_size
        except OSError:
            continue
        if size < _SIZE_WARN_BYTES:
            continue
        mb = size / 1e6
        if size >= _SIZE_ERROR_BYTES:
            out.append(HealthFinding(
                "error", "file-size",
                f"{rel} is {mb:.0f} MB — at or near GitHub's 100 MB limit; "
                f"pushes will start being rejected. Run "
                f"scripts/trim_predictions_ledger.py / check the archive-trim job.",
            ))
        else:
            out.append(HealthFinding(
                "warning", "file-size",
                f"{rel} is {mb:.0f} MB — approaching GitHub's 100 MB push limit",
            ))
    return out


def _check_prediction_archive() -> list[HealthFinding]:
    """Verify every cold-storage shard is readable and internally valid.
    A corrupt shard is silent data loss — nothing else reads far enough
    back to notice."""
    out: list[HealthFinding] = []
    try:
        from trading_bot.state import predictions_archive as pa
    except ImportError:
        return out

    months = pa.shard_months()
    if not months:
        return out

    total = 0
    for month in months:
        try:
            n = sum(1 for _ in pa.iter_shard(month))
        except (OSError, EOFError, gzip.BadGzipFile) as e:
            out.append(HealthFinding(
                "error", "predictions-archive",
                f"shard {month} is unreadable ({e.__class__.__name__}) — archived history is at risk",
            ))
            continue
        if n == 0:
            out.append(HealthFinding(
                "warning", "predictions-archive",
                f"shard {month} decompressed to 0 rows",
            ))
        total += n

    watermark = pa.read_watermark()
    if months and not watermark:
        out.append(HealthFinding(
            "warning", "predictions-archive",
            f"{len(months)} shard(s) on disk but no watermark — smart-merge cannot "
            "reject resurrected rows, so the hot ledger may re-inflate",
        ))
    else:
        out.append(HealthFinding(
            "info", "predictions-archive",
            f"{len(months)} shard(s), {total} archived rows, watermark {watermark}",
        ))
    return out


def _iter_ledger_rows() -> list[dict]:
    p = ledger_path()
    if not p.exists():
        return []
    rows: list[dict] = []
    for line in p.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return rows


def _check_slot_invariants() -> list[HealthFinding]:
    """Flag inactive or evolution_frozen strategies holding real paper-broker slots."""
    out: list[HealthFinding] = []
    try:
        import yaml
        from trading_bot.strategy.registry import _strategies_dir
    except Exception:
        return out

    paper_tiers = {"alpaca-paper", "trading212-paper", "t212-live"}
    for path in sorted(_strategies_dir().glob("*/config.yaml")):
        try:
            cfg = yaml.safe_load(path.read_text()) or {}
        except Exception:
            continue
        sid = cfg.get("id") or path.parent.name
        active = bool(cfg.get("active", True))
        frozen = bool(cfg.get("evolution_frozen", False))
        entries = cfg.get("runs_in") if isinstance(cfg.get("runs_in"), list) else [cfg]
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            tier = (entry.get("tier") or "shadow").lower()
            region = entry.get("region") or "us"
            has_slot = entry.get("alpaca_slot") is not None or entry.get("t212_slot") is not None
            if (tier in paper_tiers or has_slot) and not active:
                out.append(HealthFinding(
                    "error", "slot-invariant",
                    f"{sid}@{region} is active=false yet holds tier={tier} "
                    f"(alpaca_slot={entry.get('alpaca_slot')}, t212_slot={entry.get('t212_slot')})",
                ))
            if (tier in paper_tiers or has_slot) and frozen:
                out.append(HealthFinding(
                    "error", "slot-invariant",
                    f"{sid}@{region} is evolution_frozen=true yet holds tier={tier} "
                    "— evolution cannot demote it if dormant",
                ))
    return out


def _check_paper_tier_staleness(max_idle_calendar_days: int = 14) -> list[HealthFinding]:
    """Warn if an active real paper-broker tier (Alpaca / T212) has had 0 closed
    trades for longer than `max_idle_calendar_days` while slots are assigned."""
    out: list[HealthFinding] = []
    try:
        import yaml
        from trading_bot.strategy.registry import _strategies_dir
    except Exception:
        return out

    active_paper_tiers: set[str] = set()
    for path in _strategies_dir().glob("*/config.yaml"):
        try:
            cfg = yaml.safe_load(path.read_text()) or {}
        except Exception:
            continue
        if not cfg.get("active", True):
            continue
        entries = cfg.get("runs_in") if isinstance(cfg.get("runs_in"), list) else [cfg]
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            tier = (entry.get("tier") or "shadow").lower()
            if tier in ("alpaca-paper", "trading212-paper"):
                active_paper_tiers.add(tier)

    if not active_paper_tiers:
        return out

    rows = _iter_ledger_rows()
    today = date.today()
    for tier in sorted(active_paper_tiers):
        exits = [
            r.get("exit_date") for r in rows
            if (r.get("tier") or "").lower() == tier
            and r.get("exit_date")
            and r.get("exit_reason") not in ("cancelled", "cleared")
        ]
        if not exits:
            out.append(HealthFinding(
                "warning", "paper-staleness",
                f"{tier} has active slot(s) configured but 0 filled closed trades ever",
            ))
            continue
        latest = max(exits)
        try:
            gap = (today - date.fromisoformat(latest)).days
        except ValueError:
            continue
        if gap > max_idle_calendar_days:
            out.append(HealthFinding(
                "warning", "paper-staleness",
                f"{tier} has had 0 filled closed trades for {gap} days (last exit {latest})",
            ))
    return out


def _check_stranded_open_trades(grace_days: int = 3) -> list[HealthFinding]:
    """Warn when open ledger positions are past target_exit_date + grace_days."""
    out: list[HealthFinding] = []
    cutoff = (date.today() - timedelta(days=grace_days)).isoformat()
    stranded = [
        r for r in _iter_ledger_rows()
        if not r.get("exit_date")
        and (r.get("target_exit_date") or r.get("entry_date") or "") < cutoff
    ]
    if stranded:
        sample = ", ".join(
            f"{r.get('ticker')}({r.get('tier')},{r.get('entry_date')})"
            for r in stranded[:5]
        )
        out.append(HealthFinding(
            "warning", "stranded-open",
            f"{len(stranded)} open ledger row(s) are >{grace_days}d past target_exit_date: {sample}",
        ))
    return out


def _check_shadow_integrity(lookback_days: int = 14) -> list[HealthFinding]:
    """Catch shadow simulator regressions: stale entry==exit bars or £0 fees."""
    out: list[HealthFinding] = []
    try:
        from trading_bot.executor.shadow import SHADOW_V2_CUTOVER_DATE
    except Exception:
        SHADOW_V2_CUTOVER_DATE = "2026-12-07"
    cutoff = max(
        (date.today() - timedelta(days=lookback_days)).isoformat(),
        SHADOW_V2_CUTOVER_DATE,
    )
    rows = [
        r for r in _iter_ledger_rows()
        if (r.get("tier") or "").lower() == "shadow"
        and r.get("exit_date")
        and (r.get("entry_date") or "") >= cutoff
        and r.get("exit_reason") not in ("cancelled", "cleared", "corporate_action_voided")
    ]
    if len(rows) < 5:
        return out

    sched = [r for r in rows if r.get("exit_reason") == "scheduled"]
    if len(sched) >= 5:
        same_px = sum(1 for r in sched if r.get("entry_price") == r.get("exit_price"))
        ratio = same_px / len(sched)
        if ratio > 0.15:
            out.append(HealthFinding(
                "warning", "shadow-integrity",
                f"{same_px}/{len(sched)} ({ratio*100:.0f}%) recent shadow scheduled exits "
                "have entry_price == exit_price (possible stale bar regression)",
            ))

    zero_fee = sum(
        1 for r in rows
        if float(r.get("fees_gbp") or 0.0) == 0.0
        and (r.get("currency") or "USD").upper() != "GBP"
    )
    if zero_fee > 0:
        out.append(HealthFinding(
            "warning", "shadow-integrity",
            f"{zero_fee}/{len(rows)} recent non-GBP shadow exits recorded fees_gbp == 0.0",
        ))
    return out


# ---------------------------------------------------------------------------
# Email
# ---------------------------------------------------------------------------

def _send_summary_email(findings: list[HealthFinding]) -> None:
    """Email a single summary if any findings exist."""
    try:
        from trading_bot.notify.email import send_summary_email, _escape
    except Exception as e:
        log.warning("email helpers unavailable: %s", e)
        return

    severity_count = {
        "error": sum(1 for f in findings if f.severity == "error"),
        "warning": sum(1 for f in findings if f.severity == "warning"),
        "info": sum(1 for f in findings if f.severity == "info"),
    }
    icon = "🔴" if severity_count["error"] else ("🟡" if severity_count["warning"] else "🔵")
    subject = (
        f"[trading-bot] Health {icon} — "
        f"{severity_count['error']}E / {severity_count['warning']}W / {severity_count['info']}I"
    )

    lines = ["Bot-health check found these:\n"]
    for f in findings:
        lines.append(f"  - {f.severity.upper():<7} [{f.category}] {f.message}")
    text_body = "\n".join(lines)

    rows_html = "".join(
        f'<tr>'
        f'<td style="padding:4px 10px;font-size:11px;letter-spacing:0.05em;text-transform:uppercase;color:{_severity_color(f.severity)};font-weight:700;">{f.severity}</td>'
        f'<td style="padding:4px 10px;font-size:13px;color:#374151;"><strong>{_escape(f.category)}</strong></td>'
        f'<td style="padding:4px 10px;font-size:13px;color:#111827;">{_escape(f.message)}</td>'
        f'</tr>'
        for f in findings
    )
    html_body = f"""<!DOCTYPE html><html lang="en"><body style="margin:0;padding:0;background:#f3f4f6;font-family:-apple-system,Segoe UI,Roboto,sans-serif;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#f3f4f6;padding:20px 0;">
<tr><td align="center"><table role="presentation" width="640" cellpadding="0" cellspacing="0" border="0" style="background:#ffffff;border-radius:10px;box-shadow:0 1px 3px rgba(0,0,0,0.06);">
<tr><td style="padding:24px 28px 8px;border-bottom:1px solid #e5e7eb;">
<div style="font-size:11px;text-transform:uppercase;letter-spacing:0.05em;color:#6b7280;font-weight:600;">Bot health</div>
<div style="font-size:20px;font-weight:700;color:#111827;letter-spacing:-0.01em;margin-top:4px;">{icon} {len(findings)} finding(s)</div>
</td></tr>
<tr><td style="padding:16px 28px 24px;font-size:13px;color:#374151;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{rows_html}</table>
</td></tr>
<tr><td style="padding:18px 28px 22px;border-top:1px solid #e5e7eb;background:#fafafa;font-size:11px;color:#9ca3af;">
Auto-generated by the nightly health check.
</td></tr>
</table></td></tr></table></body></html>"""
    try:
        send_summary_email(subject=subject, body_text=text_body, body_html=html_body)
        log.info("Sent health summary email (%d findings)", len(findings))
    except Exception as e:
        log.warning("Health email send failed: %s", e)


def _severity_color(sev: str) -> str:
    return {"error": "#dc2626", "warning": "#b45309", "info": "#6b7280"}.get(sev, "#6b7280")


if __name__ == "__main__":
    sys.exit(main())
