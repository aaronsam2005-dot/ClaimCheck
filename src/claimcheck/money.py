"""Money helpers. All rounding of rupee amounts happens here and nowhere else."""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

_PAISA = Decimal("0.01")


def round_paisa(amount: Decimal) -> Decimal:
    """Round a rupee amount to the nearest paisa; an exact half rounds up (0.025 -> 0.03)."""
    if not isinstance(amount, Decimal):
        raise TypeError(f"amount must be a Decimal, got {type(amount).__name__}")
    return amount.quantize(_PAISA, rounding=ROUND_HALF_UP)
