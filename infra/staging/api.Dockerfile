FROM ghcr.io/astral-sh/uv:0.12.21@sha256:a7aed3216253ee804de3e2d8afa5073baa1a177335345d43845cd4165e43b711 AS uv
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_PYTHON_DOWNLOADS=never UV_NO_DEV=1 PATH="/app/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY pyproject.toml uv.lock .python-version ./
COPY classroom ./classroom
COPY alembic.ini ./
COPY migrations ./migrations
RUN uv sync --locked --no-editable && useradd --create-home classroom
USER classroom
# Exercise the locked fallback independently of the base image's optional legacy aliases.
RUN PYTHONTZPATH="" python -c "from zoneinfo import ZoneInfo; ZoneInfo('Asia/Calcutta'); ZoneInfo('Asia/Kolkata')"
CMD ["uvicorn", "classroom.http.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]