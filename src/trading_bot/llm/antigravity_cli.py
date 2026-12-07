"""Subprocess wrapper around the Antigravity CLI (`agy`) for Gemini models.

Uses your signed-in Google / Antigravity account (OS keyring — no API key
required). Locally, `agy` reuses your existing interactive sign-in; in GitHub
Actions without an API key, run workflows on a self-hosted runner that is
signed into `agy` (or optionally configure GCP ADC via `AGY_ADC_AUTH=true`).

Prompts are sent over stdin via `--input-format stream-json --output-format
stream-json` so large strategy/news prompts never hit OS argv length limits.
"""
from __future__ import annotations

import json
import logging
import os
import shutil
import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from trading_bot.llm.claude_code import ClaudeCodeResult

log = logging.getLogger(__name__)

# Default Antigravity Gemini model slugs per Claude tier.
# Override via GEMINI_MODEL_SONNET / GEMINI_MODEL_HAIKU / GEMINI_MODEL_OPUS.
_DEFAULT_SONNET_MODEL = "gemini-4-neon-medium"
_DEFAULT_HAIKU_MODEL = "gemini-4-hydrogen-low"
_DEFAULT_OPUS_MODEL = "gemini-4-neon-high"


def _agy_config_dir() -> Path:
    return Path.home() / ".gemini" / "antigravity-cli"


def _find_agy_bin() -> str | None:
    """Locate the `agy` executable via env override, PATH, or default install dir."""
    explicit = os.environ.get("AGY_CLI_BIN")
    if explicit:
        return explicit
    found = shutil.which("agy")
    if found:
        return found
    default_path = Path.home() / ".local" / "bin" / "agy"
    if default_path.is_file() and os.access(default_path, os.X_OK):
        return str(default_path)
    return None


def is_gemini_configured() -> bool:
    """True when `agy` is installed and has a local signed-in session (or ADC)."""
    if not _find_agy_bin():
        return False
    if os.environ.get("AGY_ADC_AUTH", "").strip().lower() in {"1", "true", "yes"}:
        return True
    # Local signed-in Antigravity CLI stores state under ~/.gemini/antigravity-cli/.
    # Ephemeral GitHub-hosted ubuntu-latest runners will not have this directory
    # (unless authenticated), so they cleanly skip Gemini and use Claude.
    return _agy_config_dir().is_dir()


def resolve_gemini_model(model: str) -> str:
    """Map Claude tier names (`sonnet`, `haiku`, `opus`) to Antigravity Gemini models.

    Explicit `gemini-*` model slugs (e.g. `gemini-4-neon-high`,
    `gemini-4-carbon-medium`, `gemini-4-hydrogen-low`) are passed through
    unchanged.
    """
    raw = (model or "").strip()
    lower = raw.lower()
    if not lower:
        return os.environ.get("GEMINI_MODEL_SONNET", _DEFAULT_SONNET_MODEL)
    if lower.startswith("gemini-"):
        return raw
    if "haiku" in lower:
        return os.environ.get("GEMINI_MODEL_HAIKU", _DEFAULT_HAIKU_MODEL)
    if "opus" in lower:
        return os.environ.get("GEMINI_MODEL_OPUS", _DEFAULT_OPUS_MODEL)
    if "sonnet" in lower or lower.startswith("claude"):
        return os.environ.get("GEMINI_MODEL_SONNET", _DEFAULT_SONNET_MODEL)
    return raw


def _parse_stream_json_result(stdout: str) -> dict:
    """Extract the terminal `result` payload from `agy --output-format stream-json`
    (or a single JSON object from `--output-format json`)."""
    lines = [line.strip() for line in stdout.splitlines() if line.strip()]
    if not lines:
        raise json.JSONDecodeError("Empty stdout", stdout, 0)

    last_result: dict | None = None
    last_obj: dict | None = None
    for line in lines:
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(obj, dict):
            continue
        last_obj = obj
        if obj.get("event") == "result" and isinstance(obj.get("result"), dict):
            last_result = obj["result"]
        elif "status" in obj and ("response" in obj or "error" in obj):
            last_result = obj

    if last_result is not None:
        return last_result
    if last_obj is not None:
        return last_obj
    raise json.JSONDecodeError("No JSON result event found in agy stdout", stdout, 0)


def _run_gemini_once(
    prompt: str,
    *,
    model: str = "sonnet",
    timeout_seconds: int = 1200,
    extra_args: Sequence[str] | None = None,
) -> ClaudeCodeResult:
    """Single Antigravity CLI (`agy`) invocation returning a `ClaudeCodeResult`."""
    from trading_bot.llm.claude_code import ClaudeCodeError, ClaudeCodeResult

    agy_bin = _find_agy_bin()
    if not agy_bin:
        raise ClaudeCodeError(
            "agy executable not found on PATH. Install Antigravity CLI with "
            "`curl -fsSL https://antigravity.google/cli/install.sh | bash` "
            "and sign in with your Google account."
        )

    if not is_gemini_configured():
        raise ClaudeCodeError(
            "Antigravity CLI (`agy`) is not signed in on this machine — run "
            "`agy` interactively to authenticate with your Google account."
        )

    resolved_model = resolve_gemini_model(model)
    # Note: Antigravity's built-in `search_web` and `read_url_content` tools are
    # available natively without passing Claude-specific `--allowedTools` flags.
    # Unused Claude `extra_args` are intentionally ignored here.
    _ = extra_args

    cmd = [
        agy_bin,
        "--input-format", "stream-json",
        "--output-format", "stream-json",
        "--disable-slash-commands",
        "--model", resolved_model,
        "--print-timeout", f"{int(timeout_seconds)}s",
    ]

    stdin_payload = json.dumps({"event": "user", "message": {"content": prompt}}) + "\n"

    log.info(
        "Invoking agy (%d-char prompt, model=%s [mapped from %s])",
        len(prompt), resolved_model, model,
    )
    try:
        completed = subprocess.run(
            cmd,
            input=stdin_payload,
            env=dict(os.environ),
            capture_output=True,
            text=True,
            timeout=timeout_seconds + 30,
            check=False,
        )
    except subprocess.TimeoutExpired as e:
        raise ClaudeCodeError(f"Antigravity CLI timed out after {timeout_seconds}s") from e
    except FileNotFoundError as e:
        raise ClaudeCodeError(
            "agy executable not found on PATH. Install with "
            "`curl -fsSL https://antigravity.google/cli/install.sh | bash`."
        ) from e

    # Try to parse structured error from stdout even on non-zero exit.
    payload: dict | None = None
    if completed.stdout.strip():
        try:
            payload = _parse_stream_json_result(completed.stdout)
        except json.JSONDecodeError:
            payload = None

    if completed.returncode != 0:
        err_detail = ""
        if payload and payload.get("error"):
            err_detail = str(payload["error"])
        else:
            err_detail = (completed.stderr or completed.stdout or "").strip()
        raise ClaudeCodeError(
            f"Antigravity CLI exited {completed.returncode}: {err_detail[:500]}"
        )

    if payload is None:
        raise ClaudeCodeError(
            "Could not parse Antigravity CLI JSON output.\n"
            f"stdout (first 300 chars): {completed.stdout[:300]}"
        )

    status = str(payload.get("status") or "").upper()
    if status and status != "SUCCESS":
        raise ClaudeCodeError(
            f"Antigravity CLI returned status={status}: {payload.get('error') or '(no error detail)'}"
        )

    text = payload.get("response") or ""
    if not text:
        raise ClaudeCodeError(
            f"Antigravity CLI returned no response text. Payload keys: {list(payload.keys())}"
        )

    dur = payload.get("duration_seconds")
    duration_ms = int(float(dur) * 1000) if isinstance(dur, (int, float)) else None

    return ClaudeCodeResult(
        text=text,
        total_cost_usd=None,
        duration_ms=duration_ms,
        raw=payload,
    )
