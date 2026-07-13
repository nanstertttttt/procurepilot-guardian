"""Deterministic implementation of docs/business-rules-policy.md."""

from decimal import Decimal

from app.agents.types import (
    ConsensusInput,
    ConsensusResult,
    Decision,
    VerdictStatus,
    placeholder_signature,
)


class ConsensusEngine:
    required_agents = frozenset({"supplier", "market", "logistics", "risk_fraud", "treasury", "compliance"})
    critical_agents = frozenset({"risk_fraud", "treasury", "compliance"})

    def evaluate(self, evaluation: ConsensusInput) -> ConsensusResult:
        by_name = {output.agent_name: output for output in evaluation.evidence_bundle.verdicts}
        codes: set[str] = set()

        missing = self.required_agents - by_name.keys()
        if missing:
            codes.add("REQUIRED_AGENT_MISSING")
            return self._result(Decision.HOLD, codes, None, evaluation)

        for output in by_name.values():
            codes.update(output.policy_codes)

        # Hard blocks have priority over all holds and LLM-free rule evaluation is explicit.
        if any(output.status == VerdictStatus.REJECT for output in by_name.values()):
            return self._result(Decision.REJECT, codes, None, evaluation)
        if evaluation.quote.supplier_reputation < Decimal("60"):
            return self._result(Decision.REJECT, codes | {"SUPPLIER_REPUTATION_BLOCK"}, None, evaluation)
        if evaluation.quote.sanctions_status != "CLEAR":
            return self._result(Decision.REJECT, codes | {"SANCTIONS_BLOCK"}, None, evaluation)
        if evaluation.quote.quote_payout_address != evaluation.quote.payment_payout_address:
            return self._result(Decision.REJECT, codes | {"WALLET_SUBSTITUTION_BLOCK"}, None, evaluation)
        if evaluation.quote.duplicate_invoice:
            return self._result(Decision.REJECT, codes | {"DUPLICATE_INVOICE_BLOCK"}, None, evaluation)

        # Hold conditions are evaluated after hard blocks.
        if any(output.status == VerdictStatus.HOLD for output in by_name.values()):
            return self._result(Decision.HOLD, codes, None, evaluation)
        if evaluation.quote.supplier_reputation < Decimal("75"):
            return self._result(Decision.HOLD, codes | {"SUPPLIER_REPUTATION_HOLD"}, None, evaluation)
        for name, output in by_name.items():
            minimum = Decimal("0.60") if name in self.critical_agents else Decimal("0.80")
            if output.confidence < minimum:
                return self._result(Decision.HOLD, codes | {"CONFIDENCE_HOLD"}, None, evaluation)
        if any((output.risk_score or Decimal("0")) > Decimal("25") for output in by_name.values()):
            return self._result(Decision.HOLD, codes | {"RISK_SCORE_HOLD"}, None, evaluation)
        if evaluation.quote.delivery_status == "DISPUTED":
            return self._result(Decision.HOLD, codes | {"DELIVERY_DISPUTE_ACTIVE"}, None, evaluation)

        return self._result(Decision.APPROVE, codes | {"CONSENSUS_APPROVED"}, evaluation.quote.supplier_id, evaluation)

    @staticmethod
    def _result(decision: Decision, codes: set[str], supplier_id: str | None, evaluation: ConsensusInput) -> ConsensusResult:
        hashes = evaluation.evidence_bundle.evidence_hashes
        payload = {
            "request_id": evaluation.procurement_request_id,
            "decision": decision,
            "codes": sorted(codes),
            "supplier_id": supplier_id,
            "evidence_hashes": hashes,
            "timestamp": evaluation.quote.timestamp,
        }
        return ConsensusResult(
            final_decision=decision,
            policy_codes=tuple(sorted(codes)),
            selected_supplier_id=supplier_id,
            evidence_hashes=hashes,
            timestamp=evaluation.quote.timestamp,
            signature=placeholder_signature("consensus", payload),
        )
