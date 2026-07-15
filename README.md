# Ops Console

![CI](https://github.com/naman-tiwari/ops-console/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.12-blue)
![Docker](https://img.shields.io/badge/docker-compose-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)
![Tests](https://img.shields.io/badge/tests-6%20passing-brightgreen)

A live operations dashboard that consumes my [Incident Tracker API](https://github.com/naman-tiwari/incident-tracker-api)
and turns raw incident data into an at-a-glance system-health view: open counts
by severity, a health verdict (HEALTHY → WATCH → DEGRADED → CRITICAL), oldest
unresolved incident, and an auto-refreshing incident table.

**This is the integration piece of my portfolio** — it connects my other
projects into one running system.

---

## Why this project

Individual services are easy; systems are where engineering gets real. This
project demonstrates:

| Concern | How it's handled |
|---|---|
| **Service integration** | The console consumes the Incident Tracker's REST API over the network — two independent services, one system |
| **Graceful degradation** | If the upstream API is down, the console flips to clearly-labelled demo data instead of crashing. A dashboard that dies during an outage is useless precisely when you need it |
| **One-command system** | `docker compose up` builds and runs **both** services — the tracker is built directly from its GitHub repo |
| **Health semantics** | The verdict mirrors on-call intuition: any open SEV1 ⇒ CRITICAL, SEV2 ⇒ DEGRADED, anything open ⇒ WATCH |
| **Zero-framework frontend** | The dashboard is dependency-free HTML/JS with auto-refresh — nothing to build, nothing to break |

---

## Run it

### The full system (tracker + console) — one command
```bash
docker compose up --build
# console:  http://localhost:8100
# tracker:  http://localhost:8000/docs  (create incidents here, watch the console update)
```

### Console alone (demo mode)
```bash
make install && make run     # or: uvicorn app.main:app --port 8100
# open http://localhost:8100 — renders with labelled demo data
```

### Pointed at a live tracker
```bash
INCIDENT_API_URL=http://localhost:8000 uvicorn app.main:app --port 8100
```

---

## Try the loop

With the full system up, open the tracker's interactive docs at
`http://localhost:8000/docs`, POST a SEV1 incident, then watch the console at
`http://localhost:8100` flip to **CRITICAL** on its next 10-second refresh.
Resolve it via PATCH and watch health recover.

---

## Tests
```bash
pytest -v
```
6 tests cover the health-verdict rules, severity counting, sorting, and the
demo-mode fallback when the upstream is unreachable. CI also boots the app and
smoke-tests `/health` and `/api/summary` on every push.

---

## Architecture

```
┌────────────────────┐   HTTP    ┌─────────────────────┐
│ incident-tracker-  │ ────────► │ ops-console         │
│ api  (:8000)       │           │  /api/summary(:8100)│
└────────────────────┘           │  static dashboard   │
        ▲                        └─────────────────────┘
   POST /incidents                        │ fetch + render
   (you, or any service)                  ▼   every 10s
                                   browser dashboard
```

---

## What I'd add next
- Pull SLA/error-budget data from my [uptime-sla-monitor](https://github.com/naman-tiwari/uptime-sla-monitor) as a second panel
- WebSocket push instead of polling
- Per-service drill-down view with incident history
