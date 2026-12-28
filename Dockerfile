FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir . && mkdir /data && useradd app && chown app /data
USER app
ENV NASA_SENTINEL_DB=/data/nasa_sentinel.db
CMD ["uvicorn", "nasa_sentinel.api:build", "--factory", "--host", "0.0.0.0", "--port", "8000"]
