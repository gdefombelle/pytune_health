FROM python:3.12-slim

WORKDIR /app

# dépendances système minimales
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
 && rm -rf /var/lib/apt/lists/*

# Installer les deps Python
RUN pip install --no-cache-dir \
    fastapi \
    "uvicorn[standard]" \
    aiohttp \
    asyncpg \
    "redis[hiredis]" \
    python-dotenv \
    aio-pika \
    celery \
    psutil

# Copier le code
COPY . .

# On dit au code qu'on est dans Docker
ENV DOCKERIZED=1

# TEMPORARY: while EigenVertex runs on the same host as PyTune,
# avoid calling the public HTTPS endpoint from inside the container
# because it can loop back through Nginx/TLS and hang.
# When EigenVertex moves to its own machine, override this env var with:
#   EIGENVERTEX_URL=https://api.eigenvertex.com/health
ENV EIGENVERTEX_URL=http://eigenvertex_backend:8100/health

# Port interne
EXPOSE 8010

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8010"]