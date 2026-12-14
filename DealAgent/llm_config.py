"""LLM provider configuration, selected with the LLM_PROVIDER environment variable.

All providers speak the OpenAI-compatible API, so only base_url, key and model differ.

  github  (default) GitHub Models - free tier, authenticates with a GitHub token
  ollama            local model via Ollama - free, no key
  openai            OpenAI API - paid, needs OPENAI_API_KEY

LLM_MODEL overrides the provider's default model.
"""

import os
import subprocess
from dataclasses import dataclass


@dataclass(frozen=True)
class ProviderConfig:
    name: str
    base_url: str | None
    api_key: str
    model: str


def _github_token() -> str:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        return token
    try:  # fall back to the GitHub CLI login
        out = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True)
        return out.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        raise RuntimeError("No GitHub token: set GITHUB_TOKEN or run `gh auth login`.") from None


def load_config() -> ProviderConfig:
    name = os.environ.get("LLM_PROVIDER", "github").lower()
    model_override = os.environ.get("LLM_MODEL")

    if name == "github":
        return ProviderConfig(
            name,
            "https://models.github.ai/inference",
            _github_token(),
            model_override or "openai/gpt-4o-mini",
        )
    if name == "ollama":
        return ProviderConfig(
            name,
            os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
            "ollama",  # required by the SDK, ignored by Ollama
            model_override or "llama3.1",
        )
    if name == "openai":
        key = os.environ.get("OPENAI_API_KEY")
        if not key:
            raise RuntimeError("OPENAI_API_KEY is not set.")
        return ProviderConfig(name, None, key, model_override or "gpt-4o-mini")
    raise ValueError(f"Unknown LLM_PROVIDER '{name}' (use github, ollama or openai).")
