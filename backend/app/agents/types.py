"""Typed, deterministic contracts for Guardian workflow agents."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from hashlib import sha256
from json import dumps
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class VerdictStatus(StrEnum):
    PASS = "PASS"
    REJECT = "REJECT"
    HOLD = "HOLD"
    INFO = "INFO"


class Decision(StrEnum):
    APPROVE = "APPROVE"
    REJECT = "REJECT"
    HOLD = "HOLD"


class SettlementStatus(StrEnum):
    READY_FOR_SETTLEMENT = "READY_FOR_SETTLEMENT"
    BLOCKED = "BLOCKED"
    ESCROW_HELD = "ESCROW_HELD"


class Evidence(BaseModel):
    """Structured facts only; external text must be normalized before it reaches an agent."""

    model_config = ConfigDict(frozen=True)

    source: str
    facts: dict[str, Any]
    content_hash: str


class AgentVerdict(BaseModel):
    """Uniform serializable output returned by every specialist agent."""

    model_config = ConfigDict(frozen=True)

    agent_name: str
    status: VerdictStatus
    confidence: Decimal = Field(ge=0, le=1, decimal_places=4)
    risk_score: Decimal | None = Field(default=None, ge=0, le=100, decimal_places=2)
    evidence: tuple[Evidence, ...]
    policy_codes: tuple[str, ...]
    timestamp: datetime
    signature: str

    @field_validator("signature")
    @classmethod
    def signature_is_placeholder(cls, value: str) -> str:
        if not value.startswith("placeholder-sha256:"):
            raise ValueError("signature must use the deterministic placeholder format")
        return value

    def as_json(self) -> dict[str, Any]:
        return self.model_dump(mode="json")


class QuoteInput(BaseModel):
    supplier_id: str
    supplier_reputation: Decimal = Field(ge=0, le=100)
    quoted_amount_usdc: Decimal = Field(gt=0)
    market_reference_usdc: Decimal = Field(gt=0)
    quote_payout_address: str
    payment_payout_address: str
    invoice_hash: str
    duplicate_invoice: bool
    delivery_days: int = Field(gt=0)
    delivery_status: str
    sanctions_status: str
    kyc_verified: bool
    budget_usdc: Decimal = Field(gt=0)
    requested_quantity: int = Field(gt=0)
    scenario_id: str
    timestamp: datetime


class EvidenceBundle(BaseModel):
    """Canonical aggregation of every specialist verdict for one supplier offer."""

    model_config = ConfigDict(frozen=True)

    procurement_request_id: UUID
    verdicts: tuple[AgentVerdict, ...]
    evidence_hashes: tuple[str, ...]
    timestamp: datetime
    signature: str

    def as_json(self) -> dict[str, Any]:
        return self.model_dump(mode="json")


class ConsensusInput(BaseModel):
    procurement_request_id: UUID
    evidence_bundle: EvidenceBundle
    quote: QuoteInput


class ConsensusResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    final_decision: Decision
    policy_codes: tuple[str, ...]
    selected_supplier_id: str | None
    evidence_hashes: tuple[str, ...]
    timestamp: datetime
    signature: str

    def as_json(self) -> dict[str, Any]:
        return self.model_dump(mode="json")


class SettlementInput(BaseModel):
    procurement_request_id: UUID
    consensus: ConsensusResult
    quote: QuoteInput


class SettlementResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    status: SettlementStatus
    transaction_hash: str | None
    policy_codes: tuple[str, ...]
    timestamp: datetime
    signature: str

    def as_json(self) -> dict[str, Any]:
        return self.model_dump(mode="json")


def content_hash(payload: dict[str, Any]) -> str:
    canonical = dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return sha256(canonical.encode()).hexdigest()


def placeholder_signature(agent_name: str, payload: dict[str, Any]) -> str:
    return f"placeholder-sha256:{content_hash({'agent': agent_name, 'payload': payload})}"


def make_evidence(source: str, facts: dict[str, Any]) -> Evidence:
    return Evidence(source=source, facts=facts, content_hash=content_hash(facts))


def make_verdict(
    *,
    agent_name: str,
    status: VerdictStatus,
    confidence: Decimal,
    risk_score: Decimal | None,
    evidence: tuple[Evidence, ...],
    policy_codes: tuple[str, ...],
    timestamp: datetime,
) -> AgentVerdict:
    payload = {
        "status": status,
        "confidence": confidence,
        "risk_score": risk_score,
        "evidence": [item.model_dump(mode="json") for item in evidence],
        "policy_codes": policy_codes,
        "timestamp": timestamp,
    }
    return AgentVerdict(
        agent_name=agent_name,
        status=status,
        confidence=confidence,
        risk_score=risk_score,
        evidence=evidence,
        policy_codes=policy_codes,
        timestamp=timestamp,
        signature=placeholder_signature(agent_name, payload),
    )


def make_evidence_bundle(
    procurement_request_id: UUID, verdicts: tuple[AgentVerdict, ...], timestamp: datetime
) -> EvidenceBundle:
    hashes = tuple(sorted(evidence.content_hash for verdict in verdicts for evidence in verdict.evidence))
    payload = {"procurement_request_id": procurement_request_id, "verdicts": [item.as_json() for item in verdicts], "hashes": hashes, "timestamp": timestamp}
    return EvidenceBundle(
        procurement_request_id=procurement_request_id,
        verdicts=verdicts,
        evidence_hashes=hashes,
        timestamp=timestamp,
        signature=placeholder_signature("evidence_bundle", payload),
    )
