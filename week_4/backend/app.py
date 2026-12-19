import json
import sys
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WEEK4_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = WEEK4_DIR.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from week_4.backend.travel_data import load_destinations
from week_4.backend.workflow import (
    export_itinerary_markdown,
    list_trip_history,
    run_travel_workflow,
)

FRONTEND_DIR = WEEK4_DIR / "frontend"


def create_flask_app():
    """Create a Flask application exposing travel planning REST APIs and serving frontend/."""
    from flask import Flask, jsonify, request, send_from_directory

    app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")

    @app.get("/")
    def index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "AI Travel Planning Multi-Agent System"})

    @app.get("/api/destinations")
    def get_destinations():
        return jsonify({"destinations": load_destinations()})

    @app.get("/api/history")
    def get_history():
        return jsonify({"trips": list_trip_history()})

    @app.post("/api/plan")
    def generate_plan():
        payload = request.get_json(silent=True) or {}
        plan = run_travel_workflow(payload, force_demo=payload.get("force_demo", False), save_outputs=True)
        return jsonify(plan)

    @app.post("/api/export-markdown")
    def export_markdown():
        payload = request.get_json(silent=True) or {}
        md = export_itinerary_markdown(payload)
        return jsonify({"markdown": md})

    return app


class _FallbackTravelHandler(SimpleHTTPRequestHandler):
    """Standard-library HTTP server fallback when Flask is not installed."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)

    def _send_json(self, data: dict, status: int = HTTPStatus.OK):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/health":
            self._send_json({"status": "ok", "service": "AI Travel Planning Multi-Agent System"})
            return
        if self.path == "/api/destinations":
            self._send_json({"destinations": load_destinations()})
            return
        if self.path == "/api/history":
            self._send_json({"trips": list_trip_history()})
            return
        if self.path == "/":
            self.path = "/index.html"
        super().do_GET()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        payload = json.loads(raw.decode("utf-8"))

        if self.path == "/api/plan":
            plan = run_travel_workflow(payload, force_demo=payload.get("force_demo", False), save_outputs=True)
            self._send_json(plan)
            return
        if self.path == "/api/export-markdown":
            md = export_itinerary_markdown(payload)
            self._send_json({"markdown": md})
            return
        self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)


def serve(host: str = "127.0.0.1", port: int = 5004):
    """Start Flask server if available, otherwise fall back to standard-library HTTP server."""
    try:
        app = create_flask_app()
        print(f"[Flask] Serving AI Travel Planning System at http://{host}:{port}")
        app.run(host=host, port=port, debug=False)
    except ImportError:
        print(f"[HTTP Server] Serving AI Travel Planning System at http://{host}:{port}")
        server = ThreadingHTTPServer((host, port), _FallbackTravelHandler)
        server.serve_forever()


if __name__ == "__main__":
    serve()
