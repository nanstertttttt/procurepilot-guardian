from decimal import Decimal

from app.agents.base import GuardianAgent
from app.agents.types import QuoteInput, VerdictStatus, make_evidence, make_verdict


class TreasuryPolicyAgent(GuardianAgent):
    def evaluate(self, quote: QuoteInput):
        within_budget = quote.quoted_amount_usdc <= quote.budget_usdc
        return make_verdict(
            agent_name="treasury",
            status=VerdictStatus.PASS if within_budget else VerdictStatus.REJECT,
            confidence=Decimal("1.00"),
            risk_score=Decimal("0") if within_budget else Decimal("100"),
            evidence=(make_evidence("seeded_treasury_ledger", {
                "budget_usdc": quote.budget_usdc,
                "quoted_amount_usdc": quote.quoted_amount_usdc,
                "within_budget": within_budget,
            }),),
            policy_codes=("TREASURY_BUDGET_PASS",) if within_budget else ("TREASURY_BUDGET_BLOCK",),
            timestamp=quote.timestamp,
        )
