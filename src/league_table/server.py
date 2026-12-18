"""Local HTTP server: page + JSON API on 127.0.0.1:17980 only."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import analyze, demo_data
from .web import PAGE

PORT = 17980


def health():
    return {"ok": True, "agente": "ara1798", "porta": PORT}


class Handler(BaseHTTPRequestHandler):
    def _json(self, code, body):
        raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/":
            raw = PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        elif self.path == "/api/health":
            self._json(200, health())
        elif self.path == "/api/demo":
            self._json(200, analyze(demo_data()))
        else:
            self._json(404, {"ok": False, "error": "not found"})

    def do_POST(self):
        if self.path != "/api/table":
            self._json(404, {"ok": False, "error": "not found"})
            return
        try:
            length = min(int(self.headers.get("Content-Length") or 0), 1_000_000)
            data = json.loads(self.rfile.read(length) or b"{}")
            self._json(200, analyze(data))
        except (ValueError, json.JSONDecodeError) as exc:
            self._json(400, {"ok": False, "error": str(exc)})

    def log_message(self, *args):
        pass


def serve(port=PORT):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"ARA 1798 League Table Calculator at http://127.0.0.1:{port}/ (Ctrl+C to stop)")
    server.serve_forever()
