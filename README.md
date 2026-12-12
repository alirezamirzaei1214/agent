# Clinic Platform 🏥

**AI-powered booking and front-desk platform for beauty clinics.**

A production-style platform where an AI receptionist answers patients 24/7, quotes
**only verified prices**, books real appointments with deposit rules enforced in code,
and gives clinic managers honest growth analytics — with a full operational dashboard.

> **🔗 Live demo:** [https://agent-oemu.onrender.com/demo](https://agent-oemu.onrender.com/demo)
> Tap the purple 💬 chat button and try it — first load after idle may take ~30 s (free tier).

---

## ✨ What it does

| Layer | Capability |
|---|---|
| 🤖 **AI Receptionist** | Answers questions strictly from the clinic's verified knowledge base, quotes prices only from the official service list, collects booking details step by step, books real appointments |
| 🛡️ **Guardrails** | Physically cannot invent a price (tool-output whitelist), never gives medical advice, escalates emergencies & complaints to humans instantly |
| 📅 **Booking Engine** | Free-slot calculation, temp bookings with expiry, double-booking prevention, cancellation policy, waitlist |
| 💷 **Payments** | Deposits in minor units (pence), receipt-image OCR — but a photo **never** confirms payment; only the gateway or a human does |
| 📊 **Operational Dashboard** | Today view, appointments calendar, payment verification with mandatory reason, conversation inbox, customer CRM, catalog, FAQ editor |
| 📈 **Growth Suite (7 features)** | Lead funnel, capacity optimisation, retention segments, performance trends, profitability, efficiency, and an AI advisor that answers with **evidence + confidence level** |
| 📣 **Channels** | Website chat widget, Telegram bot (live), SMS / Email / WhatsApp / Instagram interfaces |

## 🧠 Try the demo

Open **[agent-oemu.onrender.com/demo](https://agent-oemu.onrender.com/demo)** and ask the agent:

- *"What services do you offer?"* → real service list from the database
- *"How much is full body laser?"* → verified price (£600, deposit £50)
- *"I want to book a facial for Friday"* → full booking flow with deposit hold
- *"Can I take Vitamin A while pregnant?"* → refused + human handoff ticket

**Admin dashboard** (login: `admin` / `admin1234`): conversations, payment verification,
appointments, reports and the growth pages.

## 🏗️ Architecture

```
Channel (web widget / Telegram) → connectors (dedup, signature)
  → Agent orchestrator (intent → guardrails → tools)
    → Services (business rules — the ONLY price source)
      → Models (PostgreSQL, clinic-scoped rows)
Replies flow back through connectors/outbound with retry.
```

**Hard boundaries enforced in code:**
- `api → services → models` — never the reverse
- The agent reaches services **only** through its tool registry — never the DB directly
- Every table carries `clinic_id` (multi-tenant isolation)
- Booking confirmation requires gateway-verified or human-verified payment
- Growth features are read-only and state *"not enough data"* instead of guessing

**Stack:** FastAPI · SQLAlchemy · React (Vite) · SQLite/PostgreSQL · OpenAI-compatible LLM (FreeModel/DeepSeek) · Docker · Render

## 🚀 Quick start (local)

```bash
python -m venv venv
venv\Scripts\activate          # Windows | source venv/bin/activate (Mac/Linux)
pip install -r requirements.txt
copy .env.example .env         # | cp .env.example .env
python scripts/seed_demo.py
uvicorn app.main:app --reload            # terminal 1
cd dashboard && npm install && npm run dev   # terminal 2
```

- Dashboard: http://localhost:5173 (admin / admin1234)
- API docs: http://127.0.0.1:8000/docs
- Demo page: http://127.0.0.1:8000/demo

Optional: set `OPENAI_API_KEY` (+ `OPENAI_BASE_URL`, `LLM_MODEL`) in `.env` for the real
LLM; without it the agent runs a deterministic rule-based flow.

## ✅ Tests (15)

```bash
python -m pytest tests/ -q
```

Covers the four acceptance rules of v1:
1. Concurrent booking never double-books
2. A receipt image alone never confirms a payment
3. Duplicate webhooks are processed exactly once
4. Every role sees only its own clinic's data

Plus growth honesty: thin data ⇒ *"not enough data"*, never a guessed number.

## 📦 Deployment

Deployed on **Render** (backend) + **Vercel** (dashboard), free tier.
Docker + docker-compose (app + PostgreSQL + Redis) and nginx/HTTPS configs are in
`deploy/`. Backup & restore procedures: `deploy/backup.sh`, `deploy/restore.md`.

## 📚 Documentation

`docs/` — architecture, install, channels & limits, data policy,
case study, LinkedIn posts, and a sales kit (offer, demo script, onboarding checklist).

---

*Built as a portfolio project: real engineering constraints — payment verification,
guardrails, audit trails, honest analytics — not just a chatbot wrapper.*
