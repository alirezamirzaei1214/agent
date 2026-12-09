# Clinic Platform

Booking and AI front-desk platform for beauty clinics. Five parts, all built:
foundation/database, business API, AI agent, dashboard + channels, growth features.

## Quick start
```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload      # terminal 1
cd dashboard && npm install && npm run dev   # terminal 2
```
Dashboard: http://localhost:5173 — login admin / admin1234 (seed demo first:
`python scripts/seed_demo.py`)

## Tests (15)
```bash
python -m pytest tests/ -q
```

## Docs
install.md, channels.md, data-policy.md, architecture.md (docs/), sales/ for
clinic-facing material, deploy/ for nginx, backup and restore.
