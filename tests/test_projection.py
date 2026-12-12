"""Tests for pxx.projection: RunOutcome projected from the event stream (B10.4)."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

import pytest

from pxx.backends.mock import MockBackend
from pxx.config import ModelRef, Settings
from pxx.outcome import TerminalCode
from pxx.projection import project_outcome
from pxx.safety import PermissionMode
from pxx.session import Session


def run(coro):
    return asyncio.run(coro)


def _settings(tmp_path: Path) -> Settings:
    return Settings(
        model=ModelRef(provider="ollama", model="test-model"),
        permission=PermissionMode.AUTO,
        memory_enabled=False,
        memory_dir=tmp_path / "mem",
        state_dir=tmp_path / "state",
    )


def test_recorded_outcome_equals_stream_projection(tmp_path):
    """The persisted outcome.json IS a projection of the run's event stream —
    the record cannot disagree with what happened."""
    work = tmp_path / "work"
    work.mkdir()
    session = Session(
        _settings(tmp_path),
        MockBackend(
            [
                {"tool": "write_file", "args": {"path": "a.py", "content": "x"}},
                {"done": "ok"},
            ]
        ),
        cwd=work,
    )
    outcome = run(session.run("write a.py"))
    assert outcome.code is TerminalCode.COMPLETED

    run_dir = sorted((tmp_path / "state" / "runs").iterdir())[-1]
    recorded = json.loads((run_dir / "outcome.json").read_text())
    stream = [
        json.loads(line)
        for line in (run_dir / "events.jsonl").read_text().splitlines()
        if line.strip()
    ]
    projected = project_outcome(stream, session.session_id)
    assert recorded["code"] == str(projected.code)
    assert recorded["rounds"] == projected.rounds
    assert recorded["tokens"] == projected.tokens
    assert recorded["files_changed"] == projected.files_changed
    # and the projection matches the constructed outcome on the same fields
    assert projected.code is outcome.code


def test_projection_neutral_on_empty_stream():
    projected = project_outcome([])
    assert projected.code is TerminalCode.MODEL_UNAVAILABLE
    assert projected.rounds == 0


def test_transport_retry_reasons_reach_contributing_codes():
    """D-33: events.jsonl captured http_502 while outcome.json dropped it."""
    events = [
        {
            "kind": "gate_decision",
            "session_id": "s1",
            "data": {"gate": "transport_retry", "reason": "http_502", "retries_left": 2},
        },
        {
            "kind": "gate_decision",
            "session_id": "s1",
            "data": {"gate": "transport_retry", "reason": "http_502", "retries_left": 1},
        },
        {
            "kind": "gate_decision",
            "session_id": "s1",
            "data": {"gate": "transport_retry", "reason": "ReadTimeout", "retries_left": 0},
        },
        {
            "kind": "session_end",
            "session_id": "s1",
            "data": {"code": "EDIT_TIMEOUT", "summary": "stalled", "rounds": 0, "tokens": 0},
        },
    ]
    projected = project_outcome(events, "s1")
    assert projected.code is TerminalCode.EDIT_TIMEOUT
    assert projected.contributing_codes == ("HTTP_502", "READTIMEOUT")


@pytest.mark.parametrize("retry_after_end", [False, True])
def test_retry_only_transport_events_never_overwrite_terminal_code(retry_after_end):
    """A retry-only stream with no session_end degrades to MODEL_UNAVAILABLE;
    a retry event trailing session_end never clobbers the parsed TerminalCode."""
    retry = {
        "kind": "gate_decision",
        "session_id": "s1",
        "data": {"gate": "transport_retry", "reason": "http_502", "retries_left": 1},
    }
    end = {
        "kind": "session_end",
        "session_id": "s1",
        "data": {"code": "COMPLETED", "summary": "recovered", "rounds": 1, "tokens": 5},
    }
    if retry_after_end:
        projected = project_outcome([end, retry], "s1")
        assert projected.code is TerminalCode.COMPLETED
    else:
        projected = project_outcome([retry], "s1")
        assert projected.code is TerminalCode.MODEL_UNAVAILABLE
    assert projected.contributing_codes == ("HTTP_502",)
