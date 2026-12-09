"""Minimal JSON API + page over the job feed (stdlib only).

Run locally:  python -m jobfeed.server        (PORT env var, default 8000)
On Vercel:    app.py exposes `app` (WSGI) from this module.

GET /jobs?city=Pune&q=analyst[&all=1]  -> JSON list, newest first
GET /                                  -> mobile-first feed page (web/index.html)
GET /health                            -> {"ok": true}
"""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

from jobfeed.feed import load, search

JOBS = load()
INDEX_HTML = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web", "index.html")

def _json(status, body):
    return status, "application/json; charset=utf-8", json.dumps(body, ensure_ascii=False).encode("utf-8")

def route(path, query):
    """Return (status, content_type, body_bytes) for a GET request."""
    qs = {k: v[-1] for k, v in parse_qs(query or "").items()}
    path = path.rstrip("/") or "/"
    if path in ("/jobs", "/api/jobs"):
        fresher_only = qs.get("all", "").lower() not in ("1", "true", "yes")
        return _json(200, search(JOBS, city=qs.get("city"), role_contains=qs.get("q"), fresher_only=fresher_only))
    if path in ("/", "/index.html"):
        with open(INDEX_HTML, "rb") as f:
            return 200, "text/html; charset=utf-8", f.read()
    if path == "/health":
        return _json(200, {"ok": True, "endpoints": ["/", "/jobs?city=Pune&q=analyst"]})
    return _json(404, {"error": "not found"})

_REASONS = {200: "OK", 404: "Not Found", 405: "Method Not Allowed"}

def app(environ, start_response):
    """WSGI app (used by Vercel)."""
    if environ.get("REQUEST_METHOD", "GET") not in ("GET", "HEAD"):
        status, ctype, body = _json(405, {"error": "method not allowed"})
    else:
        status, ctype, body = route(environ.get("PATH_INFO", "/"), environ.get("QUERY_STRING", ""))
    start_response(f"{status} {_REASONS.get(status, '')}".strip(), [
        ("Content-Type", ctype), ("Content-Length", str(len(body))), ("Access-Control-Allow-Origin", "*")])
    return [b"" if environ.get("REQUEST_METHOD") == "HEAD" else body]

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path, _, query = self.path.partition("?")
        status, ctype, body = route(path, query)
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

def main():
    port = int(os.environ.get("PORT", "8000"))
    print(f"Serving on http://0.0.0.0:{port}/")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()

if __name__ == "__main__":
    main()
