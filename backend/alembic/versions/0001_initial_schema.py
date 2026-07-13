"""initial guardian schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-07-12
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None

TABLES = ["audit_logs", "payments", "decision_receipts", "agent_verdicts", "evidence", "quotes", "procurement_requests", "policies", "suppliers", "wallets", "users", "organizations"]

def id_columns():
    return [sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False)]

def upgrade() -> None:
    op.create_table("organizations", *id_columns(), sa.Column("name", sa.String(160), nullable=False, unique=True))
    op.create_table("users", *id_columns(), sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False), sa.Column("email", sa.String(320), nullable=False, unique=True), sa.Column("password_hash", sa.String(255), nullable=False), sa.Column("role", sa.String(32), nullable=False), sa.Column("is_active", sa.Boolean(), nullable=False))
    op.create_table("wallets", *id_columns(), sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False), sa.Column("circle_wallet_id", sa.String(128), unique=True), sa.Column("address", sa.String(64), nullable=False, unique=True), sa.Column("blockchain", sa.String(32), nullable=False), sa.Column("wallet_type", sa.String(32), nullable=False), sa.Column("status", sa.String(32), nullable=False))
    op.create_table("suppliers", *id_columns(), sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False), sa.Column("legal_name", sa.String(200), nullable=False), sa.Column("reputation_score", sa.Numeric(5,2), nullable=False), sa.Column("is_kyc_verified", sa.Boolean(), nullable=False), sa.UniqueConstraint("organization_id", "legal_name"))
    op.create_table("policies", *id_columns(), sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False), sa.Column("name", sa.String(100), nullable=False), sa.Column("version", sa.Integer(), nullable=False), sa.Column("rules", postgresql.JSONB(), nullable=False), sa.Column("is_active", sa.Boolean(), nullable=False), sa.UniqueConstraint("organization_id", "name", "version"))
    op.create_table("procurement_requests", *id_columns(), sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False), sa.Column("requested_by_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False), sa.Column("title", sa.String(200), nullable=False), sa.Column("specification", sa.Text(), nullable=False), sa.Column("budget_usdc", sa.Numeric(18,6), nullable=False), sa.Column("delivery_deadline", sa.DateTime(timezone=True), nullable=False), sa.Column("status", sa.String(32), nullable=False), sa.Column("correlation_id", postgresql.UUID(as_uuid=True), nullable=False, unique=True))
    op.create_table("quotes", *id_columns(), sa.Column("procurement_request_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("procurement_requests.id"), nullable=False), sa.Column("supplier_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("suppliers.id"), nullable=False), sa.Column("quoted_amount_usdc", sa.Numeric(18,6), nullable=False), sa.Column("payout_address", sa.String(64), nullable=False), sa.Column("invoice_hash", sa.String(128), nullable=False), sa.Column("valid_until", sa.DateTime(timezone=True), nullable=False), sa.Column("source_payload", postgresql.JSONB(), nullable=False))
    op.create_table("evidence", *id_columns(), sa.Column("procurement_request_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("procurement_requests.id"), nullable=False), sa.Column("agent_name", sa.String(64), nullable=False), sa.Column("content_hash", sa.String(128), nullable=False), sa.Column("payload", postgresql.JSONB(), nullable=False), sa.Column("signature", sa.String(512), nullable=False), sa.UniqueConstraint("procurement_request_id", "content_hash"))
    op.create_table("agent_verdicts", *id_columns(), sa.Column("procurement_request_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("procurement_requests.id"), nullable=False), sa.Column("evidence_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("evidence.id"), nullable=False), sa.Column("agent_name", sa.String(64), nullable=False), sa.Column("verdict", sa.String(16), nullable=False), sa.Column("confidence", sa.Numeric(5,4), nullable=False), sa.Column("risk_score", sa.Numeric(5,2)), sa.Column("policy_codes", postgresql.JSONB(), nullable=False))
    op.create_table("decision_receipts", *id_columns(), sa.Column("procurement_request_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("procurement_requests.id"), nullable=False, unique=True), sa.Column("receipt_hash", sa.String(128), nullable=False, unique=True), sa.Column("final_decision", sa.String(16), nullable=False), sa.Column("payload", postgresql.JSONB(), nullable=False), sa.Column("arc_transaction_hash", sa.String(128), unique=True))
    op.create_table("payments", *id_columns(), sa.Column("procurement_request_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("procurement_requests.id"), nullable=False), sa.Column("wallet_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("wallets.id"), nullable=False), sa.Column("quote_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("quotes.id"), nullable=False), sa.Column("idempotency_key", postgresql.UUID(as_uuid=True), nullable=False, unique=True), sa.Column("amount_usdc", sa.Numeric(18,6), nullable=False), sa.Column("recipient_address", sa.String(64), nullable=False), sa.Column("status", sa.String(32), nullable=False), sa.Column("circle_transaction_id", sa.String(128), unique=True), sa.Column("arc_transaction_hash", sa.String(128), unique=True))
    op.create_table("audit_logs", *id_columns(), sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False), sa.Column("actor_type", sa.String(32), nullable=False), sa.Column("actor_id", sa.String(128), nullable=False), sa.Column("action", sa.String(100), nullable=False), sa.Column("correlation_id", postgresql.UUID(as_uuid=True), nullable=False), sa.Column("payload_hash", sa.String(128), nullable=False), sa.Column("payload", postgresql.JSONB(), nullable=False))
    for table, column in [("users", "organization_id"), ("wallets", "organization_id"), ("suppliers", "organization_id"), ("policies", "organization_id"), ("procurement_requests", "organization_id"), ("procurement_requests", "status"), ("quotes", "procurement_request_id"), ("quotes", "supplier_id"), ("quotes", "invoice_hash"), ("evidence", "procurement_request_id"), ("agent_verdicts", "procurement_request_id"), ("payments", "procurement_request_id"), ("payments", "status"), ("audit_logs", "organization_id"), ("audit_logs", "action"), ("audit_logs", "correlation_id")]:
        op.create_index(f"ix_{table}_{column}", table, [column])

def downgrade() -> None:
    for table in TABLES:
        op.drop_table(table)
