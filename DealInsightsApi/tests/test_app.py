import app as app_module
from fastapi.testclient import TestClient

client = TestClient(app_module.app)


def test_validation_rejects_short_question():
    assert client.post("/ask", json={"question": "x"}).status_code == 422


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_ask_returns_agent_answer(monkeypatch):
    monkeypatch.setattr(app_module, "run", lambda q: f"echo: {q}")
    r = client.post("/ask", json={"question": "top deals?"})
    assert r.status_code == 200
    assert r.json() == {"answer": "echo: top deals?"}


def test_ask_maps_failures_to_502(monkeypatch):
    def boom(_: str) -> str:
        raise RuntimeError("llm down")

    monkeypatch.setattr(app_module, "run", boom)
    r = client.post("/ask", json={"question": "top deals?"})
    assert r.status_code == 502
    assert "llm down" in r.json()["detail"]
