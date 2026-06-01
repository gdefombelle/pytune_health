<file name=main.py path=/Users/gabrieldefombelle/Documents/PYTUNE-PLATFORM/src/services/pytune_health>from pathlib import Path
import asyncio
from checks import (
    check_redis,
    check_postgres,
    check_rabbitmq,
    check_eigenvertex,
    check_minio,
    check_http_service,
    check_system,
    check_ollama,
)
from config import (
    SERVICES,
    EIGENVERTEX_URL,
    MINIO_URL,
    OLLAMA_URL,
)

BASE_DIR = Path(__file__).resolve().parent
STATUS_HTML = (BASE_DIR / "templates" / "status.html").read_text(encoding="utf-8")

# ... rest of the file ...

async def some_health_check_function():
    # --------------------------------------------
    # External services
    # --------------------------------------------
    eigenvertex_ok, minio_ok, ollama_ok = await asyncio.gather(
        check_eigenvertex(session, EIGENVERTEX_URL),
        check_minio(session, MINIO_URL),
        check_ollama(session, OLLAMA_URL),
    )

    # ... rest of the function ...

    if not redis_ok.get("ok"):
        status = "degraded"
        reason = "redis_down"
    elif not postgres_ok.get("ok"):
        status = "degraded"
        reason = "postgres_down"
    elif not rabbitmq_ok.get("ok"):
        status = "degraded"
        reason = "rabbitmq_down"
    elif not eigenvertex_ok.get("ok"):
        status = "degraded"
        reason = "eigenvertex_down"
    elif not minio_ok.get("ok"):
        status = "degraded"
        reason = "minio_down"
    elif not ollama_ok.get("ok"):
        status = "degraded"
        reason = "ollama_down"

    infra = {
        "redis": redis_ok,
        "postgres": postgres_ok,
        "rabbitmq": rabbitmq_ok,
        "eigenvertex": eigenvertex_ok,
        "minio": minio_ok,
        "ollama": ollama_ok,
    }

    # ... rest of the function ...
</file>

<file name=config.py path=/Users/gabrieldefombelle/Documents/PYTUNE-PLATFORM/src/services/pytune_health>import os

# ---------- Redis ----------
REDIS_URL = os.getenv("REDIS_URL","redis://localhost:6379")

# ---------- Postgres ----------
POSTGRES_URL = os.getenv("POSTGRES_URL","postgresql://user:password@localhost/dbname")

# ---------- RabbitMQ ----------
RABBITMQ_URL = os.getenv("RABBITMQ_URL","amqp://guest:guest@localhost/")

# ---------- EigenVertex ----------
EIGENVERTEX_URL = os.getenv("EIGENVERTEX_URL", "https://api.eigenvertex.com/health")

# ---------- MinIO ----------
MINIO_URL = os.getenv("MINIO_URL","http://localhost:9000")

# ---------- Ollama ----------
OLLAMA_URL = os.getenv("OLLAMA_URL","http://localhost:11434")

# ---------- Services ----------
SERVICES = {
    # service definitions here
}
</file>

<file name=status.html path=/Users/gabrieldefombelle/Documents/PYTUNE-PLATFORM/src/services/pytune_health/templates><!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <title>Status</title>
</head>
<body>
    <div id="status-cards">
        <!-- Other service cards -->
        <div class="card" id="card-eigenvertex" data-key="eigenvertex">
            <h2>EigenVertex</h2>
            <p>Status: <span id="status-eigenvertex">Unknown</span></p>
        </div>
        <!-- Other service cards -->
    </div>

    <script>
        async function fetchStatus() {
            const response = await fetch('/status');
            const data = await response.json();

            // Update EigenVertex status
            document.getElementById('status-eigenvertex').textContent = data.infra.eigenvertex.ok ? 'OK' : 'Down';

            // Update other statuses...
        }

        fetchStatus();
        setInterval(fetchStatus, 30000);
    </script>
</body>
</html>
</file>