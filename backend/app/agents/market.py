from decimal import Decimal

from app.agents.base import GuardianAgent
from app.agents.types import QuoteInput, VerdictStatus, make_evidence, make_verdict


class MarketIntelligenceAgent(GuardianAgent):
    def evaluate(self, quote: QuoteInput):
        discount = (quote.market_reference_usdc - quote.quoted_amount_usdc) / quote.market_reference_usdc
        suspicious = discount > Decimal("0.20")
        return make_verdict(
            agent_name="market",
            status=VerdictStatus.HOLD if suspicious else VerdictStatus.PASS,
            confidence=Decimal("0.90"),
            risk_score=Decimal("45") if suspicious else Decimal("10"),
            evidence=(make_evidence("seeded_market_index", {
                "quoted_amount_usdc": quote.quoted_amount_usdc,
                "market_reference_usdc": quote.market_reference_usdc,
                "discount_ratio": discount,
            }),),
            policy_codes=("MARKET_PRICE_ANOMALY",) if suspicious else ("MARKET_PRICE_ACCEPTED",),
            timestamp=quote.timestamp,
        )
