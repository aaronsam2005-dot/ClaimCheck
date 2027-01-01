"""Amount-due calculations from the refund policy. Plain Decimal maths, no model involved."""
from __future__ import annotations

from decimal import Decimal

from claimcheck.money import round_paisa

# (late by MORE than this many minutes, share of order total, cap). Highest threshold first.
_LATE_TIERS = (
    (60, Decimal("0.50"), Decimal("200.00")),
    (30, Decimal("0.20"), Decimal("100.00")),
)


def late_refund(total: Decimal, minutes_late: int) -> Decimal:
    """Money owed for lateness alone: 0 up to 30 min, 20% (max 100) for 31-60, 50% (max 200) beyond."""
    for threshold, rate, cap in _LATE_TIERS:
        if minutes_late > threshold:
            return min(round_paisa(total * rate), cap)
    return round_paisa(total * Decimal(0))  # not late enough: still validates the type of total


def item_refund(
    unit_price: Decimal, quantity_ordered: int, quantity_claimed: int | None = None
) -> Decimal:
    """Money owed for an item problem: unit price x units affected.

    Units not stated (None) means one. Units claimed beyond what was ordered are capped at the
    ordered quantity, so we never pay more than the customer bought.
    """
    units = 1 if quantity_claimed is None else quantity_claimed
    if units < 1:
        raise ValueError(f"claimed units must be at least 1, got {units}")
    if quantity_ordered < 1:
        raise ValueError(f"ordered units must be at least 1, got {quantity_ordered}")
    return round_paisa(unit_price * min(units, quantity_ordered))


def larger_of(*amounts: Decimal) -> Decimal:
    """Policy: item problem and lateness together pay the larger of the two, never the sum.

    Every amount is validated and rounded to the paisa. No amounts gives 0.00.
    """
    return max((round_paisa(a) for a in amounts), default=Decimal("0.00"))
