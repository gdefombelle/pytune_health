from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import aiohttp
import asyncio
import time
import logging

from checks import (
    check_redis,
    check_postgres,
    check_rabbitmq,
    check_minio,
    check_http_service,
    check_system,
    check_ollama,
)

from checks_workers import (
    check_email_worker,
    check_piano_worker,
)

from config import (
    SERVICES,
    MINIO_URL,
    OLLAMA_URL,
)

# ---------------------------------------------------------
# Setup
# ---------------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("pytune_health")

app = FastAPI(title="PyTune Health Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent
STATUS_HTML = (BASE_DIR / "templates" / "status.html").read_text(encoding="utf-8")

HTTP_TIMEOUT = aiohttp.ClientTimeout(total=5)


# ---------------------------------------------------------
# HEALTH API
# ---------------------------------------------------------
@app.get("/health")
async def health():
    started = time.perf_counter()

    try:
        async with aiohttp.ClientSession(timeout=HTTP_TIMEOUT) as session:

            # --------------------------------------------
            # Microservices
            # --------------------------------------------
            service_tasks = {
                name: check_http_service(name, url, session)
                for name, url in SERVICES.items()
            }

            service_results = await asyncio.gather(
                *service_tasks.values(),
                return_exceptions=True,
            )

            services = {}
            for (name, _), result in zip(service_tasks.items(), service_results):
                if isinstance(result, Exception):
                    services[name] = {"ok": False, "error": str(result)}
                else:
                    services[name] = result

            # --------------------------------------------
            # External services
            # --------------------------------------------
            # TEMPORARY: EigenVertex is being separated from PyTune.
            # We keep the card visible in the status UI, but we do not probe it for now.
            # Result: EigenVertex is displayed as grey/unknown and cannot degrade PyTune health.
            eigenvertex_ok = {
                "ok": None,
                "status": "DISABLED",
                "reason": "temporarily_disabled_while_decoupling_eigenvertex_from_pytune",
            }

            minio_ok, ollama_ok = await asyncio.gather(
                check_minio(session, MINIO_URL),
                check_ollama(session, OLLAMA_URL),
            )

            # --------------------------------------------
            # Workers (non bloquants)
            # --------------------------------------------
            email_worker_ok, piano_worker_ok = await asyncio.gather(
                asyncio.to_thread(check_email_worker),
                asyncio.to_thread(check_piano_worker),
            )

    except Exception as e:
        logger.exception("Health root failure")
        return {
            "status": "offline",
            "ok": False,
            "reason": f"health_service_failure: {str(e)}",
        }

    # -----------------------------------------------------
    # Core infrastructure checks (critical)
    # -----------------------------------------------------
    redis_ok, postgres_ok, rabbit_ok = await asyncio.gather(
        check_redis(),
        check_postgres(),
        check_rabbitmq(),
    )

    system_info = check_system()

    # -----------------------------------------------------
    # GLOBAL STATUS LOGIC (priority driven)
    # -----------------------------------------------------
    status = "online"
    reason = "all_ok"

    # 🔴 CRITICAL
    if not redis_ok.get("ok"):
        status = "offline"
        reason = "redis_down"

    elif not postgres_ok.get("ok"):
        status = "offline"
        reason = "postgres_down"

    # 🟠 DEGRADATION LAYER
    elif any(not r.get("ok") for r in services.values()):
        status = "degraded"
        reason = "microservice_down"

    elif not rabbit_ok.get("ok"):
        status = "degraded"
        reason = "rabbitmq_down"

    elif not minio_ok.get("ok"):
        status = "degraded"
        reason = "minio_down"

    elif ollama_ok.get("ok") is False:
        status = "degraded"
        reason = "ollama_down"

    elif email_worker_ok.get("ok") is False:
        status = "degraded"
        reason = "email_worker_down"

    total_rtt = (time.perf_counter() - started) * 1000

    return {
        "status": status,
        "ok": status == "online",
        "degraded": status == "degraded",
        "reason": reason,
        "rtt_ms": round(total_rtt, 2),
        "target": "pytune_platform",

        "infra": {
            "redis": redis_ok,
            "postgres": postgres_ok,
            "rabbitmq": rabbit_ok,
            "eigenvertex": eigenvertex_ok,
            "minio": minio_ok,
            "ollama": ollama_ok,
        },

        "services": services,

        "workers": {
            "email_worker": email_worker_ok,
            "piano_worker": piano_worker_ok,
        },

        "system": system_info,
    }


# ---------------------------------------------------------
# STATUS PAGE
# ---------------------------------------------------------
@app.get("/status", response_class=HTMLResponse)
async def status_page():
    return HTMLResponse(content=STATUS_HTML)