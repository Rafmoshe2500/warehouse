# ---- Builder stage ----
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /build

COPY requirements.txt .
RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --upgrade pip \
    && /opt/venv/bin/pip install -r requirements.txt

# ---- Runtime stage (OpenShift Restricted SCC compliant) ----
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    MCP_HOST="0.0.0.0" \
    MCP_PORT="8080" \
    MCP_TRANSPORT="streamable-http" \
    MCP_STATELESS_HTTP="true"

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv
COPY app ./app

# OpenShift assigns an arbitrary non-root UID in GID 0 (root group).
# Grant group 0 read/execute permissions and default to non-root UID 1001.
RUN chgrp -R 0 /app /opt/venv \
    && chmod -R g=u /app /opt/venv

USER 1001

EXPOSE 8080

CMD ["python", "-m", "app.server"]
