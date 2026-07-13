# ProcurePilot Guardian

Trustworthy autonomous procurement for the Circle Stablecoin Commerce Stack Challenge.

## Milestone 2 status

This repository contains the local development foundation: a Next.js application, FastAPI service, PostgreSQL schema and migration, Docker Compose stack, shared API contract, deterministic policy specification, judge mapping, and architecture diagrams. Agent evaluation, consensus execution, Circle Wallet integration, and smart-contract behavior begin in Milestone 3.

## Local development

1. Copy `.env.example` to `.env` and replace development secrets.
2. Run `docker compose up --build`.
3. Open `http://localhost:3000`; API docs are at `http://localhost:8000/docs`.

## Repository map

- `frontend/` — Next.js dashboard shell and typed API client boundary.
- `backend/` — FastAPI contract, database models, Alembic migration, and security configuration.
- `contracts/` — Foundry project boundary reserved for Milestone 5 contracts.
- `shared/` — versioned OpenAPI and JSON schemas shared across services.
- `docs/` — product policy, judge mapping, and diagrams.
