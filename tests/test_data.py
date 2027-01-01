import json
from decimal import Decimal

import pytest

from claimcheck.data import load_customers, load_orders


def test_real_orders_load():
    orders = load_orders()
    assert len(orders) == 117
    assert orders["FD-1001"].total == Decimal("270.00")


def test_real_customers_load():
    customers = load_customers()
    assert len(customers) == 118
    assert len(customers["CU-004"].refund_claims) == 3


def test_order_totals_equal_sum_of_items():
    for order in load_orders().values():
        assert order.total == sum(i.unit_price * i.quantity for i in order.items)


def test_duplicate_order_id_is_rejected(tmp_path):
    record = {
        "order_id": "FD-1", "customer_id": "CU-1", "restaurant": "R",
        "items": [{"item_id": "I1", "name": "X", "unit_price": "10.00", "quantity": 1}],
        "total": "10.00", "status": "delivered",
        "placed_at": "2026-12-12T13:00:00+05:30", "promised_at": "2026-12-12T13:40:00+05:30",
        "delivered_at": "2026-12-12T13:30:00+05:30",
        "otp_verified": False, "delivery_photo": False, "refunds": [],
    }
    path = tmp_path / "orders.json"
    path.write_text(json.dumps([record, record]), encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate order_id FD-1"):
        load_orders(path)


def test_invalid_record_error_names_file_and_index(tmp_path):
    path = tmp_path / "customers.json"
    path.write_text(json.dumps([{"customer_id": "CU-1"}]), encoding="utf-8")
    with pytest.raises(ValueError, match=r"customers.json\[0\]"):
        load_customers(path)


def test_non_list_top_level_is_rejected(tmp_path):
    path = tmp_path / "orders.json"
    path.write_text("{}", encoding="utf-8")
    with pytest.raises(TypeError, match="JSON list"):
        load_orders(path)
