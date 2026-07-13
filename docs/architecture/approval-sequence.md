# Approval Sequence

```mermaid
sequenceDiagram
  participant U as User
  participant API as FastAPI
  participant A as Specialist Agents
  participant C as Consensus Engine
  participant S as Settlement Agent Stub
  participant R as Receipt Registry
  U->>API: Create procurement request
  API->>A: Evaluate evidence in parallel
  A-->>API: Signed verdicts
  API->>C: Evidence bundle
  alt hard rule fails or evidence insufficient
    C-->>API: REJECT or HOLD
    API->>R: Persist decision receipt
  else all deterministic rules pass
    C-->>S: Settlement authorization
    S-->>API: READY_FOR_SETTLEMENT (no external call)
    API->>R: Persist receipt without transaction hash
  end
```
