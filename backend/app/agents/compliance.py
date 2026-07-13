from decimal import Decimal

from app.agents.base import GuardianAgent
from app.agents.types import QuoteInput, VerdictStatus, make_evidence, make_verdict


class ComplianceAgent(GuardianAgent):
    def evaluate(self, quote: QuoteInput):
        clear = quote.sanctions_status == "CLEAR"
        return make_verdict(
            agent_name="compliance",
            status=VerdictStatus.PASS if clear else VerdictStatus.REJECT,
            confidence=Decimal("1.00"),
            risk_score=Decimal("0") if clear else Decimal("100"),
            evidence=(make_evidence("seeded_compliance_screen", {
                "sanctions_status": quote.sanctions_status,
                "kyc_verified": quote.kyc_verified,
            }),),
            policy_codes=("SANCTIONS_CLEAR",) if clear else ("SANCTIONS_BLOCK",),
            timestamp=quote.timestamp,
        )
