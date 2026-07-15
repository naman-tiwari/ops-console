"""
Ops Console — serves the dashboard UI and its data API.

    GET /               the dashboard (static HTML)
    GET /api/summary    aggregated incident + health snapshot
    GET /health         liveness probe

Point it at a live Incident Tracker with INCIDENT_API_URL; without one it
runs in demo mode so the dashboard always renders.
"""
import os
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import __version__
from app.aggregator import fetch_incidents, summarize

INCIDENT_API_URL = os.environ.get("INCIDENT_API_URL", "http://localhost:8000")
STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static")

app = FastAPI(title="Ops Console", version=__version__)


@app.get("/health")
def health():
    return {"status": "ok", "version": __version__}


@app.get("/api/summary")
def api_summary():
    incidents, live = fetch_incidents(INCIDENT_API_URL)
    summary = summarize(incidents)
    summary["source"] = "live" if live else "demo"
    summary["upstream"] = INCIDENT_API_URL
    return summary


@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
