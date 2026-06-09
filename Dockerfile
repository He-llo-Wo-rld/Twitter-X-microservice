FROM python:3.14-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

# Build needs pyproject.toml, README.md (readme field) and the app package
COPY pyproject.toml README.md ./
COPY app/ ./app/

RUN uv pip install --system --no-cache .

# Run as a non-root user
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
