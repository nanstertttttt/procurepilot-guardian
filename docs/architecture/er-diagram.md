# Entity Relationship Diagram

```mermaid
erDiagram
  ORGANIZATIONS ||--o{ USERS : contains
  ORGANIZATIONS ||--o{ WALLETS : owns
  ORGANIZATIONS ||--o{ SUPPLIERS : manages
  ORGANIZATIONS ||--o{ POLICIES : defines
  ORGANIZATIONS ||--o{ PROCUREMENT_REQUESTS : creates
  PROCUREMENT_REQUESTS ||--o{ QUOTES : compares
  PROCUREMENT_REQUESTS ||--o{ EVIDENCE : collects
  EVIDENCE ||--o{ AGENT_VERDICTS : supports
  PROCUREMENT_REQUESTS ||--|| DECISION_RECEIPTS : yields
  PROCUREMENT_REQUESTS ||--o{ PAYMENTS : authorizes
  SUPPLIERS ||--o{ QUOTES : supplies
  WALLETS ||--o{ PAYMENTS : sends
```
