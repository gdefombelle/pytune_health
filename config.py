import os
from urllib.parse import quote_plus

# ---------- Redis ----------
REDIS_HOST = os.getenv("REDIS_HOST", "pytune-redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "")

REDIS_URL = os.getenv("REDIS_URL") or (
    f"redis://:{quote_plus(REDIS_PASSWORD)}@{REDIS_HOST}:{REDIS_PORT}"
    if REDIS_PASSWORD
    else f"redis://{REDIS_HOST}:{REDIS_PORT}"
)

# ---------- Postgres ----------
DB_HOST = os.getenv("DB_HOST", "postgres")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_USER = os.getenv("FASTAPI_USER", "fastapi_user")
DB_PASSWORD = os.getenv("FASTAPI_PWD", "changeme")
DB_NAME = os.getenv("DB_NAME", "pianos")

POSTGRES_DSN = (
    f"postgres://{quote_plus(DB_USER)}:{quote_plus(DB_PASSWORD)}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# ---------- RabbitMQ ----------
# RabbitMQ
RABBIT_HOST = os.getenv("RABBIT_HOST", "rabbitmq")
RABBIT_PORT = int(os.getenv("RABBIT_PORT", "5672"))
RABBIT_USER = os.getenv("RABBIT_USER", "admin")
RABBIT_PASSWORD = os.getenv("RABBIT_PASSWORD", "MyStr0ngP@ss2024!")


# ---------- EigenVertex ----------
# TEMPORARY: PyTune Health currently runs on the same Docker host/network as EigenVertex.
# Calling https://api.eigenvertex.com/health from inside the pytune_health container can loop
# back through the public Nginx/TLS path and hang depending on host/network routing.
# For now we probe the local Docker service directly.
# When EigenVertex moves to its own machine, set EIGENVERTEX_URL to the public HTTPS endpoint:
#   https://api.eigenvertex.com/health
EIGENVERTEX_URL = os.getenv(
    "EIGENVERTEX_URL",
    "http://eigenvertex_backend:8100/health",
)

# ---------- MinIO ----------
MINIO_HOST = os.getenv("MINIO_HOST", "minio")
MINIO_PORT = int(os.getenv("MINIO_PORT", "9000"))
MINIO_URL = os.getenv("MINIO_URL") or f"http://{MINIO_HOST}:{MINIO_PORT}"


# ---------- Mode Docker ou pas ----------
DOCKERIZED = os.getenv("DOCKERIZED", "0") == "1"

if DOCKERIZED:
    # ➜ on parle directement aux containers dans le réseau Docker
    SERVICES = {
        "oauth":  "http://pytune_oauth:8000",
        "ai_router": "http://pytune_ai_router:8006",
        "piano":  "http://pytune_piano:8001",
        "user":   "http://pytune_user:8002",
        "admin":  "http://pytune_admin:8003",
        "stream": "http://pytune_stream:8009",
        "diagnosis": "http://pytune_diagnosis:8008",
        "storage":   "http://pytune_storage:8005",
        "llm_proxy": "http://pytune_llm_proxy:8007",
        "pkce": "http://pytune_pkce:8004",
        "web":       "http://pytune_web:3000",
        "marketplace": "http://pytune_marketplace:8012",
       
    }
else:
    # Le lanceur local fournit les SERVICE_*_URL de ce workspace.
    SERVICES = {
        "oauth": os.getenv("SERVICE_OAUTH_URL",      "https://oauth.pytune.com"),
        "ai_router": os.getenv("SERVICE_AI_ROUTER_URL", "https://ai-router.pytune.com"),
        "piano": os.getenv("SERVICE_PIANO_URL",      "https://pianos.pytune.com"),
        "user": os.getenv("SERVICE_USER_URL",        "https://user.pytune.com"),
        "admin": os.getenv("SERVICE_ADMIN_URL",      "https://admin.pytune.com"),
        "stream": os.getenv("SERVICE_STREAM_URL",    "https://stream.pytune.com"),
        "diagnosis": os.getenv("SERVICE_DIAG_URL",   "https://diagnosis.pytune.com"),
        "storage": os.getenv("SERVICE_STORAGE_URL",  "https://storage.pytune.com"),
        "llm_proxy": os.getenv("SERVICE_LLM_URL",    "https://llm.pytune.com"),
        "pkce": os.getenv("SERVICE_PKCE_URL",   "https://pkce.pytune.com"),
        "web": os.getenv("SERVICE_WEB_URL",          "https://studio.pytune.com"),
        "marketplace": os.getenv("SERVICE_MARKETPLACE_URL", "https://marketplace.pytune.com"),
    }

    if os.getenv("SERVICE_PDF_RENDERER_URL"):
        SERVICES["pdf_renderer"] = os.environ["SERVICE_PDF_RENDERER_URL"] + "/openapi.json"
