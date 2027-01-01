from decimal import Decimal

import pytest
from pydantic import ValidationError

from claimcheck.models import ComplaintInput, Order


def make_order(**overrides):
    data = {
        "order_id": "FD-1001",
        "customer_id": "CU-001",
        "restaurant": "Wok Express",
        "items": [{"item_id": "I1", "name": "Soup", "unit_price": "110.00", "quantity": 1}],
        "total": "110.00",
        "status": "delivered",
        "placed_at": "2026-12-12T13:39:00+05:30",
        "promised_at": "2026-12-12T14:19:00+05:30",
        "delivered_at": "2026-12-12T14:14:00+05:30",
        "otp_verified": False,
        "delivery_photo": False,
        "refunds": [],
    }
    data.update(overrides)
    return data


def test_valid_order_parses_money_as_decimal():
    order = Order(**make_order())
    assert order.total == Decimal("110.00")
    assert isinstance(order.items[0].unit_price, Decimal)


@pytest.mark.parametrize("bad", [110.0, "abc", "-5.00", "10.005", "NaN", True, None])
def test_bad_money_is_rejected(bad):
    with pytest.raises(ValidationError):
        Order(**make_order(total=bad))


def test_whole_order_refund_has_null_item_id():
    order = Order(**make_order(refunds=[{"item_id": None, "amount": "110.00"}]))
    assert order.refunds[0].item_id is None


def test_delivered_order_requires_delivered_at():
    with pytest.raises(ValidationError):
        Order(**make_order(delivered_at=None))


def test_out_for_delivery_order_has_no_delivered_at():
    order = Order(**make_order(status="out_for_delivery", delivered_at=None))
    assert order.delivered_at is None
    with pytest.raises(ValidationError):
        Order(**make_order(status="out_for_delivery"))


def test_naive_datetime_is_rejected():
    with pytest.raises(ValidationError):
        Order(**make_order(placed_at="2026-12-12T13:39:00"))


def test_unknown_field_is_rejected():
    with pytest.raises(ValidationError):
        Order(**make_order(surprise="x"))


def test_complaint_input_has_no_expected_field():
    with pytest.raises(ValidationError):
        ComplaintInput(
            session_customer_id="CU-054",
            message="Noodles were soggy.",
            photo_attached=False,
            received_at="2026-12-12T12:23:00+05:30",
            expected={"action": "ESCALATE"},
        )
