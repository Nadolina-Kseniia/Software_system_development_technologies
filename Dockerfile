# ==========================================
# Stage 1: Builder (сборка зависимостей)
# ==========================================
FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim AS builder

# Переменные для uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app

# Сначала ставим только зависимости (кешируется)
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# Затем копируем код и ставим сам проект
COPY README.md ./
COPY src/ ./src/
RUN uv sync --frozen --no-dev

# ==========================================
# Stage 2: Runtime (финальный образ)
# ==========================================
FROM python:3.13-slim-bookworm AS runtime

# Не писать байткод, не буферизировать вывод
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Копируем ТОЛЬКО виртуальное окружение и код из builder'а
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/src /app/src
COPY --from=builder /app/README.md /app/README.md

# Создаем непривилегированного пользователя
RUN useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app
USER appuser

# Добавляем venv в PATH
ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8080

ARG APP_VERSION=0.0.0-dev
ENV APP_VERSION=$APP_VERSION

CMD ["python", "-m", "booking"]
