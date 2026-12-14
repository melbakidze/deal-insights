# deal-insights

Two small Python tools for querying deal data with an LLM agent and exposing it over REST, as a Visual Studio solution (`DealInsights.sln`, needs the *Python development* workload).

| Project | What it is |
|---|---|
| `DealAgent` | CLI agent: OpenAI tool calling over `deals.csv` (reason -> act -> observe loop, step limit, deterministic pandas tools, errors fed back to the LLM) |
| `DealInsightsApi` | FastAPI wrapper (`POST /ask`, `GET /health`) that a .NET service can call; Pydantic validation, Swagger at `/docs` |

## Setup

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
# LLM provider (default: github, free). Tests mock the LLM.
```

Visual Studio picks up `.venv` automatically (both projects reference it).

## Run

```powershell
python DealAgent\agent.py
cd DealInsightsApi; uvicorn app:app --reload   # http://localhost:8000/docs
```

## Quality

```powershell
pytest          # from repo root
ruff check .
mypy DealAgent DealInsightsApi
```

## Docker

```powershell
docker build -f DealInsightsApi/Dockerfile -t deal-insights .
docker run -p 8000:8000 -e LLM_PROVIDER=openai -e OPENAI_API_KEY deal-insights
```

## LLM provider

Choose with `LLM_PROVIDER` (optionally override the model with `LLM_MODEL`):

| Value | Cost | Needs |
|---|---|---|
| `github` (default) | Free tier | GitHub token (`GITHUB_TOKEN`, or `gh auth login`) |
| `ollama` | Free, local | Ollama running with a tool-calling model, e.g. `ollama pull llama3.1` |
| `openai` | Paid | `OPENAI_API_KEY` |

