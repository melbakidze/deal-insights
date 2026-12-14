"""CLI agent that answers questions about a deals CSV using LLM tool calling.

Agent loop: reason (LLM) -> act (deterministic tool) -> observe (tool result) -> repeat.
"""

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pandas as pd
from llm_config import load_config
from openai import OpenAI
from openai.types.chat import ChatCompletionToolParam

MAX_STEPS = 5  # guard against endless agent loops
DEALS_PATH = Path(__file__).parent / "deals.csv"  # columns: name, sector, amount, year

_df: pd.DataFrame | None = None
_client: OpenAI | None = None
_model: str | None = None


def get_deals() -> pd.DataFrame:
    global _df
    if _df is None:
        _df = pd.read_csv(DEALS_PATH)
    return _df


def get_client() -> OpenAI:
    # Created lazily so importing this module needs no credentials.
    global _client, _model
    if _client is None:
        cfg = load_config()
        _client = OpenAI(base_url=cfg.base_url, api_key=cfg.api_key)
        _model = cfg.model
    return _client


def get_model() -> str:
    get_client()
    assert _model is not None
    return _model


def top_deals(n: int = 5) -> str:
    return get_deals().nlargest(n, "amount").to_json(orient="records")


def total_by_sector() -> str:
    return get_deals().groupby("sector")["amount"].sum().to_json()


TOOLS: dict[str, Callable[..., str]] = {
    "top_deals": top_deals,
    "total_by_sector": total_by_sector,
}

# Tool schemas are plain JSON Schema.
SCHEMAS: list[ChatCompletionToolParam] = [
    {
        "type": "function",
        "function": {
            "name": "top_deals",
            "description": "Largest deals by amount",
            "parameters": {
                "type": "object",
                "properties": {"n": {"type": "integer", "minimum": 1}},
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "total_by_sector",
            "description": "Sum of deal amounts per sector",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


def execute_tool(name: str, raw_arguments: str | None) -> str:
    """Run a tool requested by the LLM; errors are returned to the model, not raised."""
    tool = TOOLS.get(name)
    if tool is None:
        return json.dumps({"error": f"unknown tool: {name}"})
    try:
        args = json.loads(raw_arguments or "{}")
        return tool(**args)
    except (json.JSONDecodeError, TypeError, ValueError) as e:
        return json.dumps({"error": f"bad arguments: {e}"})


def run(question: str) -> str:
    messages: list[Any] = [{"role": "user", "content": question}]
    for _ in range(MAX_STEPS):
        resp = get_client().chat.completions.create(
            model=get_model(), messages=messages, tools=SCHEMAS
        )
        msg = resp.choices[0].message
        if not msg.tool_calls:
            return msg.content or ""
        messages.append(msg)
        for call in msg.tool_calls:  # LLM -> tool -> LLM
            if call.type != "function":
                continue
            result = execute_tool(call.function.name, call.function.arguments)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
    return "Too many steps"


if __name__ == "__main__":
    print(run(input("Question: ")))
