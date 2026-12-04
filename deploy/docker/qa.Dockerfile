FROM node:22-bookworm-slim AS node-tools
FROM mcr.microsoft.com/playwright/python:v1.57.0-noble
COPY --from=node-tools /usr/local/bin/node /usr/local/bin/node
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
COPY requirements-dev.txt /tmp/requirements-dev.txt
RUN python -m pip install --no-cache-dir -r /tmp/requirements-dev.txt && rm /tmp/requirements-dev.txt
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright PYTHONDONTWRITEBYTECODE=1
WORKDIR /workspace
CMD ["python", "scripts/verify.py", "--static"]
