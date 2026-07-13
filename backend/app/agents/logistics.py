from decimal import Decimal

from app.agents.base import GuardianAgent
from app.agents.types import QuoteInput, VerdictStatus, make_evidence, make_verdict


class LogisticsAgent(GuardianAgent):
    def evaluate(self, quote: QuoteInput):
        disputed = quote.delivery_status == "DISPUTED"
        return make_verdict(
            agent_name="logistics",
            status=VerdictStatus.HOLD if disputed else VerdictStatus.PASS,
            confidence=Decimal("0.95"),
            risk_score=Decimal("50") if disputed else Decimal("5"),
            evidence=(make_evidence("seeded_logistics_provider", {
                "delivery_days": quote.delivery_days,
                "delivery_status": quote.delivery_status,
            }),),
            policy_codes=("DELIVERY_DISPUTE_ACTIVE",) if disputed else ("DELIVERY_PLAN_ACCEPTED",),
            timestamp=quote.timestamp,
        )
