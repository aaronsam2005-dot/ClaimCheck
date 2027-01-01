"""Typed data models for orders, customers and complaints.

Money is Decimal (rupees, 2 dp). Floats are rejected. Conversion to integer
paise happens at the database boundary, not here.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Annotated, Any, Literal, Self

from pydantic import AwareDatetime, BaseModel, BeforeValidator, ConfigDict, Field, model_validator

_TWO_DP = Decimal("0.01")


def _parse_money(value: Any) -> Decimal:
    """Turn a string or int into a non-negative Decimal with at most 2 decimal places."""
    if isinstance(value, (float, bool)):
        # Pydantic only converts ValueError into ValidationError, so TypeError (TRY004) is wrong here.
        raise ValueError("money must be a string or int, never a float or bool")  # noqa: TRY004
    try:
        amount = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"not a valid money amount: {value!r}") from None
    if not amount.is_finite():
        raise ValueError(f"money must be finite: {value!r}")
    if amount != amount.quantize(_TWO_DP):
        raise ValueError(f"money has more than 2 decimal places: {value!r}")
    if amount < 0:
        raise ValueError(f"money cannot be negative: {value!r}")
    return amount.quantize(_TWO_DP)


Money = Annotated[Decimal, BeforeValidator(_parse_money)]

Action = Literal["AUTO_REFUND", "APPROVAL_REFUND", "ESCALATE", "DENY", "ASK_CUSTOMER", "INFORM"]
ReasonCode = Literal[
    "SAFETY", "OUT_OF_SCOPE", "NOT_YOUR_ORDER", "NEED_INFO", "ALREADY_REFUNDED",
    "OUTSIDE_WINDOW", "ON_THE_WAY", "STUCK_ORDER", "EVIDENCE_CONFLICT",
    "ITEM_NOT_IN_ORDER", "WITHIN_GRACE", "QUALITY_REVIEW", "NEED_PHOTO",
    "REPEAT_CLAIMS", "ELIGIBLE", "ABOVE_LIMIT",
]
IssueType = Literal[
    "missing_item", "not_delivered", "late", "wrong_item",
    "spilled_damaged", "safety", "quality", "out_of_scope", "unclear",
]


class FrozenModel(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class ExtractedItem(FrozenModel):
    """An item the customer complains about, as named in their message."""

    name: str
    quantity: int = Field(gt=0)


class Extraction(FrozenModel):
    """A complaint read into fields. The rules work from this, never from the raw message."""

    order_id_mentioned: str | None
    issue_types: list[IssueType]
    items: list[ExtractedItem]


class OrderItem(FrozenModel):
    item_id: str
    name: str
    unit_price: Money
    quantity: int = Field(gt=0)


class Refund(FrozenModel):
    """An earlier refund on an order. item_id is None when the whole order was refunded."""

    item_id: str | None
    amount: Money


class Order(FrozenModel):
    order_id: str
    customer_id: str
    restaurant: str
    items: list[OrderItem] = Field(min_length=1)
    total: Money
    status: Literal["delivered", "out_for_delivery"]
    placed_at: AwareDatetime
    promised_at: AwareDatetime
    delivered_at: AwareDatetime | None
    otp_verified: bool
    delivery_photo: bool
    refunds: list[Refund]

    @model_validator(mode="after")
    def _delivered_at_matches_status(self) -> Self:
        if self.status == "delivered" and self.delivered_at is None:
            raise ValueError("a delivered order must have delivered_at")
        if self.status == "out_for_delivery" and self.delivered_at is not None:
            raise ValueError("an order out for delivery must not have delivered_at")
        return self


class Claim(FrozenModel):
    """One earlier refund claim by a customer (used for the R14 30-day check)."""

    claim_id: str
    date: date


class Customer(FrozenModel):
    customer_id: str
    refund_claims: list[Claim]


class ComplaintInput(FrozenModel):
    """What the agent is allowed to see. The expected answer is deliberately not here."""

    session_customer_id: str
    message: str
    photo_attached: bool
    received_at: AwareDatetime


_MONEY_ACTIONS = ("AUTO_REFUND", "APPROVAL_REFUND")


class Decision(FrozenModel):
    """The policy engine's verdict on one complaint (the fields of a scorer prediction line)."""

    action: Action
    refund_amount: Money
    reason_code: ReasonCode
    order_id: str | None

    @model_validator(mode="after")
    def _amount_matches_action(self) -> Self:
        pays = self.action in _MONEY_ACTIONS
        if pays and self.refund_amount <= 0:
            raise ValueError(f"{self.action} needs a refund amount above zero")
        if not pays and self.refund_amount != 0:
            raise ValueError(f"{self.action} must have a refund amount of 0.00")
        return self
