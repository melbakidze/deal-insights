# python-interview-tools

Two small Python tools for .NET-to-Python interview prep (agentic AI + REST), as a Visual Studio solution (`PythonInterviewTools.sln`, needs the *Python development* workload).

| Project | What it is |
|---|---|
| `DealAgent` | CLI agent: OpenAI tool calling over `deals.csv` (reason -> act -> observe loop, step limit, deterministic pandas tools, errors fed back to the LLM) |
| `DealInsightsApi` | FastAPI wrapper (`POST /ask`, `GET /health`) that a .NET service can call; Pydantic validation, Swagger at `/docs` |

## Setup

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
$env:OPENAI_API_KEY = "sk-..."   # only needed for real LLM calls; tests mock it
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
docker run -p 8000:8000 -e OPENAI_API_KEY deal-insights
```
