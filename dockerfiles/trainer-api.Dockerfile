FROM python:3.11-slim-bookworm

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY trainer/requirements-trainer.txt /app/trainer/requirements-trainer.txt
RUN pip install --no-cache-dir -r /app/trainer/requirements-trainer.txt

COPY scripts/core /app/scripts/core
COPY trainer /app/trainer
COPY utility_models.py /app/utility_models.py

ENV PYTHONPATH=/app/scripts:/app
WORKDIR /app/trainer

EXPOSE 8001
CMD ["python", "-m", "uvicorn", "asgi:app", "--host", "0.0.0.0", "--port", "8001"]
