"""Settlement authorization stub; external Circle/Arc calls are intentionally deferred."""

from app.agents.types import (
    Decision,
    SettlementInput,
    SettlementResult,
    SettlementStatus,
    placeholder_signature,
)


class SettlementAgent:
    def evaluate(self, request: SettlementInput) -> SettlementResult:
        if request.consensus.final_decision == Decision.REJECT:
            status = SettlementStatus.BLOCKED
            transaction_hash = None
            codes = ("SETTLEMENT_NOT_AUTHORIZED",)
        elif request.consensus.final_decision == Decision.HOLD:
            status = SettlementStatus.ESCROW_HELD
            transaction_hash = None
            codes = ("ESCROW_RELEASE_LOCKED",)
        else:
            status = SettlementStatus.READY_FOR_SETTLEMENT
            transaction_hash = None
            codes = ("SETTLEMENT_AUTHORIZED_STUB",)
        payload = {
            "status": status,
            "transaction_hash": transaction_hash,
            "policy_codes": codes,
            "timestamp": request.quote.timestamp,
        }
        return SettlementResult(
            status=status,
            transaction_hash=transaction_hash,
            policy_codes=codes,
            timestamp=request.quote.timestamp,
            signature=placeholder_signature("settlement", payload),
        )
