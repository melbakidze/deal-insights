import json
from types import SimpleNamespace

import agent
import pytest


def test_top_deals_returns_largest_first():
    rows = json.loads(agent.top_deals(2))
    assert [r["name"] for r in rows] == ["Delta Energy", "Ionic Power"]


def test_total_by_sector():
    totals = json.loads(agent.total_by_sector())
    assert totals["Technology"] == 230_000_000


@pytest.mark.parametrize(
    "name,args",
    [("nope", "{}"), ("top_deals", "not json"), ("top_deals", '{"bogus": 1}')],
)
def test_execute_tool_reports_errors(name, args):
    assert "error" in json.loads(agent.execute_tool(name, args))


def _response(message):
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def test_run_calls_tool_then_answers(monkeypatch):
    call = SimpleNamespace(
        id="1", type="function", function=SimpleNamespace(name="top_deals", arguments='{"n": 1}')
    )
    replies = iter(
        [
            _response(SimpleNamespace(tool_calls=[call], content=None)),
            _response(SimpleNamespace(tool_calls=None, content="Delta Energy")),
        ]
    )
    fake = SimpleNamespace(
        chat=SimpleNamespace(completions=SimpleNamespace(create=lambda **_: next(replies)))
    )
    monkeypatch.setattr(agent, "get_client", lambda: fake)
    monkeypatch.setattr(agent, "get_model", lambda: "test-model")
    assert agent.run("biggest deal?") == "Delta Energy"


def test_run_stops_after_max_steps(monkeypatch):
    call = SimpleNamespace(
        id="1", type="function", function=SimpleNamespace(name="total_by_sector", arguments="{}")
    )
    looping = _response(SimpleNamespace(tool_calls=[call], content=None))
    fake = SimpleNamespace(
        chat=SimpleNamespace(completions=SimpleNamespace(create=lambda **_: looping))
    )
    monkeypatch.setattr(agent, "get_client", lambda: fake)
    monkeypatch.setattr(agent, "get_model", lambda: "test-model")
    assert agent.run("loop forever") == "Too many steps"
