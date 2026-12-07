"""Subprocess wrappers around the Claude Code CLI and Antigravity CLI (`agy`).

Historically this module only wrapped Claude Code (`CLAUDE_CODE_OAUTH_TOKEN`).
It now supports both Claude Code and Gemini models via Google Antigravity CLI
(`agy`, using your signed-in Google account — no API key required) behind the
same `run_claude` / `run_claude_for_json` (and `run_llm` / `run_llm_for_json`)
entry points so every strategy, meta-agent, and CI script gets multi-provider
support and automatic fallback transparently.

Configuration env vars:
- `LLM_PROVIDER`: `"auto"` (default), `"claude"`, `"gemini"` (or `"agy"` /
  `"antigravity"`), or a comma-separated preference order like `"gemini,claude"`.
- `LLM_FALLBACK`: `"true"` (default) to fall back to the other configured
  provider when the primary fails (quota, auth, CLI error, or invalid JSON);
  set `"false"` / `"0"` to disable fallback.
"""
from __future__ import annotations

import json
import logging
import os
import re
import subprocess
import time
from collections.abc import Sequence
from dataclasses import dataclass

from trading_bot.llm.antigravity_cli import _run_gemini_once, is_gemini_configured

log = logging.getLogger(__name__)

_DEFAULT_TIMEOUT = 1200  # 20 min — tool-heavy strategies (macro-aligned, news-reactive) blew through 600s on the UK-EU run

_NON_RETRYABLE_ERROR_MARKERS = (
    "not set",
    "not configured",
    "not found on path",
    "rate limit",
    "rate_limit",
    "usage limit",
    "quota",
    "resource_exhausted",
    "429",
    "credit balance",
    "billing",
    "unauthorized",
    "authentication",
    "invalid_grant",
    "expired",
)


class ClaudeCodeError(RuntimeError):
    """Wrapped error from an LLM CLI invocation (Claude Code or Gemini CLI)."""


@dataclass(frozen=True)
class ClaudeCodeResult:
    """What a headless LLM CLI invocation returns to us."""

    text: str           # the final assistant message
    total_cost_usd: float | None
    duration_ms: int | None
    raw: dict           # the full parsed JSON for diagnostics / logging


def is_claude_configured() -> bool:
    """True if Claude Code OAuth credentials are present."""
    return bool(os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"))


def _fallback_enabled() -> bool:
    val = os.environ.get("LLM_FALLBACK", "true").strip().lower()
    return val not in {"0", "false", "no", "off"}


def _normalize_provider_name(name: str) -> str:
    n = name.strip().lower()
    if n in {"agy", "antigravity"}:
        return "gemini"
    return n


def is_llm_configured() -> bool:
    """True if at least one usable LLM provider (Claude or Gemini via agy) is
    configured, respecting `LLM_PROVIDER` and `LLM_FALLBACK`."""
    raw = os.environ.get("LLM_PROVIDER", "auto").strip().lower()
    claude_ok = is_claude_configured()
    gemini_ok = is_gemini_configured()
    if not raw or raw == "auto":
        return claude_ok or gemini_ok

    parts = [_normalize_provider_name(p) for p in raw.split(",") if p.strip()]
    if len(parts) > 1:
        return any(
            (p == "claude" and claude_ok) or (p == "gemini" and gemini_ok)
            for p in parts
        )

    primary = parts[0]
    if _fallback_enabled():
        return claude_ok or gemini_ok
    if primary == "gemini":
        return gemini_ok
    if primary == "claude":
        return claude_ok
    return claude_ok or gemini_ok


def resolve_providers(model: str = "sonnet") -> list[str]:
    """Return the ordered list of LLM providers to attempt for this call."""
    raw = os.environ.get("LLM_PROVIDER", "").strip().lower()

    # Backwards compatibility: if a test monkeypatched `_run_claude_once` and
    # did not explicitly set `LLM_PROVIDER`, keep routing directly to Claude so
    # unit tests never accidentally invoke a locally signed-in Antigravity CLI.
    if not raw and _run_claude_once is not _DEFAULT_RUN_CLAUDE_ONCE:
        return ["claude"]

    claude_ok = is_claude_configured()
    gemini_ok = is_gemini_configured()
    allow_fallback = _fallback_enabled()

    # Explicit comma-separated provider order, e.g. "gemini,claude".
    if "," in raw:
        explicit = [
            _normalize_provider_name(p)
            for p in raw.split(",")
            if _normalize_provider_name(p) in {"claude", "gemini"}
        ]
        if explicit:
            configured = [
                p for p in explicit
                if (p == "claude" and claude_ok) or (p == "gemini" and gemini_ok)
            ]
            return configured or [explicit[0]]

    normalized = _normalize_provider_name(raw)

    # Model-name hint when LLM_PROVIDER is auto/unset.
    model_lower = (model or "").strip().lower()
    model_prefers_gemini = model_lower.startswith("gemini-")

    if normalized == "gemini" or ((not normalized or normalized == "auto") and model_prefers_gemini):
        order = ["gemini"]
        if allow_fallback and claude_ok:
            order.append("claude")
        return order

    if normalized == "claude":
        order = ["claude"]
        if allow_fallback and gemini_ok:
            order.append("gemini")
        return order

    # Default "auto" mode.
    if claude_ok and gemini_ok:
        return ["claude", "gemini"] if allow_fallback else ["claude"]
    if gemini_ok:
        return ["gemini"]
    return ["claude"]


def _is_non_retryable_for_fallback(err: Exception) -> bool:
    """True when an error indicates quota/auth/missing-CLI rather than a
    transient glitch, so we should fail over immediately instead of sleeping."""
    msg = str(err).lower()
    return any(marker in msg for marker in _NON_RETRYABLE_ERROR_MARKERS)


def _resolve_claude_model(model: str) -> str:
    """Map Gemini model names back to Claude tiers if falling back to Claude."""
    raw = (model or "").strip()
    lower = raw.lower()
    if lower.startswith("gemini-"):
        if "hydrogen" in lower or "flash" in lower or lower.endswith("-low"):
            return "haiku"
        return "sonnet"
    return raw or "sonnet"


def _invoke_provider_once(
    provider: str,
    prompt: str,
    *,
    model: str,
    timeout_seconds: int,
    extra_args: Sequence[str] | None,
) -> ClaudeCodeResult:
    if provider == "gemini":
        return _run_gemini_once(
            prompt,
            model=model,
            timeout_seconds=timeout_seconds,
            extra_args=extra_args,
        )
    return _run_claude_once(
        prompt,
        model=_resolve_claude_model(model),
        timeout_seconds=timeout_seconds,
        extra_args=list(extra_args) if extra_args else None,
    )


def _run_provider_with_retries(
    provider: str,
    prompt: str,
    *,
    model: str,
    timeout_seconds: int,
    extra_args: Sequence[str] | None,
    retries: int,
    has_fallback: bool,
) -> ClaudeCodeResult:
    attempts = max(1, retries + 1)
    last_err: ClaudeCodeError | None = None
    for attempt in range(attempts):
        try:
            return _invoke_provider_once(
                provider,
                prompt,
                model=model,
                timeout_seconds=timeout_seconds,
                extra_args=extra_args,
            )
        except ClaudeCodeError as e:
            last_err = e
            if has_fallback and _is_non_retryable_for_fallback(e):
                log.warning(
                    "%s failed with non-retryable error (%s) — skipping retries to fall back",
                    provider, e,
                )
                break
            if attempt + 1 < attempts:
                backoff = 5 * (attempt + 1)  # 5s, 10s, ...
                log.warning(
                    "%s attempt %d/%d failed (%s) — retrying in %ds",
                    provider, attempt + 1, attempts, e, backoff,
                )
                time.sleep(backoff)
    assert last_err is not None
    raise last_err


def run_claude(
    prompt: str,
    *,
    model: str = "sonnet",
    timeout_seconds: int = _DEFAULT_TIMEOUT,
    extra_args: Sequence[str] | None = None,
    retries: int = 0,
) -> ClaudeCodeResult:
    """Invoke the configured LLM CLI (Claude Code and/or Gemini CLI with
    automatic fallback) and return the parsed result.

    Raises ClaudeCodeError if all configured providers fail.

    `retries` — number of *additional* attempts per provider on transient
    ClaudeCodeError, with exponential backoff between them. Default 0
    (single attempt) preserves behaviour for the many per-item callers
    (per-strategy picks, per-prediction grading) where one failure shouldn't
    multiply runtime. Weekly one-shot jobs (evolution, macro) set retries>0 so
    a single transient blip doesn't cost the whole cycle.
    """
    providers = resolve_providers(model)
    last_err: ClaudeCodeError | None = None
    for idx, provider in enumerate(providers):
        has_next = idx + 1 < len(providers)
        try:
            return _run_provider_with_retries(
                provider,
                prompt,
                model=model,
                timeout_seconds=timeout_seconds,
                extra_args=extra_args,
                retries=retries,
                has_fallback=has_next,
            )
        except ClaudeCodeError as e:
            last_err = e
            if has_next:
                log.warning(
                    "LLM provider %s failed (%s) — falling back to %s",
                    provider, e, providers[idx + 1],
                )
    assert last_err is not None
    raise last_err


def _run_claude_once(
    prompt: str,
    *,
    model: str = "sonnet",
    timeout_seconds: int = _DEFAULT_TIMEOUT,
    extra_args: list[str] | None = None,
) -> ClaudeCodeResult:
    """Single Claude Code CLI invocation. See run_claude for the retrying
    public entry point."""
    token = os.environ.get("CLAUDE_CODE_OAUTH_TOKEN")
    if not token:
        raise ClaudeCodeError(
            "CLAUDE_CODE_OAUTH_TOKEN not set — run `claude setup-token` locally "
            "or add the secret to GitHub Actions."
        )

    cmd = [
        "claude",
        "-p", prompt,
        "--model", model,
        "--output-format", "json",
    ]
    if extra_args:
        cmd.extend(extra_args)

    env = {**os.environ, "CLAUDE_CODE_OAUTH_TOKEN": token}

    log.info("Invoking claude (%d-char prompt, model=%s)", len(prompt), model)
    try:
        completed = subprocess.run(
            cmd,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired as e:
        raise ClaudeCodeError(f"Claude Code timed out after {timeout_seconds}s") from e
    except FileNotFoundError as e:
        raise ClaudeCodeError(
            "claude executable not found on PATH. Install with "
            "`curl -fsSL https://claude.ai/install.sh | bash` "
            "or `npm install -g @anthropic-ai/claude-code`."
        ) from e

    if completed.returncode != 0:
        raise ClaudeCodeError(
            f"Claude Code exited {completed.returncode}: {completed.stderr[:400]}"
        )

    try:
        payload = json.loads(completed.stdout)
    except json.JSONDecodeError as e:
        raise ClaudeCodeError(
            f"Could not parse Claude Code JSON output: {e}\n"
            f"stdout (first 300 chars): {completed.stdout[:300]}"
        ) from e

    # The CLI's JSON shape is { "result": "<assistant text>", "session_id": ...,
    # "total_cost_usd": float, "duration_ms": int, "num_turns": int, ... }
    # We accept either "result" or "content" as the text field for robustness
    # against minor CLI version differences.
    text = payload.get("result") or payload.get("content") or ""
    if not text:
        raise ClaudeCodeError(
            f"Claude Code returned no result text. Payload keys: {list(payload.keys())}"
        )

    return ClaudeCodeResult(
        text=text,
        total_cost_usd=payload.get("total_cost_usd"),
        duration_ms=payload.get("duration_ms"),
        raw=payload,
    )


_DEFAULT_RUN_CLAUDE_ONCE = _run_claude_once


def run_claude_for_json(
    prompt: str,
    *,
    model: str = "sonnet",
    timeout_seconds: int = _DEFAULT_TIMEOUT,
    extra_args: Sequence[str] | None = None,
    retries: int = 0,
) -> dict | list:
    """Convenience: invoke the configured LLM CLI and extract a JSON block
    from the response, with automatic provider fallback if either the call or
    JSON extraction fails.

    Looks for a JSON code fence first (```json ... ```), falls back to the
    first {...} or [...] in the text. Raises ClaudeCodeError if none is found.
    `retries` is forwarded to each provider attempt (see run_claude).
    """
    providers = resolve_providers(model)
    last_err: ClaudeCodeError | None = None
    for idx, provider in enumerate(providers):
        has_next = idx + 1 < len(providers)
        try:
            result = _run_provider_with_retries(
                provider,
                prompt,
                model=model,
                timeout_seconds=timeout_seconds,
                extra_args=extra_args,
                retries=retries,
                has_fallback=has_next,
            )
            return _extract_json(result.text)
        except ClaudeCodeError as e:
            last_err = e
            if has_next:
                log.warning(
                    "LLM provider %s failed JSON call (%s) — falling back to %s",
                    provider, e, providers[idx + 1],
                )
    assert last_err is not None
    raise last_err


# Provider-neutral aliases for new callers.
LLMError = ClaudeCodeError
LLMResult = ClaudeCodeResult
run_llm = run_claude
run_llm_for_json = run_claude_for_json


def _loads_lenient(s: str):
    """json.loads, but tolerant of trailing commas — the most common defect in
    JSON emitted by smaller models (Haiku's wide-scoring stage hit exactly this
    live). Strict parsing is attempted first, so well-formed JSON is parsed
    unchanged and the good path is never altered; the cleanup only runs on text
    that already failed a strict parse. Raises json.JSONDecodeError on total
    failure, so existing callers' `except json.JSONDecodeError` still applies."""
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        cleaned = re.sub(r",(\s*[}\]])", r"\1", s)  # comma before } or ]
        return json.loads(cleaned)


def _extract_json(text: str):
    # 1. Look for closed ```json fenced block.
    fenced = re.search(r"```(?:json)?\s*\n(.*?)\n```", text, re.DOTALL)
    if fenced:
        candidate = fenced.group(1).strip()
        try:
            return _loads_lenient(candidate)
        except json.JSONDecodeError:
            pass  # fall through

    # 2. Try the entire stripped text as JSON.
    stripped = text.strip()
    if stripped and stripped[0] in "[{":
        try:
            return _loads_lenient(stripped)
        except json.JSONDecodeError:
            pass

    # 3. Find the first balanced {...} or [...] in DOCUMENT ORDER — whichever
    #    opener appears first. (Trying '{' before '[' unconditionally mis-reads
    #    a bare array of pick objects in prose as just its first object.)
    openers = sorted(
        (text.find(o), o, c)
        for o, c in (("{", "}"), ("[", "]"))
        if text.find(o) >= 0
    )
    for start, open_ch, close_ch in openers:
        depth = 0
        for i in range(start, len(text)):
            if text[i] == open_ch:
                depth += 1
            elif text[i] == close_ch:
                depth -= 1
                if depth == 0:
                    candidate = text[start : i + 1]
                    try:
                        return _loads_lenient(candidate)
                    except json.JSONDecodeError:
                        break

    # 4. Truncation recovery — Sonnet sometimes hits its output token
    #    limit mid-JSON, so the closing fence + trailing braces never
    #    arrive. Salvage what we have:
    #      a. Find the start of an unfenced ```json block (no closing
    #         fence to match in step 1).
    #      b. Within that body, attempt to close any unterminated string
    #         and balance braces/brackets, then re-parse.
    open_fence = re.search(r"```(?:json)?\s*\n", text)
    body_start = open_fence.end() if open_fence else None
    if body_start is None:
        first_brace = text.find("{")
        if first_brace >= 0:
            body_start = first_brace
    if body_start is not None:
        body = text[body_start:]
        # Drop any trailing ``` if it was a sole opening line miscount.
        body = re.sub(r"\s*```\s*$", "", body)
        repaired = _repair_truncated_json(body)
        if repaired is not None:
            try:
                result = _loads_lenient(repaired)
                log.warning(
                    "Claude Code response was truncated; recovered partial JSON "
                    "(%d → %d chars). Output token limit may need attention.",
                    len(text), len(repaired),
                )
                return result
            except json.JSONDecodeError:
                pass

    raise ClaudeCodeError(
        f"No parseable JSON found in Claude Code response.\n"
        f"Response (first 400 chars): {text[:400]}"
    )


def _repair_truncated_json(body: str) -> str | None:
    """Best-effort repair for JSON output that got cut mid-stream.

    Walks the body character-by-character tracking string state and
    bracket depth, then appends whatever closing characters are needed
    to make the result syntactically complete. Inside an unterminated
    string the trailing fragment is discarded (better to lose the last
    line of body_md than to confuse the JSON parser with a stray quote).
    Returns the repaired string, or None if the body has nothing
    JSON-like in it.
    """
    if "{" not in body and "[" not in body:
        return None

    stack: list[str] = []
    in_string = False
    escape = False
    last_safe_end = -1   # furthest index whose prefix is parseable so far

    for i, ch in enumerate(body):
        if escape:
            escape = False
            continue
        if in_string:
            if ch == "\\":
                escape = True
            elif ch == '"':
                in_string = False
                last_safe_end = i
            continue
        if ch == '"':
            in_string = True
            continue
        if ch in "{[":
            stack.append(ch)
        elif ch in "}]":
            if stack:
                opener = stack.pop()
                if (opener, ch) not in (("{", "}"), ("[", "]")):
                    return None
                if not stack:
                    last_safe_end = i

    if not stack and not in_string:
        return body          # already well-formed, just no closing fence

    truncated_at = last_safe_end + 1 if last_safe_end >= 0 else len(body)
    prefix = body[:truncated_at]

    # If we stopped inside an unterminated string, walk back to the
    # last structural boundary (comma, opening brace, opening bracket)
    # and drop the incomplete key/value pair. Keep the opening brace
    # itself when that's the boundary, so we end up with an empty
    # object/array rather than nothing at all.
    if in_string:
        last_comma = prefix.rfind(",")
        last_open_obj = prefix.rfind("{")
        last_open_arr = prefix.rfind("[")
        cut = max(last_comma, last_open_obj, last_open_arr)
        if cut < 0:
            return None
        if cut == last_open_obj or cut == last_open_arr:
            prefix = prefix[: cut + 1]   # keep the opening brace
        else:
            prefix = prefix[:cut]        # drop the trailing comma

    # Replay just the prefix to know what brackets remain open.
    pending: list[str] = []
    in_s = False
    esc = False
    for ch in prefix:
        if esc:
            esc = False
            continue
        if in_s:
            if ch == "\\":
                esc = True
            elif ch == '"':
                in_s = False
            continue
        if ch == '"':
            in_s = True
            continue
        if ch in "{[":
            pending.append(ch)
        elif ch in "}]" and pending:
            pending.pop()

    closers = []
    for opener in reversed(pending):
        closers.append("}" if opener == "{" else "]")
    repaired = prefix.rstrip().rstrip(",") + "".join(closers)
    return repaired
