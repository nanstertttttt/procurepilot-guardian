from app.agents.scenarios import (
    delivery_dispute_held,
    duplicate_invoice_blocked,
    higher_priced_lower_risk_supplier_selected,
    safe_supplier_approved,
    wallet_substitution_blocked,
)
from app.agents.types import Decision, SettlementStatus, VerdictStatus
from app.agents.workflow import GuardianWorkflow


def test_safe_supplier_is_approved_and_only_authorized_for_future_settlement() -> None:
    result = GuardianWorkflow().evaluate(safe_supplier_approved())

    assert result.consensus.final_decision == Decision.APPROVE
    assert result.consensus.selected_supplier_id == "supplier-a"
    assert result.settlement.status == SettlementStatus.READY_FOR_SETTLEMENT
    assert result.settlement.transaction_hash is None
    assert all(verdict.status == VerdictStatus.PASS for verdict in result.evidence_bundle.verdicts)


def test_wallet_substitution_is_rejected_before_settlement() -> None:
    result = GuardianWorkflow().evaluate(wallet_substitution_blocked())

    risk = next(item for item in result.evidence_bundle.verdicts if item.agent_name == "risk_fraud")
    assert risk.status == VerdictStatus.REJECT
    assert "WALLET_SUBSTITUTION_BLOCK" in risk.policy_codes
    assert result.consensus.final_decision == Decision.REJECT
    assert result.settlement.status == SettlementStatus.BLOCKED
    assert result.settlement.transaction_hash is None


def test_duplicate_invoice_is_rejected_before_settlement() -> None:
    result = GuardianWorkflow().evaluate(duplicate_invoice_blocked())

    risk = next(item for item in result.evidence_bundle.verdicts if item.agent_name == "risk_fraud")
    assert risk.status == VerdictStatus.REJECT
    assert "DUPLICATE_INVOICE_BLOCK" in result.consensus.policy_codes
    assert result.consensus.final_decision == Decision.REJECT
    assert result.settlement.status == SettlementStatus.BLOCKED


def test_delivery_dispute_holds_escrow_without_settlement() -> None:
    result = GuardianWorkflow().evaluate(delivery_dispute_held())

    logistics = next(item for item in result.evidence_bundle.verdicts if item.agent_name == "logistics")
    assert logistics.status == VerdictStatus.HOLD
    assert result.consensus.final_decision == Decision.HOLD
    assert "DELIVERY_DISPUTE_ACTIVE" in result.consensus.policy_codes
    assert result.settlement.status == SettlementStatus.ESCROW_HELD
    assert result.settlement.transaction_hash is None


def test_higher_priced_lower_risk_supplier_is_selected() -> None:
    selection = GuardianWorkflow().evaluate_offers(higher_priced_lower_risk_supplier_selected())

    assert selection.selected is not None
    assert selection.selected.consensus.selected_supplier_id == "supplier-low-risk"
    assert len(selection.alternatives) == 1
    assert selection.alternatives[0].consensus.selected_supplier_id == "supplier-low-price"


def test_every_agent_returns_structured_signed_json_and_bundle_aggregates_all_verdicts() -> None:
    result = GuardianWorkflow().evaluate(safe_supplier_approved())

    assert len(result.evidence_bundle.verdicts) == 6
    assert result.evidence_bundle.signature.startswith("placeholder-sha256:")
    for verdict in result.evidence_bundle.verdicts:
        payload = verdict.as_json()
        assert isinstance(payload, dict)
        assert payload["signature"].startswith("placeholder-sha256:")
        assert payload["timestamp"] == "2026-07-13T12:00:00Z"
        assert isinstance(payload["evidence"], list)
