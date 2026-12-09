# Architecture

Flow of a customer message:
Channel (telegram/web widget) -> connectors/router (dedup, customer lookup)
-> agent/orchestrator (intent -> guardrails -> tools) -> services (business rules)
-> models (PostgreSQL). Replies go back through connectors/outbound.

Hard boundaries:
- api depends on services; services depend on models. Never the reverse.
- The agent reaches services ONLY through agent/tools — never the DB directly.
- Prices exist only in clinic_service; the agent formats tool output, never invents.
- Booking confirmation requires a gateway-verified or human-verified payment.
- Growth features are read-only over core data and state their data confidence.
