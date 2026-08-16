FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MODEL_PATH=/app/models/classifier.joblib

WORKDIR /app

RUN pip install --no-cache-dir uv==0.9.8

COPY pyproject.toml uv.lock* ./
RUN uv sync --no-dev --no-install-project

COPY app ./app
COPY shared ./shared
COPY training ./training
COPY data ./data
COPY models ./models

RUN .venv/bin/python -m training.train

EXPOSE 8000

CMD [".venv/bin/uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
