# System Architecture

```mermaid
flowchart LR
  UI[Next.js dashboard] --> API[FastAPI REST API]
  API --> DB[(PostgreSQL)]
  API --> R[(Redis)]
  R --> ORCH[Orchestration worker]
  ORCH --> AGENTS[Specialist agents]
  AGENTS --> BUNDLE[Signed evidence bundle]
  BUNDLE --> CONS[Deterministic consensus]
  CONS -->|approve| SETTLE[Settlement boundary]
  CONS -->|hold/reject| RECEIPT[Decision receipt]
  SETTLE -. Milestone 4 .-> CIRCLE[Circle Wallet]
  CIRCLE -. Milestone 4 .-> ARC[Arc / USDC]
```

Trust boundaries: supplier content is untrusted; agent output is evidence; only deterministic consensus can create a settlement authorization; only the settlement boundary can access Circle credentials.
