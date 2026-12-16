"""Authenticated HTTP API for Proton IA Beta (Kaggle runtime)."""
from __future__ import annotations
import hmac, json, os, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

TEAM = None
API_KEY = os.environ.get("PROTON_API_KEY", "")
MAX_BODY = 64 * 1024

class Handler(BaseHTTPRequestHandler):
    server_version = "ProtonIA/0.1"
    def _json(self, status, payload):
        data = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)
    def _authorized(self):
        value = self.headers.get("Authorization", "")
        supplied = value[7:] if value.startswith("Bearer ") else ""
        return bool(API_KEY) and hmac.compare_digest(supplied, API_KEY)
    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/health":
            return self._json(200, {"ok": True, "service": "Proton IA Beta API"})
        if not self._authorized():
            return self._json(401, {"error": "unauthorized"})
        if path == "/v1/status":
            return self._json(200, TEAM.status())
        return self._json(404, {"error": "not_found"})
    def do_POST(self):
        if not self._authorized():
            return self._json(401, {"error": "unauthorized"})
        if urlparse(self.path).path not in ("/v1/mission", "/v1/chat/completions"):
            return self._json(404, {"error": "not_found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > MAX_BODY:
                return self._json(413, {"error": "body_too_large_or_empty"})
            payload = json.loads(self.rfile.read(length))
            prompt = str(payload.get("prompt") or payload.get("message") or "").strip()
            effort = str(payload.get("effort", "Maximum"))
            if not prompt:
                return self._json(400, {"error": "prompt_required"})
            if effort not in ("Low", "Medium", "High", "Very High", "Maximum"):
                return self._json(400, {"error": "invalid_effort"})
            result = TEAM.run(prompt, effort=effort)
            return self._json(200, result)
        except Exception as exc:
            return self._json(500, {"error": "mission_failed", "detail": str(exc)[:500]})
    def log_message(self, fmt, *args):
        print("[Proton API] " + (fmt % args))

def serve(team, host="127.0.0.1", port=7860):
    global TEAM
    TEAM = team
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Proton API pronta em http://{host}:{port}")
    print("Health: GET /health | Status: GET /v1/status | Missão: POST /v1/mission")
    server.serve_forever()
