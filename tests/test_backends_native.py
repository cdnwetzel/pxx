"""Tests for pxx.backends.native — httpx.MockTransport, no network."""

from __future__ import annotations

import asyncio
import json

import httpx
import pytest

from pxx.backends.base import SessionContext
from pxx.backends.native import NativeBackend
from pxx.config import ModelRef, Settings
from pxx.errors import BackendError, BudgetExceeded
from pxx.events import EventBus
from pxx.outcome import TerminalCode
from pxx.safety import BudgetGuard, Budgets, HookRunner, ScopeGate


class FakeRegistry:
    def __init__(self, result: str = "tool output") -> None:
        self.calls: list[tuple[str, dict]] = []
        self.result = result

    def specs(self) -> list[dict]:
        return [
            {
                "type": "function",
                "function": {"name": "read_file", "parameters": {"type": "object"}},
            }
        ]

    async def call(self, name: str, args: dict, ctx) -> str:
        self.calls.append((name, args))
        return self.result


def make_ctx(tmp_path, tools=None, *, settings=None, budgets=None) -> SessionContext:
    settings = settings or Settings(model=ModelRef(base_url="http://test.local"))
    return SessionContext(
        settings=settings,
        bus=EventBus(),
        scope=ScopeGate(tmp_path),
        hooks=HookRunner(),
        budgets=BudgetGuard(budgets or settings.budgets),
        tools=tools or FakeRegistry(),
        memory=None,
        session_id="test",
        project=tmp_path.name,
        cwd=tmp_path,
        cancel_event=asyncio.Event(),
    )


def completion(content: str, *, total_tokens: int = 10) -> dict:
    return {
        "choices": [
            {"message": {"role": "assistant", "content": content}, "finish_reason": "stop"}
        ],
        "usage": {
            "prompt_tokens": total_tokens - 4,
            "completion_tokens": 4,
            "total_tokens": total_tokens,
        },
    }


def tool_call_round(call_id: str, name: str, arguments: str) -> dict:
    return {
        "choices": [
            {
                "message": {
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [
                        {
                            "id": call_id,
                            "type": "function",
                            "function": {"name": name, "arguments": arguments},
                        }
                    ],
                },
                "finish_reason": "tool_calls",
            }
        ],
        "usage": {"total_tokens": 12},
    }


def make_backend(handler) -> NativeBackend:
    return NativeBackend(client=httpx.AsyncClient(transport=httpx.MockTransport(handler)))


def test_single_round_completion(tmp_path):
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url == "http://test.local/v1/chat/completions"
        payload = json.loads(request.content)
        assert payload["tools"]  # registry specs are advertised
        assert payload["messages"][0]["role"] == "system"
        assert payload["messages"][-1] == {"role": "user", "content": "do it"}
        return httpx.Response(200, json=completion("finished the task"))

    ctx = make_ctx(tmp_path)
    outcome = asyncio.run(make_backend(handler).run("do it", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert outcome.summary == "finished the task"
    assert outcome.rounds == 1
    assert outcome.tokens == 10
    # metadata-only model_request: no prompt bodies on the bus
    req = next(e for e in ctx.bus.history if e.kind == "model_request")
    assert "messages" in req.data and isinstance(req.data["messages"], int)
    assert "do it" not in json.dumps(req.data)


def test_tool_call_round_trip(tmp_path):
    requests: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(json.loads(request.content))
        if len(requests) == 1:
            return httpx.Response(200, json=tool_call_round("c1", "read_file", '{"path": "x.py"}'))
        return httpx.Response(200, json=completion("all done"))

    tools = FakeRegistry(result="file contents here")
    ctx = make_ctx(tmp_path, tools)
    outcome = asyncio.run(make_backend(handler).run("inspect", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert outcome.rounds == 2
    assert tools.calls == [("read_file", {"path": "x.py"})]
    # tool result was appended as a role=tool message keyed by tool_call_id
    tool_msgs = [m for m in requests[1]["messages"] if m["role"] == "tool"]
    assert tool_msgs == [{"role": "tool", "tool_call_id": "c1", "content": "file contents here"}]
    # assistant tool_calls preserved in history
    assert requests[1]["messages"][2]["tool_calls"][0]["id"] == "c1"


def _edit_call(call_id: str, path: str = "a.py") -> dict:
    return tool_call_round(call_id, "edit_file", json.dumps({"path": path, "content": "x = 2\n"}))


def test_done_signal_exits_early_on_verified_edit(tmp_path):
    """After an edit turn, a True done-oracle stops the session immediately —
    the model would otherwise keep editing forever (over-work)."""
    requests: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(json.loads(request.content))
        return httpx.Response(200, json=_edit_call(f"c{len(requests)}"))  # never stops on its own

    probes = {"n": 0}

    async def done_check() -> bool:
        probes["n"] += 1
        return True

    ctx = make_ctx(tmp_path)
    ctx.done_check = done_check
    outcome = asyncio.run(make_backend(handler).run("do it", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert "done-signal" in outcome.summary
    assert len(requests) == 1  # stopped after the first edit turn — no wasted rounds
    assert probes["n"] == 1
    ev = [
        e.data
        for e in ctx.bus.history
        if e.kind == "gate_decision" and e.data.get("gate") == "done_signal"
    ]
    assert ev and ev[0]["allowed"]


def test_done_signal_does_not_exit_when_oracle_false(tmp_path):
    requests: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(json.loads(request.content))
        if len(requests) == 1:
            return httpx.Response(200, json=_edit_call("c1"))
        return httpx.Response(200, json=completion("done normally"))

    async def done_check() -> bool:
        return False

    ctx = make_ctx(tmp_path)
    ctx.done_check = done_check
    outcome = asyncio.run(make_backend(handler).run("do it", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert outcome.summary == "done normally"
    assert len(requests) == 2  # continued past the edit — no early exit


def test_done_signal_not_probed_after_non_edit_turn(tmp_path):
    """A read-only turn must not trigger the probe — nothing changed on disk, so
    the oracle's verdict cannot have moved (and the test run would be wasted)."""
    requests: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(json.loads(request.content))
        if len(requests) == 1:
            return httpx.Response(200, json=tool_call_round("c1", "read_file", '{"path": "x.py"}'))
        return httpx.Response(200, json=completion("done"))

    probes = {"n": 0}

    async def done_check() -> bool:
        probes["n"] += 1
        return True

    ctx = make_ctx(tmp_path)
    ctx.done_check = done_check
    outcome = asyncio.run(make_backend(handler).run("do it", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert probes["n"] == 0  # never probed after a non-edit turn
    assert len(requests) == 2


def test_no_done_check_is_byte_identical(tmp_path):
    """Default ctx.done_check is None -> the loop never fires; a run is unchanged."""
    requests: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(json.loads(request.content))
        if len(requests) == 1:
            return httpx.Response(200, json=_edit_call("c1"))
        return httpx.Response(200, json=completion("done"))

    ctx = make_ctx(tmp_path)
    assert ctx.done_check is None
    outcome = asyncio.run(make_backend(handler).run("do it", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert len(requests) == 2  # ran to a natural no-tool-call completion


def test_invalid_tool_arguments_are_fed_back_not_fatal(tmp_path):
    requests: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(json.loads(request.content))
        if len(requests) == 1:
            return httpx.Response(200, json=tool_call_round("c9", "read_file", "{not json"))
        return httpx.Response(200, json=completion("recovered"))

    tools = FakeRegistry()
    ctx = make_ctx(tmp_path, tools)
    outcome = asyncio.run(make_backend(handler).run("inspect", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert tools.calls == []  # never invoked with garbage args
    tool_msgs = [m for m in requests[1]["messages"] if m["role"] == "tool"]
    assert tool_msgs[0]["tool_call_id"] == "c9"
    assert "error" in tool_msgs[0]["content"]


def test_fallback_chain_on_connect_error(tmp_path):
    settings = Settings(
        model=ModelRef(model="m1", base_url="http://down.local"),
        fallback_models=(ModelRef(model="m2", base_url="http://up.local"),),
    )

    def handler(request: httpx.Request) -> httpx.Response:
        if "down.local" in str(request.url):
            raise httpx.ConnectError("connection refused", request=request)
        return httpx.Response(200, json=completion("via fallback"))

    ctx = make_ctx(tmp_path, settings=settings)
    outcome = asyncio.run(make_backend(handler).run("task", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert outcome.summary == "via fallback"
    fallbacks = [
        e for e in ctx.bus.history if e.kind == "gate_decision" and e.data.get("gate") == "fallback"
    ]
    assert len(fallbacks) == 1
    assert fallbacks[0].data["to"] == "m2"


def test_fallback_chain_on_model_not_found_404(tmp_path):
    """F3: a REACHABLE primary that returns 404 (wrong model id) advances the
    fallback chain instead of hard-failing MODEL_UNAVAILABLE (neo, R-023)."""
    settings = Settings(
        model=ModelRef(model="m1", base_url="http://reachable-wrong.local"),
        fallback_models=(ModelRef(model="m2", base_url="http://up.local"),),
    )

    def handler(request: httpx.Request) -> httpx.Response:
        if "reachable-wrong.local" in str(request.url):
            return httpx.Response(404, json={"error": {"message": "model 'm1' not found"}})
        return httpx.Response(200, json=completion("via fallback"))

    ctx = make_ctx(tmp_path, settings=settings)
    outcome = asyncio.run(make_backend(handler).run("task", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert outcome.summary == "via fallback"
    fb = [
        e for e in ctx.bus.history if e.kind == "gate_decision" and e.data.get("gate") == "fallback"
    ]
    assert len(fb) == 1 and fb[0].data["to"] == "m2"
    assert "model_not_found" in fb[0].data["reason"]


def test_model_not_found_on_last_endpoint_still_raises(tmp_path):
    """A 404 with no fallback left is still a hard error (not silently swallowed)."""
    settings = Settings(model=ModelRef(model="m1", base_url="http://wrong.local"))

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, text="model not found")

    with pytest.raises(BackendError, match="HTTP 404"):
        asyncio.run(make_backend(handler).run("task", make_ctx(tmp_path, settings=settings)))


@pytest.mark.parametrize(
    "status,body,expected",
    [
        (404, "anything at all", True),  # 404 is always model-not-found
        (400, "model 'x' not found", True),  # vLLM-style
        (422, "the model does not exist", True),  # OpenAI-style
        (400, "exceed_context_size", False),  # a real 400, not model-not-found
        (400, "bad request", False),  # generic 400
        (500, "model not found", False),  # 5xx is not our correctable case
    ],
)
def test_model_not_found_detection(status, body, expected):
    from pxx.backends.native import _model_not_found

    assert _model_not_found(status, body) is expected


def test_all_endpoints_down_raises_backend_error(tmp_path):
    settings = Settings(
        model=ModelRef(model="m1", base_url="http://down1.local"),
        fallback_models=(ModelRef(model="m2", base_url="http://down2.local"),),
    )

    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("nope", request=request)

    with pytest.raises(BackendError, match="all endpoints unreachable"):
        asyncio.run(make_backend(handler).run("task", make_ctx(tmp_path, settings=settings)))


def test_http_error_raises_backend_error(tmp_path):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, text="internal boom")

    with pytest.raises(BackendError, match="HTTP 500"):
        asyncio.run(make_backend(handler).run("task", make_ctx(tmp_path)))


def test_context_overflow_400_gets_actionable_message(tmp_path):
    # Ollama >= 0.32 fails loud on num_ctx overflow; the raw JSON is useless
    # to a user — the error must say how to fix it.
    body = (
        '{"error":{"message":"{\\"error\\":{\\"code\\":400,\\"message\\":\\"request '
        "(10190 tokens) exceeds the available context size (8192 tokens), try increasing "
        'it\\",\\"type\\":\\"exceed_context_size_error\\"}}"}}'
    )

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(400, text=body)

    with pytest.raises(BackendError, match="num_ctx"):
        asyncio.run(make_backend(handler).run("task", make_ctx(tmp_path)))


def test_round_budget_trips(tmp_path):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=tool_call_round("c1", "read_file", "{}"))

    ctx = make_ctx(tmp_path, budgets=Budgets(max_rounds=1))
    with pytest.raises(BudgetExceeded):
        asyncio.run(make_backend(handler).run("task", ctx))


def test_cancel_event_interrupts(tmp_path):
    def handler(request: httpx.Request) -> httpx.Response:  # pragma: no cover
        raise AssertionError("must not be called")

    ctx = make_ctx(tmp_path)
    ctx.cancel_event.set()
    outcome = asyncio.run(make_backend(handler).run("task", ctx))
    assert outcome.code is TerminalCode.INTERRUPTED


def test_openai_cost_estimated_local_free(tmp_path):
    settings = Settings(
        model=ModelRef(provider="openai", model="gpt-4o-mini", base_url="http://test.local")
    )

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=completion("done", total_tokens=2000))

    outcome = asyncio.run(make_backend(handler).run("task", make_ctx(tmp_path, settings=settings)))
    assert outcome.cost_usd > 0

    ctx_local = make_ctx(tmp_path)  # default provider ollama -> unpriced
    outcome_local = asyncio.run(make_backend(handler).run("task", ctx_local))
    assert outcome_local.cost_usd is None  # unknown cost is None, never fabricated


# --- B10.3: prompt_rendered emitted when the native backend renders the prompt --------


def test_prompt_rendered_emitted(tmp_path):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=completion("hello"))

    ctx = make_ctx(tmp_path)
    asyncio.run(make_backend(handler).run("hi", ctx))
    events = [e for e in ctx.bus.history if e.kind == "prompt_rendered"]
    assert len(events) == 1
    assert events[0].data["system_chars"] > 0


# --- PXX_NATIVE_TIMEOUT: per-round HTTP timeout is env-configurable ------------------


def test_native_timeout_env_override(monkeypatch):
    monkeypatch.setenv("PXX_NATIVE_TIMEOUT", "900")
    assert NativeBackend()._timeout == 900.0

    monkeypatch.setenv("PXX_NATIVE_TIMEOUT", "not-a-number")
    assert NativeBackend()._timeout == 300.0  # malformed -> safe default

    for bogus in ("0", "-5", "nan", "inf"):
        monkeypatch.setenv("PXX_NATIVE_TIMEOUT", bogus)
        assert NativeBackend()._timeout == 300.0  # non-positive/NaN -> safe default

    monkeypatch.delenv("PXX_NATIVE_TIMEOUT")
    assert NativeBackend()._timeout == 300.0  # unset -> default
    assert NativeBackend(timeout=17.0)._timeout == 17.0  # explicit arg wins


# --- tool-call-shaped prose: the serving layer dropped the call (R-007) --------------


def prose_call(content_suffix: str = "") -> str:
    return '<tool_call>{"name": "read_file", "arguments": {"path": "x.py"}}</tool_call>' + (
        content_suffix
    )


def test_prose_tool_call_nudges_then_recovers(tmp_path):
    requests: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(json.loads(request.content))
        if len(requests) == 1:
            return httpx.Response(200, json=completion(prose_call()))
        return httpx.Response(200, json=completion("actual answer"))

    ctx = make_ctx(tmp_path)
    outcome = asyncio.run(make_backend(handler).run("do it", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert outcome.summary == "actual answer"
    assert outcome.rounds == 2
    # the model was told its call was not executed
    nudges = [
        m for m in requests[1]["messages"] if m["role"] == "user" and "NOT executed" in m["content"]
    ]
    assert len(nudges) == 1
    # and the anomaly is on the bus for run evidence
    events = [e for e in ctx.bus.history if e.kind == "tool_call_prose"]
    assert len(events) == 1 and events[0].data["nudges"] == 1


def test_prose_tool_call_persistent_raises_actionable(tmp_path):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=completion(prose_call()))

    ctx = make_ctx(tmp_path)
    with pytest.raises(BackendError, match="tool calls as prose"):
        asyncio.run(make_backend(handler).run("do it", ctx))
    events = [e for e in ctx.bus.history if e.kind == "tool_call_prose"]
    assert len(events) == 3  # two nudges + the terminal detection


def test_prose_mention_without_wellformed_block_completes(tmp_path):
    # Talking ABOUT the tag must not trigger (pxx works on its own codebase):
    # no JSON object with a name inside the block -> final answer.
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, json=completion("never print <tool_call> blocks as text — done.")
        )

    ctx = make_ctx(tmp_path)
    outcome = asyncio.run(make_backend(handler).run("do it", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert not [e for e in ctx.bus.history if e.kind == "tool_call_prose"]


def test_bare_json_tool_call_answer_detected(tmp_path):
    # The exact live failure (2026-07-28 dogfood run): the model's final
    # answer WAS the tool call as raw JSON — no <tool_call> tags at all.
    bare = '{"name": "edit_file", "arguments": {"path": "docs/TUTORIAL.md", "old_string": "a", "new_string": "b"}}'
    requests: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(json.loads(request.content))
        if len(requests) == 1:
            return httpx.Response(200, json=completion(bare))
        return httpx.Response(200, json=completion("done properly"))

    ctx = make_ctx(tmp_path)
    outcome = asyncio.run(make_backend(handler).run("do it", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert outcome.summary == "done properly"
    assert [e.data["nudges"] for e in ctx.bus.history if e.kind == "tool_call_prose"] == [1]


def test_plain_json_answer_without_tool_shape_completes(tmp_path):
    # A JSON final answer that is NOT tool-call-shaped stays a final answer.
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=completion('{"result": "ok", "count": 3}'))

    ctx = make_ctx(tmp_path)
    outcome = asyncio.run(make_backend(handler).run("do it", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert not [e for e in ctx.bus.history if e.kind == "tool_call_prose"]


def test_block_with_nonstring_name_not_detected(tmp_path):
    # Consistency with the bare-JSON path: the block must carry a string
    # name, or it is not a well-formed call (review finding on PR #5).
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=completion('<tool_call>{"name": 5}</tool_call> done'))

    ctx = make_ctx(tmp_path)
    outcome = asyncio.run(make_backend(handler).run("do it", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert not [e for e in ctx.bus.history if e.kind == "tool_call_prose"]


def test_embedded_tool_call_json_in_prose_detected(tmp_path):
    # The exact live shape (2026-07-29 dogfood run): conversational prose
    # followed by the bare tool-call JSON — the whole-answer check missed it.
    live = (
        "Please read and confirm the content of `README.md` before proceeding "
        "with any changes. Should you confirm, I will update the file accordingly.\n\n"
        '{"name": "read_file", "arguments": {"path": "/repo/README.md"}}'
    )
    requests: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(json.loads(request.content))
        if len(requests) == 1:
            return httpx.Response(200, json=completion(live))
        return httpx.Response(200, json=completion("done properly"))

    ctx = make_ctx(tmp_path)  # FakeRegistry registers read_file
    outcome = asyncio.run(make_backend(handler).run("do it", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert outcome.summary == "done properly"
    assert [e.data["nudges"] for e in ctx.bus.history if e.kind == "tool_call_prose"] == [1]


def test_embedded_json_with_unregistered_name_not_detected(tmp_path):
    # Prose quoting a tool-call-shaped object whose name is NOT a registered
    # tool must stay a final answer (docs and explanations do this).
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json=completion(
                'The config format is {"name": "example", "arguments": {"x": 1}} — done.'
            ),
        )

    ctx = make_ctx(tmp_path)
    outcome = asyncio.run(make_backend(handler).run("do it", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert not [e for e in ctx.bus.history if e.kind == "tool_call_prose"]


def test_pretty_printed_embedded_tool_call_detected(tmp_path):
    # CodeRabbit PR #6: the {"name" sentinel missed whitespace-formatted JSON.
    pretty = 'Sure, next step:\n\n{\n  "name": "read_file",\n  "arguments": {"path": "x.py"}\n}'
    requests: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(json.loads(request.content))
        if len(requests) == 1:
            return httpx.Response(200, json=completion(pretty))
        return httpx.Response(200, json=completion("done properly"))

    ctx = make_ctx(tmp_path)
    outcome = asyncio.run(make_backend(handler).run("do it", ctx))
    assert outcome.summary == "done properly"
    assert [e.data["nudges"] for e in ctx.bus.history if e.kind == "tool_call_prose"] == [1]


def test_content_truthfulness_flags_fabricated_quote(tmp_path):
    # summary quotes code grounded in nothing the model read/wrote -> advisory event (non-blocking)
    summary = "The file defines:\n```python\ndef never_read():\n    return fabricated()\n```"

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=completion(summary))

    ctx = make_ctx(tmp_path)
    outcome = asyncio.run(make_backend(handler).run("do it", ctx))
    assert outcome.code is TerminalCode.COMPLETED  # advisory does NOT block
    evts = [e for e in ctx.bus.history if e.kind == "content_truthfulness"]
    assert len(evts) == 1
    data = evts[0].data
    assert data["ungrounded"] >= 1 and data["advisory"] is True
    # METADATA ONLY: the event must carry a kind breakdown, never the quoted spans (audit
    # stream is metadata-only; leaking "fabricated()" here would violate that contract).
    assert data["kinds"].get("fenced", 0) >= 1
    assert "samples" not in data
    assert "fabricated" not in json.dumps(data)


def test_content_truthfulness_grounded_quote_no_event(tmp_path):
    # NEGATIVE CONTROL: a quote of content the model actually read must NOT fire
    read_content = "def real_fn(x):\n    return x + 1"
    responses = [
        tool_call_round("c1", "read_file", '{"path": "x.py"}'),
        completion(f"The file has:\n```python\n{read_content}\n```\nLooks correct."),
    ]
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        r = responses[calls["n"]]
        calls["n"] += 1
        return httpx.Response(200, json=r)

    ctx = make_ctx(tmp_path, tools=FakeRegistry(result=read_content))
    outcome = asyncio.run(make_backend(handler).run("inspect x.py", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert [e for e in ctx.bus.history if e.kind == "content_truthfulness"] == []


def test_content_truthfulness_nonedit_tool_arg_does_not_ground(tmp_path):
    # NEGATIVE CONTROL for edit-tools-only grounding: the model stuffs fabricated code into a
    # NON-edit tool's argument (a read_file hint), whose RESULT does not echo it, then quotes
    # that code as real. A non-edit arg is model-supplied, not read content, so it must NOT
    # ground the quote -> the advisory must still fire (no laundering via a search/read arg).
    fake_code = "def fabricated_thing():\n    return evil()"
    responses = [
        tool_call_round("c1", "read_file", json.dumps({"path": "x.py", "hint": fake_code})),
        completion(f"The file has:\n```python\n{fake_code}\n```"),
    ]
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        r = responses[calls["n"]]
        calls["n"] += 1
        return httpx.Response(200, json=r)

    # result deliberately does NOT contain the fabricated code (only the arg did)
    ctx = make_ctx(tmp_path, tools=FakeRegistry(result="tool output"))
    outcome = asyncio.run(make_backend(handler).run("inspect x.py", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    evts = [e for e in ctx.bus.history if e.kind == "content_truthfulness"]
    assert len(evts) == 1 and evts[0].data["ungrounded"] >= 1


def test_content_truthfulness_successful_edit_arg_grounds(tmp_path):
    # POSITIVE mirror: a SUCCESSFUL edit's args DO ground a later quote (they became on-disk
    # content) -> quoting them is truthful -> no advisory event.
    written = "def helper(n):\n    return n * 2"
    responses = [
        tool_call_round("c1", "write_file", json.dumps({"path": "x.py", "content": written})),
        completion(f"I wrote:\n```python\n{written}\n```"),
    ]
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        r = responses[calls["n"]]
        calls["n"] += 1
        return httpx.Response(200, json=r)

    ctx = make_ctx(tmp_path, tools=FakeRegistry(result="ok: wrote x.py"))
    outcome = asyncio.run(make_backend(handler).run("write x.py", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert [e for e in ctx.bus.history if e.kind == "content_truthfulness"] == []


def test_content_truthfulness_failed_edit_arg_does_not_ground(tmp_path):
    # NEGATIVE CONTROL: an edit tool that FAILS (result starts with "error:") wrote nothing, so
    # its args must not ground a later quote — else the model could quote code from a rejected
    # write as if it were real. The advisory must still fire.
    fake_code = "def written_but_failed():\n    return nope()"
    responses = [
        tool_call_round("c1", "write_file", json.dumps({"path": "x.py", "content": fake_code})),
        completion(f"I wrote:\n```python\n{fake_code}\n```"),
    ]
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        r = responses[calls["n"]]
        calls["n"] += 1
        return httpx.Response(200, json=r)

    # the edit tool returns an error -> nothing landed on disk
    ctx = make_ctx(tmp_path, tools=FakeRegistry(result="error: permission denied"))
    outcome = asyncio.run(make_backend(handler).run("write x.py", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    evts = [e for e in ctx.bus.history if e.kind == "content_truthfulness"]
    assert len(evts) == 1 and evts[0].data["ungrounded"] >= 1


def test_content_truthfulness_plain_prose_no_event(tmp_path):
    # a normal narration with no code quotes never fires -> no false positive on prose
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=completion("I reviewed the code and it looks fine."))

    ctx = make_ctx(tmp_path)
    asyncio.run(make_backend(handler).run("do it", ctx))
    assert [e for e in ctx.bus.history if e.kind == "content_truthfulness"] == []


# --- 2.5.5+ps4: bounded transient-transport retry ------------------------------


def test_transient_502_is_retried_then_succeeds(tmp_path, monkeypatch):
    """A router timeout (502) on one turn used to end the whole run as
    MODEL_UNAVAILABLE (seen 2026-09-22 on a downstream orchestrator). It is transport: retry, bounded."""
    from pxx.backends import native as nmod

    monkeypatch.setattr(nmod, "TRANSIENT_BACKOFF_S", 0.0)
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] <= 2:
            return httpx.Response(502, json={"error": "upstream forward failed: "})
        return httpx.Response(200, json=completion("done"))

    ctx = make_ctx(tmp_path)
    outcome = asyncio.run(make_backend(handler).run("task", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert calls["n"] == 3
    retries = [
        e
        for e in ctx.bus.history
        if e.kind == "gate_decision" and e.data.get("gate") == "transport_retry"
    ]
    assert [e.data["reason"] for e in retries] == ["http_502", "http_502"]
    assert [e.data["retries_left"] for e in retries] == [2, 1]


def test_persistent_502_still_raises_after_bounded_retries(tmp_path, monkeypatch):
    from pxx.backends import native as nmod

    monkeypatch.setattr(nmod, "TRANSIENT_BACKOFF_S", 0.0)
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(503, text="restarting")

    with pytest.raises(BackendError, match="HTTP 503"):
        asyncio.run(make_backend(handler).run("task", make_ctx(tmp_path)))
    assert calls["n"] == nmod.TRANSIENT_RETRIES + 1


def test_503_no_healthy_upstreams_is_terminal_not_retried(tmp_path, monkeypatch):
    """D-33 / T-0080: a router 503 'no healthy upstreams' is an answer, not a
    transient hiccup — retrying it burned 1272.6 s of the only executor slot."""
    from pxx.backends import native as nmod

    monkeypatch.setattr(nmod, "TRANSIENT_BACKOFF_S", 0.0)
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(503, json={"error": "no healthy upstreams for model 'Nemotron-3.5'"})

    with pytest.raises(BackendError, match="no healthy upstream"):
        asyncio.run(make_backend(handler).run("task", make_ctx(tmp_path)))
    assert calls["n"] == 1


def test_full_timeout_502_is_terminal_not_retried(tmp_path, monkeypatch):
    """D-33: a 502 that consumed the whole forward timeout is a hung upstream;
    retrying it 3x inside an 1800 s wall budget is guaranteed to fail."""
    import types

    from pxx.backends import native as nmod

    monkeypatch.setattr(nmod, "TRANSIENT_BACKOFF_S", 0.0)
    clock = {"t": 100.0}

    def _monotonic():
        t = clock["t"]
        clock["t"] += 600.0
        return t

    monkeypatch.setattr(nmod, "time", types.SimpleNamespace(monotonic=_monotonic))
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(502, json={"error": "upstream forward failed: timeout"})

    backend = nmod.NativeBackend(
        client=httpx.AsyncClient(transport=httpx.MockTransport(handler)), timeout=300.0
    )
    with pytest.raises(BackendError, match="after full timeout"):
        asyncio.run(backend.run("task", make_ctx(tmp_path)))
    assert calls["n"] == 1


@pytest.mark.parametrize(("elapsed", "expected_calls"), [(0.49, 1), (0.40, 4)])
def test_short_timeout_502_uses_exact_95_percent_boundary(
    tmp_path, monkeypatch, elapsed, expected_calls
):
    """D-33: the 0.95 * timeout threshold has no 1-second floor — a 0.5 s
    timeout that answers 502 after 0.49 s is terminal on the first attempt."""
    import types

    from pxx.backends import native as nmod

    monkeypatch.setattr(nmod, "TRANSIENT_BACKOFF_S", 0.0)
    clock = {"t": 100.0}

    def _monotonic():
        t = clock["t"]
        clock["t"] += elapsed
        return t

    monkeypatch.setattr(nmod, "time", types.SimpleNamespace(monotonic=_monotonic))
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(502, text="bad gateway")

    backend = nmod.NativeBackend(
        client=httpx.AsyncClient(transport=httpx.MockTransport(handler)), timeout=0.5
    )
    with pytest.raises(BackendError):
        asyncio.run(backend.run("task", make_ctx(tmp_path)))
    assert calls["n"] == expected_calls


def test_500_is_not_transient(tmp_path, monkeypatch):
    from pxx.backends import native as nmod

    monkeypatch.setattr(nmod, "TRANSIENT_BACKOFF_S", 0.0)
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(500, text="internal boom")

    with pytest.raises(BackendError, match="HTTP 500"):
        asyncio.run(make_backend(handler).run("task", make_ctx(tmp_path)))
    assert calls["n"] == 1


def test_transient_allowance_resets_each_round(tmp_path, monkeypatch):
    """Two 502s in round 1 and two more in round 2 must both be absorbed:
    the allowance is per successful response, not per run."""
    from pxx.backends import native as nmod

    monkeypatch.setattr(nmod, "TRANSIENT_BACKOFF_S", 0.0)
    script = iter([502, 502, "tool", 502, 502, "done"])

    def handler(request: httpx.Request) -> httpx.Response:
        step = next(script)
        if step == 502:
            return httpx.Response(502, json={"error": "upstream forward failed: "})
        if step == "tool":
            return httpx.Response(200, json=tool_call_round("c1", "read_file", '{"path": "x.py"}'))
        return httpx.Response(200, json=completion("done"))

    tools = FakeRegistry(result="contents")
    ctx = make_ctx(tmp_path, tools)
    outcome = asyncio.run(make_backend(handler).run("task", ctx))
    assert outcome.code is TerminalCode.COMPLETED
    assert outcome.rounds == 2
    retries = [
        e
        for e in ctx.bus.history
        if e.kind == "gate_decision" and e.data.get("gate") == "transport_retry"
    ]
    assert [e.data["retries_left"] for e in retries] == [2, 1, 2, 1]


def test_retry_events_carry_no_url_secrets(tmp_path, monkeypatch):
    from pxx.backends import native as nmod
    from pxx.config import ModelRef

    monkeypatch.setattr(nmod, "TRANSIENT_BACKOFF_S", 0.0)
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(503, text="restarting")
        return httpx.Response(200, json=completion("done"))

    ctx = make_ctx(
        tmp_path,
        settings=Settings(
            model=ModelRef(base_url="http://user:hunter2@host.example:8080/v1?token=secret#frag")
        ),
    )
    asyncio.run(make_backend(handler).run("task", ctx))
    ev = next(
        e
        for e in ctx.bus.history
        if e.kind == "gate_decision" and e.data.get("gate") == "transport_retry"
    )
    assert ev.data["endpoint"] == "http://host.example:8080"
    for leak in ("hunter2", "secret", "frag", "user:", "/v1"):
        assert leak not in json.dumps(ev.data)
    # A path segment is a credential slot too (https://proxy/KEY/v1).
    assert nmod._endpoint_id("http://a:b@h/KEY/v1?x=1") == "http://h"
    assert "KEY" not in nmod._endpoint_id("https://proxy.example/KEY/v1")
    assert nmod._endpoint_id("not a url") == "(opaque)"


def test_transport_retry_wait_wakes_on_cancel_and_respects_the_clock(tmp_path, monkeypatch):
    """A retry backoff must not hold the run: cancellation wakes it at once,
    and it never sleeps past the wall-clock budget."""
    import time

    from pxx.backends import native as nmod

    monkeypatch.setattr(nmod, "TRANSIENT_BACKOFF_S", 30.0)

    def always_503(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, text="restarting")

    ctx = make_ctx(tmp_path, settings=Settings(model=ModelRef(base_url="http://h/v1")))

    async def cancel_soon() -> None:
        await asyncio.sleep(0.05)
        ctx.cancel_event.set()

    async def run_both():
        asyncio.get_running_loop().create_task(cancel_soon())
        return await make_backend(always_503).run("task", ctx)

    t0 = time.monotonic()
    outcome = asyncio.run(run_both())
    assert time.monotonic() - t0 < 5.0, "backoff ignored cancellation"
    assert outcome.code is TerminalCode.INTERRUPTED

    # Clock cap: with no wall budget left the wait returns immediately.
    ctx2 = make_ctx(tmp_path, settings=Settings(model=ModelRef(base_url="http://h/v1")))
    monkeypatch.setattr(ctx2.budgets, "remaining_seconds", lambda: 0.0)
    t0 = time.monotonic()
    asyncio.run(nmod._retry_wait(ctx2, 30.0))
    assert time.monotonic() - t0 < 1.0
