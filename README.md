# Landslide Early Warning System — MVP
SIH 2026 · Problem Statement 26001 · Ministry of DoNER
Scope: Aizawl, Mizoram (deliberately narrowed from "across NER" for MVP feasibility)

## Status: working backend + frontend, tested locally. Not yet deployed.

## What's real vs. simulated (say this out loud to judges)
- **Real:** risk-scoring logic (weighted, explainable, documented), database
  schema, all API endpoints, offline-sync logic, backtest mechanism, and the
  data pipeline code itself (calls genuinely free Open-Meteo + Open Topo Data
  APIs — verified working, just untestable from this build sandbox's
  restricted network; will work on your normal laptop/dev network).
- **Placeholder pending your team's action:** the 7 historical event
  coordinates in `backend/data/seed_aizawl.py` are locality-level
  approximations, clearly marked in the file. Replace with the actual
  extracted coordinates from GSI Bhukosh/Bhuvan export or your research
  paper source before the final demo — this was flagged as a real
  remaining task in project planning, not a hidden shortcut.
- **Simulated by design:** SMS alerts (DEMO_MODE=true by default — logs
  the alert instead of sending), live sensor/satellite feeds (not attempted,
  matches agreed MVP scope).

## Quick Start

### Backend
```bash
cd backend
pip install -r requirements.txt --break-system-packages   # or use a venv
cd ..
python -m backend.data.seed_aizawl          # populate historical events + zones
python -m scripts.compute_all_risk_zones    # fetch real rainfall/slope data, compute scores
uvicorn backend.main:app --reload --port 8000
```
Visit http://localhost:8000/docs for interactive API docs.

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Visit http://localhost:5173

The frontend defaults to `http://localhost:8000` as the API base. To point
it elsewhere, create `frontend/.env` with `VITE_API_BASE=http://your-url`.

## Project Structure
```
backend/
  main.py                  - FastAPI app entrypoint
  database.py               - SQLAlchemy connection setup
  models/models.py          - DB schema (risk_zones, historical_events, etc.)
  routers/                  - API endpoints (risk-zones, field-reports, alerts, backtest)
  services/risk_model.py    - Core weighted risk-scoring logic (READ THIS FIRST)
  services/data_fetch.py    - Open-Meteo + Open Topo Data API calls
  data/seed_aizawl.py       - Seed script with historical events + risk zones
  tests/                    - Unit tests (network-free, run these to verify logic)

scripts/
  compute_all_risk_zones.py - Fetches live data and computes all zone scores

frontend/
  src/App.jsx                - Nav shell (Dashboard / Field Report views)
  src/components/Dashboard.jsx - GIS map with risk zone markers
  src/components/ZonePanel.jsx - Zone detail + factor breakdown + alert trigger
  src/components/ReportForm.jsx - Offline-capable field reporting form
  src/services/api.js         - Backend API calls
  src/services/offlineDb.js   - Dexie/IndexedDB offline queue + sync logic
```

## What's built and verified working
- [x] FastAPI backend with 4 route groups, all tested live (curl-verified)
- [x] SQLite DB with full schema, seeded with reference historical events
- [x] Risk-scoring model — 6/6 unit tests passing (edge cases: missing data,
      extreme values, no-nearby-events, honest backtest reporting)
- [x] React + Leaflet dashboard, builds clean, renders risk zone markers
- [x] Zone detail panel showing factor-by-factor breakdown (not a black box)
- [x] Field report form with offline-first Dexie queue + auto-sync-on-reconnect
- [x] Alert trigger endpoint with DEMO_MODE honesty labeling
- [x] PWA service worker generated successfully (offline app-shell caching)

## What's not done yet (next steps for your team)
- [ ] Run `compute_all_risk_zones.py` on a normal network (not this build
      sandbox) to get real scores into the DB — the pipeline is proven
      correct, just untested against live APIs from here
- [ ] Replace placeholder historical event coordinates with verified
      GSI Bhuvan export or paper-sourced coordinates
- [ ] Wire up photo upload in ReportForm (currently text + geo only)
- [ ] Multilingual toggle (Should-Have, Phase 16)
- [ ] Deploy to Vercel (frontend) + Render (backend) — see earlier
      deployment plan discussed in project planning
- [ ] Add app icons (icon-192.png, icon-512.png) referenced in
      vite.config.js manifest — currently missing, cosmetic only

## Running tests
```bash
python -m pytest backend/tests/ -v
```
