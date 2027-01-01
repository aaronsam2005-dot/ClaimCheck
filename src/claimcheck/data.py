"""Load orders and customers from the dataset folder into validated models.

This module never reads test_cases.jsonl, so expected answers cannot leak in here.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from claimcheck.models import Customer, Order

DATASET_DIR = Path(__file__).resolve().parents[2] / "dataset"


def _read_json_list(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise TypeError(f"{path.name}: expected a JSON list at the top level")
    return data


def load_orders(path: Path = DATASET_DIR / "orders.json") -> dict[str, Order]:
    """Return all orders keyed by order_id. Raises on invalid or duplicate records."""
    orders: dict[str, Order] = {}
    for index, raw in enumerate(_read_json_list(path)):
        try:
            order = Order(**raw)
        except ValidationError as exc:
            raise ValueError(f"{path.name}[{index}] is invalid: {exc}") from exc
        if order.order_id in orders:
            raise ValueError(f"{path.name}: duplicate order_id {order.order_id}")
        orders[order.order_id] = order
    return orders


def load_customers(path: Path = DATASET_DIR / "customers.json") -> dict[str, Customer]:
    """Return all customers keyed by customer_id. Raises on invalid or duplicate records."""
    customers: dict[str, Customer] = {}
    for index, raw in enumerate(_read_json_list(path)):
        try:
            customer = Customer(**raw)
        except ValidationError as exc:
            raise ValueError(f"{path.name}[{index}] is invalid: {exc}") from exc
        if customer.customer_id in customers:
            raise ValueError(f"{path.name}: duplicate customer_id {customer.customer_id}")
        customers[customer.customer_id] = customer
    return customers
