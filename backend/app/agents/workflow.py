from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID, uuid5

from app.agents.compliance import ComplianceAgent
from app.agents.consensus import ConsensusEngine
from app.agents.logistics import LogisticsAgent
from app.agents.market import MarketIntelligenceAgent
from app.agents.risk_fraud import RiskFraudAgent
from app.agents.settlement import SettlementAgent
from app.agents.supplier import SupplierAgent
from app.agents.treasury import TreasuryPolicyAgent
from app.agents.types import AgentVerdict, ConsensusInput, ConsensusResult, EvidenceBundle, QuoteInput, SettlementInput, SettlementResult, make_evidence_bundle


@dataclass(frozen=True)
class WorkflowResult:
    evidence_bundle: EvidenceBundle
    consensus: ConsensusResult
    settlement: SettlementResult


@dataclass(frozen=True)
class SupplierSelectionResult:
    selected: WorkflowResult | None
    alternatives: tuple[WorkflowResult, ...]


class GuardianWorkflow:
    def __init__(self) -> None:
        self.agents = (
            SupplierAgent(),
            MarketIntelligenceAgent(),
            LogisticsAgent(),
            RiskFraudAgent(),
            TreasuryPolicyAgent(),
            ComplianceAgent(),
        )
        self.consensus = ConsensusEngine()
        self.settlement = SettlementAgent()

    def evaluate(self, quote: QuoteInput) -> WorkflowResult:
        request_id: UUID = uuid5(UUID("a1ef41cc-1799-4ddf-9ac7-91fa00d76301"), quote.scenario_id)
        verdicts: tuple[AgentVerdict, ...] = tuple(agent.evaluate(quote) for agent in self.agents)
        evidence_bundle = make_evidence_bundle(request_id, verdicts, quote.timestamp)
        consensus = self.consensus.evaluate(ConsensusInput(
            procurement_request_id=request_id,
            evidence_bundle=evidence_bundle,
            quote=quote,
        ))
        settlement = self.settlement.evaluate(SettlementInput(
            procurement_request_id=request_id,
            consensus=consensus,
            quote=quote,
        ))
        return WorkflowResult(evidence_bundle=evidence_bundle, consensus=consensus, settlement=settlement)

    def evaluate_offers(self, offers: tuple[QuoteInput, ...]) -> SupplierSelectionResult:
        """Select among independently evaluated approved offers by risk, then price."""
        results = tuple(self.evaluate(offer) for offer in offers)
        approved = tuple(result for result in results if result.consensus.final_decision.value == "APPROVE")
        if not approved:
            return SupplierSelectionResult(selected=None, alternatives=results)

        # Resolve amount from structured market evidence, preserving the workflow result's sealed evidence bundle.
        selected = min(
            approved,
            key=lambda item: (
                next(v.risk_score for v in item.evidence_bundle.verdicts if v.agent_name == "risk_fraud"),
                next(Decimal(str(e.facts["quoted_amount_usdc"])) for v in item.evidence_bundle.verdicts if v.agent_name == "market" for e in v.evidence),
            ),
        )
        return SupplierSelectionResult(selected=selected, alternatives=tuple(item for item in results if item != selected))
