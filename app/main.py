"""ASGI compatibility entrypoint for uvicorn app.main:app from repository root."""

from pathlib import Path
import sys

# Ensure backend modules (agents, engine, integrations, etc.) are importable.
BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from main import app  # noqa: E402
