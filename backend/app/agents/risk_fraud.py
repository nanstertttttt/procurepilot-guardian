from decimal import Decimal

from app.agents.base import GuardianAgent
from app.agents.types import QuoteInput, VerdictStatus, make_evidence, make_verdict


class RiskFraudAgent(GuardianAgent):
    def evaluate(self, quote: QuoteInput):
        wallet_changed = quote.quote_payout_address != quote.payment_payout_address
        duplicate = quote.duplicate_invoice
        failed = wallet_changed or duplicate
        codes = []
        if wallet_changed:
            codes.append("WALLET_SUBSTITUTION_BLOCK")
        if duplicate:
            codes.append("DUPLICATE_INVOICE_BLOCK")
        if not codes:
            codes.append("FRAUD_CHECK_CLEAR")
        return make_verdict(
            agent_name="risk_fraud",
            status=VerdictStatus.REJECT if failed else VerdictStatus.PASS,
            confidence=Decimal("0.99"),
            risk_score=Decimal("93") if wallet_changed else Decimal("90") if duplicate else Decimal("100") - quote.supplier_reputation,
            evidence=(make_evidence("seeded_fraud_controls", {
                "quote_payout_address": quote.quote_payout_address,
                "payment_payout_address": quote.payment_payout_address,
                "wallet_changed": wallet_changed,
                "invoice_hash": quote.invoice_hash,
                "duplicate_invoice": duplicate,
            }),),
            policy_codes=tuple(codes),
            timestamp=quote.timestamp,
        )
