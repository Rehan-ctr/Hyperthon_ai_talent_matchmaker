from __future__ import annotations

# Vercel Python entrypoint expects a WSGI/ASGI callable named 'app'
# Reuse the FastAPI app defined in aitm.api
from aitm.api import app  # noqa: F401


