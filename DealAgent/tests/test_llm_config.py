import pytest
from llm_config import load_config


def test_default_provider_is_github(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.delenv("LLM_MODEL", raising=False)
    monkeypatch.setenv("GITHUB_TOKEN", "t")
    cfg = load_config()
    assert cfg.name == "github"
    assert cfg.base_url == "https://models.github.ai/inference"
    assert cfg.api_key == "t"


def test_ollama_needs_no_key_and_model_can_be_overridden(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("LLM_MODEL", "qwen2.5")
    cfg = load_config()
    assert cfg.base_url == "http://localhost:11434/v1"
    assert cfg.model == "qwen2.5"


def test_openai_requires_key(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(RuntimeError):
        load_config()


def test_unknown_provider(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "bogus")
    with pytest.raises(ValueError):
        load_config()
