"""Vercel entrypoint: Vercel's Python runtime looks for a WSGI/ASGI `app` in app.py."""
from jobfeed.server import app  # noqa: F401
