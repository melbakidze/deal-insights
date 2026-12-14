# Build from the repo root:
#   docker build -f DealInsightsApi/Dockerfile -t deal-insights .
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY DealAgent/agent.py DealAgent/llm_config.py DealAgent/deals.csv ./
COPY DealInsightsApi/app.py ./
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
