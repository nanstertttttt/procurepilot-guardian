import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.db import Base


class IdTimestampMixin:
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class Organization(IdTimestampMixin, Base):
    __tablename__ = "organizations"
    name: Mapped[str] = mapped_column(String(160), unique=True)


class User(IdTimestampMixin, Base):
    __tablename__ = "users"
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), index=True)
    email: Mapped[str] = mapped_column(String(320), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(32), default="member")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Wallet(IdTimestampMixin, Base):
    __tablename__ = "wallets"
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), index=True)
    circle_wallet_id: Mapped[str | None] = mapped_column(String(128), unique=True)
    address: Mapped[str] = mapped_column(String(64), unique=True)
    blockchain: Mapped[str] = mapped_column(String(32), default="ARC-TESTNET")
    wallet_type: Mapped[str] = mapped_column(String(32), default="developer-controlled")
    status: Mapped[str] = mapped_column(String(32), default="active")


class Supplier(IdTimestampMixin, Base):
    __tablename__ = "suppliers"
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), index=True)
    legal_name: Mapped[str] = mapped_column(String(200))
    reputation_score: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    is_kyc_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    __table_args__ = (UniqueConstraint("organization_id", "legal_name"),)


class ProcurementRequest(IdTimestampMixin, Base):
    __tablename__ = "procurement_requests"
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), index=True)
    requested_by_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(200))
    specification: Mapped[str] = mapped_column(Text)
    budget_usdc: Mapped[Decimal] = mapped_column(Numeric(18, 6))
    delivery_deadline: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(32), default="draft", index=True)
    correlation_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), default=uuid.uuid4, unique=True)


class Quote(IdTimestampMixin, Base):
    __tablename__ = "quotes"
    procurement_request_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("procurement_requests.id"), index=True)
    supplier_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("suppliers.id"), index=True)
    quoted_amount_usdc: Mapped[Decimal] = mapped_column(Numeric(18, 6))
    payout_address: Mapped[str] = mapped_column(String(64))
    invoice_hash: Mapped[str] = mapped_column(String(128))
    valid_until: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    source_payload: Mapped[dict] = mapped_column(JSONB)
    __table_args__ = (Index("ix_quotes_invoice_hash", "invoice_hash"),)


class Evidence(IdTimestampMixin, Base):
    __tablename__ = "evidence"
    procurement_request_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("procurement_requests.id"), index=True)
    agent_name: Mapped[str] = mapped_column(String(64))
    content_hash: Mapped[str] = mapped_column(String(128))
    payload: Mapped[dict] = mapped_column(JSONB)
    signature: Mapped[str] = mapped_column(String(512))
    __table_args__ = (UniqueConstraint("procurement_request_id", "content_hash"),)


class AgentVerdict(IdTimestampMixin, Base):
    __tablename__ = "agent_verdicts"
    procurement_request_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("procurement_requests.id"), index=True)
    evidence_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("evidence.id"))
    agent_name: Mapped[str] = mapped_column(String(64))
    verdict: Mapped[str] = mapped_column(String(16))
    confidence: Mapped[Decimal] = mapped_column(Numeric(5, 4))
    risk_score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    policy_codes: Mapped[list] = mapped_column(JSONB, default=list)


class Policy(IdTimestampMixin, Base):
    __tablename__ = "policies"
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), index=True)
    name: Mapped[str] = mapped_column(String(100))
    version: Mapped[int] = mapped_column(default=1)
    rules: Mapped[dict] = mapped_column(JSONB)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    __table_args__ = (UniqueConstraint("organization_id", "name", "version"),)


class DecisionReceipt(IdTimestampMixin, Base):
    __tablename__ = "decision_receipts"
    procurement_request_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("procurement_requests.id"), unique=True)
    receipt_hash: Mapped[str] = mapped_column(String(128), unique=True)
    final_decision: Mapped[str] = mapped_column(String(16))
    payload: Mapped[dict] = mapped_column(JSONB)
    arc_transaction_hash: Mapped[str | None] = mapped_column(String(128), unique=True)


class Payment(IdTimestampMixin, Base):
    __tablename__ = "payments"
    procurement_request_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("procurement_requests.id"), index=True)
    wallet_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("wallets.id"))
    quote_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("quotes.id"))
    idempotency_key: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), default=uuid.uuid4, unique=True)
    amount_usdc: Mapped[Decimal] = mapped_column(Numeric(18, 6))
    recipient_address: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(32), default="pending", index=True)
    circle_transaction_id: Mapped[str | None] = mapped_column(String(128), unique=True)
    arc_transaction_hash: Mapped[str | None] = mapped_column(String(128), unique=True)


class AuditLog(IdTimestampMixin, Base):
    __tablename__ = "audit_logs"
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), index=True)
    actor_type: Mapped[str] = mapped_column(String(32))
    actor_id: Mapped[str] = mapped_column(String(128))
    action: Mapped[str] = mapped_column(String(100), index=True)
    correlation_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True)
    payload_hash: Mapped[str] = mapped_column(String(128))
    payload: Mapped[dict] = mapped_column(JSONB)
