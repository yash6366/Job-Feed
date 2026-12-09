"""Minimal JSON API over the job feed (stdlib only).

Run:  python -m jobfeed.server        (PORT env var, default 8000)
GET /jobs?city=Pune&q=analyst[&all=1]  -> JSON list, newest first
GET /                                  -> mobile-first feed page (web/index.html)
GET /health                            -> {"ok": true}
"""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

from jobfeed.feed import load, search

JOBS = load()
INDEX_HTML = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web", "index.html")

class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        qs = {k: v[-1] for k, v in parse_qs(url.query).items()}
        path = url.path.rstrip("/") or "/"
        if path in ("/jobs", "/api/jobs"):   # /api/jobs is the Vercel function path
            fresher_only = qs.get("all", "").lower() not in ("1", "true", "yes")
            self._send(200, search(JOBS, city=qs.get("city"), role_contains=qs.get("q"), fresher_only=fresher_only))
        elif path in ("/", "/index.html"):
            with open(INDEX_HTML, "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif path == "/health":
            self._send(200, {"ok": True, "endpoints": ["/", "/jobs?city=Pune&q=analyst"]})
        else:
            self._send(404, {"error": "not found"})

def main():
    port = int(os.environ.get("PORT", "8000"))
    print(f"Serving on http://0.0.0.0:{port}/jobs")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()

if __name__ == "__main__":
    main()
