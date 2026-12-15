"""HTTP interface for hosting Jarvis on Render."""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import jarvis


MAX_BODY_BYTES = 16_384
MAX_MESSAGE_LENGTH = 1_000
INDEX = Path(__file__).with_name("index.html")


class JarvisHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/healthz":
            self._send_json(200, {"status": "ok"})
            return
        if self.path == "/":
            content = INDEX.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return
        self._send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:
        if self.path != "/chat":
            self._send_json(404, {"error": "Not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            self._send_json(400, {"error": "A valid Content-Length is required"})
            return

        if length < 0:
            self._send_json(400, {"error": "Invalid request length"})
            return
        if length > MAX_BODY_BYTES:
            self._send_json(413, {"error": "Request body is too large"})
            return

        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send_json(400, {"error": "Request body must be valid JSON"})
            return

        message = payload.get("message") if isinstance(payload, dict) else None
        if not isinstance(message, str):
            self._send_json(400, {"error": "JSON field 'message' must be a string"})
            return
        if len(message) > MAX_MESSAGE_LENGTH:
            self._send_json(413, {"error": "Message is too long"})
            return

        reply = jarvis.respond(message)
        self._send_json(200, {"reply": reply or "Goodbye."})

    def _send_json(self, status: int, payload: dict[str, object]) -> None:
        content = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


def main() -> None:
    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), JarvisHandler)
    print(f"Jarvis web service listening on port {port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Jarvis.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
