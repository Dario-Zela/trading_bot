"""Tests for Antigravity CLI (`agy`) Gemini provider and multi-provider fallback."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from trading_bot.llm import antigravity_cli as ag
from trading_bot.llm import claude_code as cc


def _clean_env(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    for var in (
        "CLAUDE_CODE_OAUTH_TOKEN",
        "AGY_CLI_BIN",
        "AGY_ADC_AUTH",
        "LLM_PROVIDER",
        "LLM_FALLBACK",
        "GEMINI_MODEL_SONNET",
        "GEMINI_MODEL_HAIKU",
        "GEMINI_MODEL_OPUS",
    ):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setattr(ag.shutil, "which", lambda name: None)


def _enable_fake_agy(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("AGY_CLI_BIN", "/usr/local/bin/agy")
    (tmp_path / ".gemini" / "antigravity-cli").mkdir(parents=True, exist_ok=True)


def test_resolve_gemini_model_defaults_and_overrides(monkeypatch, tmp_path):
    _clean_env(monkeypatch, tmp_path)
    assert ag.resolve_gemini_model("sonnet") == "gemini-4-neon-medium"
    assert ag.resolve_gemini_model("haiku") == "gemini-4-hydrogen-low"
    assert ag.resolve_gemini_model("opus") == "gemini-4-neon-high"
    assert ag.resolve_gemini_model("claude-3-5-haiku-latest") == "gemini-4-hydrogen-low"
    assert ag.resolve_gemini_model("gemini-4-carbon-high") == "gemini-4-carbon-high"

    monkeypatch.setenv("GEMINI_MODEL_SONNET", "gemini-4-carbon-high")
    monkeypatch.setenv("GEMINI_MODEL_HAIKU", "gemini-4-carbon-low")
    assert ag.resolve_gemini_model("sonnet") == "gemini-4-carbon-high"
    assert ag.resolve_gemini_model("haiku") == "gemini-4-carbon-low"


def test_parse_stream_json_result():
    stream = (
        '{"event":"init","conversation_id":"abc"}\n'
        '{"event":"step_update","step_update":{"state":"ACTIVE","text_delta":"hi"}}\n'
        '{"event":"result","result":{"status":"SUCCESS","response":"{\\"ok\\": true}","duration_seconds":2.5}}'
    )
    parsed = ag._parse_stream_json_result(stream)
    assert parsed["status"] == "SUCCESS"
    assert parsed["response"] == '{"ok": true}'
    assert parsed["duration_seconds"] == 2.5


def test_is_llm_configured_and_resolve_providers(monkeypatch, tmp_path):
    _clean_env(monkeypatch, tmp_path)
    assert cc.is_llm_configured() is False
    assert cc.resolve_providers() == ["claude"]

    # Gemini (agy) only
    _enable_fake_agy(monkeypatch, tmp_path)
    assert cc.is_llm_configured() is True
    assert cc.resolve_providers() == ["gemini"]

    # Both configured — auto prefers Claude then falls back to Gemini
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "claude-tok")
    assert cc.resolve_providers() == ["claude", "gemini"]

    # Explicit LLM_PROVIDER=gemini or agy prefers Gemini then falls back to Claude
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    assert cc.resolve_providers() == ["gemini", "claude"]
    monkeypatch.setenv("LLM_PROVIDER", "agy")
    assert cc.resolve_providers() == ["gemini", "claude"]

    # Disabling fallback keeps only primary
    monkeypatch.setenv("LLM_FALLBACK", "false")
    assert cc.resolve_providers() == ["gemini"]

    # Explicit comma-separated list
    monkeypatch.setenv("LLM_PROVIDER", "agy,claude")
    assert cc.resolve_providers() == ["gemini", "claude"]

    # Model-name hint in auto mode routes to Gemini first
    monkeypatch.setenv("LLM_PROVIDER", "auto")
    monkeypatch.setenv("LLM_FALLBACK", "true")
    assert cc.resolve_providers(model="gemini-4-neon-high") == ["gemini", "claude"]


def test_run_claude_falls_back_to_gemini_immediately_on_quota(monkeypatch, tmp_path):
    _clean_env(monkeypatch, tmp_path)
    _enable_fake_agy(monkeypatch, tmp_path)
    monkeypatch.setattr(cc.time, "sleep", lambda s: None)
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "claude-tok")
    monkeypatch.setenv("LLM_PROVIDER", "auto")

    calls: list[str] = []

    def fake_claude(prompt, **kw):
        calls.append("claude")
        raise cc.ClaudeCodeError("Claude Code exited 1: 429 rate limit exceeded")

    def fake_gemini(prompt, **kw):
        calls.append("gemini")
        return cc.ClaudeCodeResult(text="from agy", total_cost_usd=None, duration_ms=10, raw={})

    monkeypatch.setattr(cc, "_run_claude_once", fake_claude)
    monkeypatch.setattr(cc, "_run_gemini_once", fake_gemini)

    res = cc.run_claude("hello", retries=2)
    assert res.text == "from agy"
    # Should NOT sleep/retry Claude 3 times on a 429 when Gemini fallback exists.
    assert calls == ["claude", "gemini"]


def test_run_claude_for_json_falls_back_on_non_json_output(monkeypatch, tmp_path):
    _clean_env(monkeypatch, tmp_path)
    _enable_fake_agy(monkeypatch, tmp_path)
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "claude-tok")
    monkeypatch.setenv("LLM_PROVIDER", "gemini")

    calls: list[str] = []

    def fake_gemini(prompt, **kw):
        calls.append("gemini")
        return cc.ClaudeCodeResult(text="Sorry, no JSON here.", total_cost_usd=None, duration_ms=5, raw={})

    def fake_claude(prompt, **kw):
        calls.append("claude")
        return cc.ClaudeCodeResult(text='```json\n{"picks": ["AAPL"]}\n```', total_cost_usd=None, duration_ms=5, raw={})

    monkeypatch.setattr(cc, "_run_gemini_once", fake_gemini)
    monkeypatch.setattr(cc, "_run_claude_once", fake_claude)

    data = cc.run_claude_for_json("pick stocks")
    assert data == {"picks": ["AAPL"]}
    assert calls == ["gemini", "claude"]


def test_run_gemini_once_invokes_agy_stream_json(monkeypatch, tmp_path):
    _clean_env(monkeypatch, tmp_path)
    _enable_fake_agy(monkeypatch, tmp_path)

    captured: dict = {}

    def fake_run(cmd, *, input, env, capture_output, text, timeout, check=False):
        captured["cmd"] = cmd
        captured["input"] = input
        stdout = "\n".join([
            '{"event":"init","conversation_id":"c1"}',
            json.dumps({
                "event": "result",
                "result": {
                    "status": "SUCCESS",
                    "response": '{"status": "ok"}',
                    "duration_seconds": 1.25,
                },
            }),
        ])
        return subprocess.CompletedProcess(args=cmd, returncode=0, stdout=stdout, stderr="")

    monkeypatch.setattr(ag.subprocess, "run", fake_run)

    res = ag._run_gemini_once(
        "analyse AAPL",
        model="sonnet",
        timeout_seconds=120,
        extra_args=["--allowedTools", "WebSearch,WebFetch"],
    )
    assert res.text == '{"status": "ok"}'
    assert res.duration_ms == 1250
    assert json.loads(captured["input"]) == {
        "event": "user",
        "message": {"content": "analyse AAPL"},
    }
    assert captured["cmd"] == [
        "/usr/local/bin/agy",
        "--input-format", "stream-json",
        "--output-format", "stream-json",
        "--disable-slash-commands",
        "--model", "gemini-4-neon-medium",
        "--print-timeout", "120s",
    ]


def test_run_gemini_once_raises_on_error_status(monkeypatch, tmp_path):
    _clean_env(monkeypatch, tmp_path)
    _enable_fake_agy(monkeypatch, tmp_path)

    def fake_run(cmd, *, input, env, capture_output, text, timeout, check=False):
        stdout = json.dumps({
            "event": "result",
            "result": {"status": "ERROR", "response": "", "error": "authentication required"},
        })
        return subprocess.CompletedProcess(args=cmd, returncode=1, stdout=stdout, stderr="")

    monkeypatch.setattr(ag.subprocess, "run", fake_run)

    with pytest.raises(cc.ClaudeCodeError, match="authentication required"):
        ag._run_gemini_once("hi", model="haiku")
