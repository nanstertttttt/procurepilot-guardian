from decimal import Decimal

from app.agents.base import GuardianAgent
from app.agents.types import QuoteInput, VerdictStatus, make_evidence, make_verdict


class SupplierAgent(GuardianAgent):
    def evaluate(self, quote: QuoteInput):
        eligible = quote.supplier_reputation >= Decimal("75") and quote.kyc_verified
        return make_verdict(
            agent_name="supplier",
            status=VerdictStatus.PASS if eligible else VerdictStatus.HOLD,
            confidence=Decimal("0.95") if eligible else Decimal("0.75"),
            risk_score=None,
            evidence=(make_evidence("seeded_supplier_registry", {
                "supplier_id": quote.supplier_id,
                "reputation_score": quote.supplier_reputation,
                "kyc_verified": quote.kyc_verified,
                "requested_quantity": quote.requested_quantity,
            }),),
            policy_codes=("SUPPLIER_ELIGIBLE",) if eligible else ("SUPPLIER_REPUTATION_HOLD",),
            timestamp=quote.timestamp,
        )
