#!/usr/bin/env python3
import json
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

from pdp7 import PDP7, create_hello_world

HOST = "0.0.0.0"
PORT = 8000
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")


def parse_value(value):
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        return int(value, 0)
    raise ValueError("Program values must be integers or strings")


def parse_program(program):
    if not isinstance(program, list):
        raise ValueError("Program must be a list of words")
    return [parse_value(word) & 0o777777 for word in program]


class PDP7RequestHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        if not raw:
            return {}
        return json.loads(raw.decode("utf-8"))

    def _serve_static(self, path):
        if path == "/":
            path = "/index.html"
        file_path = os.path.normpath(os.path.join(STATIC_DIR, path.lstrip("/")))
        if not file_path.startswith(STATIC_DIR):
            self._send_json({"error": "Forbidden"}, status=403)
            return
        if not os.path.exists(file_path) or not os.path.isfile(file_path):
            self._send_json({"error": "File not found"}, status=404)
            return
        mime_type, _ = mimetypes.guess_type(file_path)
        if mime_type is None:
            mime_type = "application/octet-stream"
        with open(file_path, "rb") as f:
            content = f.read()
        self.send_response(200)
        self.send_header("Content-Type", mime_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        path = urlparse(self.path).path
        if path.startswith("/static/") or path == "/":
            self._serve_static(path)
            return

        if path == "/hello":
            pdp7 = PDP7()
            pdp7.load_program(create_hello_world(), 0)
            steps = pdp7.run(max_steps=1000)
            self._send_json({
                "output": "".join(pdp7.console_output),
                "steps": steps,
                "registers": {
                    "pc": oct(pdp7.pc),
                    "ac": oct(pdp7.ac),
                    "mq": oct(pdp7.mq),
                    "link": pdp7.link,
                },
            })
            return

        self._send_json({"error": "Endpoint not found"}, status=404)

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/run":
            self._send_json({"error": "Endpoint not found"}, status=404)
            return

        try:
            data = self._read_json()
            program = parse_program(data.get("program", []))
            start_addr = parse_value(data.get("start_addr", 0)) & 0o7777
            max_steps = int(data.get("max_steps", 1000))

            pdp7 = PDP7()
            pdp7.load_program(program, start_addr)
            steps = pdp7.run(max_steps=max_steps)

            self._send_json({
                "output": "".join(pdp7.console_output),
                "steps": steps,
                "registers": {
                    "pc": oct(pdp7.pc),
                    "ac": oct(pdp7.ac),
                    "mq": oct(pdp7.mq),
                    "link": pdp7.link,
                },
            })
        except Exception as exc:
            self._send_json({"error": str(exc)}, status=400)

    def log_message(self, format, *args):
        return


def run_server(host=HOST, port=PORT):
    server = HTTPServer((host, port), PDP7RequestHandler)
    print(f"Starting PDP-7 API server on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
