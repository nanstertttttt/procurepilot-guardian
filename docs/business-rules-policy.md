# Guardian Business Rules & Policy

Version 1.0. These rules are deterministic consensus inputs. An LLM may summarize evidence, but it cannot override a rule or authorize settlement.

| Rule | Deterministic outcome |
|---|---|
| Auto-approval threshold | Approve only when all hard rules pass, the selected quote is within budget, risk score is `<= 25`, and every required agent confidence is `>= 0.80`. |
| Manual-approval threshold | Hold when risk is `26–50`, any required confidence is `0.60–0.7999`, the quote is more than 20% below market reference, or delivery evidence is incomplete. |
| Wallet substitution | Reject when the payment recipient differs from the quote-bound payout address. A changed wallet requires a new quote and a new consensus run. |
| Duplicate invoice | Reject when the invoice hash already exists for the organization, unless it belongs to the same request and is explicitly versioned. |
| Sanctions | Reject when the compliance result is anything other than `CLEAR`. No override in the MVP. |
| Supplier reputation | Reject below `60/100`; hold from `60–74.99`; eligible from `75/100`. |
| Confidence | Reject below `0.60` for Risk, Treasury, or Compliance. Hold below `0.80` for any other required agent. |
| Escrow release | Release only after an approved delivery attestation and no active dispute. The recipient and amount must equal the approved receipt. |
| Delivery dispute | A dispute before release locks funds. Only a recorded resolution action may release or refund; no agent may bypass this lock. |

**Precedence:** `REJECT` overrides `HOLD`; `HOLD` overrides `APPROVE`. Every outcome emits a receipt and audit event.
