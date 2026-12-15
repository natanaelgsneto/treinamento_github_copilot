FROM python:3.11-slim AS builder

ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /build

COPY requirements.txt ./
COPY requirements/ ./requirements/
RUN pip wheel --wheel-dir /wheels -r requirements/base.txt


FROM python:3.11-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    API_HOST=0.0.0.0 \
    API_PORT=8007

WORKDIR /app

COPY --from=builder /wheels /wheels
COPY requirements.txt ./
COPY requirements/ ./requirements/
RUN pip install --no-index --find-links=/wheels -r requirements/base.txt \
    && rm -rf /wheels

COPY app/ ./app/
COPY main.py ./

RUN groupadd --gid 1000 appuser \
    && useradd --uid 1000 --gid appuser --shell /bin/bash --create-home appuser \
    && mkdir -p /app/logs \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 8007

HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD python -c "import os,urllib.request,sys; url=f\"http://127.0.0.1:{os.getenv('API_PORT','8007')}/health\"; sys.exit(0 if urllib.request.urlopen(url,timeout=5).status==200 else 1)"

CMD ["sh", "-c", "exec python -m uvicorn main:app --host \"${API_HOST:-0.0.0.0}\" --port \"${API_PORT:-8007}\""]
