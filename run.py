"""Entrée locale du service Health, équivalente à main:app dans Docker."""
import os

import uvicorn


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=os.getenv("PYTUNE_BIND_HOST", "127.0.0.1"),
        port=8010,
        reload=False,
    )
