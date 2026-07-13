from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ProcurementCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    specification: str = Field(min_length=3, max_length=10_000)
    budget_usdc: Decimal = Field(gt=0, max_digits=18, decimal_places=6)
    delivery_deadline: datetime


class ProcurementRead(ProcurementCreate, APIModel):
    id: UUID
    status: str
    created_at: datetime


class DecisionReceiptRead(APIModel):
    id: UUID
    procurement_request_id: UUID
    receipt_hash: str
    final_decision: str
    arc_transaction_hash: str | None
    created_at: datetime


class PaymentRead(APIModel):
    id: UUID
    procurement_request_id: UUID
    amount_usdc: Decimal
    recipient_address: str
    status: str
    arc_transaction_hash: str | None
    created_at: datetime


class HealthRead(BaseModel):
    status: str
