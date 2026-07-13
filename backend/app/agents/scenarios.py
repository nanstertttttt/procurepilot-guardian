"""Demo-safe deterministic inputs. No external data or language model is used."""

from datetime import datetime, timezone
from decimal import Decimal

from app.agents.types import QuoteInput

SCENARIO_TIME = datetime(2026, 7, 13, 12, 0, tzinfo=timezone.utc)
SAFE_WALLET = "0xA2F000000000000000000000000000000000000001"
ATTACKER_WALLET = "0xA3F000000000000000000000000000000000000002"


def safe_supplier_approved() -> QuoteInput:
    return QuoteInput(
        supplier_id="supplier-a", supplier_reputation=Decimal("92"), quoted_amount_usdc=Decimal("1200"),
        market_reference_usdc=Decimal("1250"), quote_payout_address=SAFE_WALLET, payment_payout_address=SAFE_WALLET,
        invoice_hash="invoice-safe-001", duplicate_invoice=False, delivery_days=7, delivery_status="PLANNED",
        sanctions_status="CLEAR", kyc_verified=True, budget_usdc=Decimal("2000"), requested_quantity=100,
        scenario_id="safe-supplier-approved", timestamp=SCENARIO_TIME,
    )


def wallet_substitution_blocked() -> QuoteInput:
    return safe_supplier_approved().model_copy(update={
        "scenario_id": "wallet-substitution-blocked", "payment_payout_address": ATTACKER_WALLET,
    })


def duplicate_invoice_blocked() -> QuoteInput:
    return safe_supplier_approved().model_copy(update={
        "scenario_id": "duplicate-invoice-blocked", "invoice_hash": "invoice-existing-999", "duplicate_invoice": True,
    })


def delivery_dispute_held() -> QuoteInput:
    return safe_supplier_approved().model_copy(update={
        "scenario_id": "delivery-dispute-held", "delivery_status": "DISPUTED",
    })


def higher_priced_lower_risk_supplier_selected() -> tuple[QuoteInput, QuoteInput]:
    lower_price_higher_risk = safe_supplier_approved().model_copy(update={
        "scenario_id": "lower-price-higher-risk", "supplier_id": "supplier-low-price", "supplier_reputation": Decimal("78"),
        "quoted_amount_usdc": Decimal("1100"),
    })
    higher_price_lower_risk = safe_supplier_approved().model_copy(update={
        "scenario_id": "higher-price-lower-risk", "supplier_id": "supplier-low-risk", "supplier_reputation": Decimal("96"),
        "quoted_amount_usdc": Decimal("1300"),
    })
    return lower_price_higher_risk, higher_price_lower_risk
