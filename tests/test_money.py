from decimal import Decimal

import pytest

from claimcheck.money import round_paisa


def test_exact_amount_is_unchanged_and_has_two_places():
    assert str(round_paisa(Decimal(90))) == "90.00"
    assert str(round_paisa(Decimal("54.00"))) == "54.00"


def test_rounds_to_nearest_paisa():
    assert round_paisa(Decimal("10.004")) == Decimal("10.00")
    assert round_paisa(Decimal("10.006")) == Decimal("10.01")


def test_exact_half_rounds_up_not_to_even():
    assert round_paisa(Decimal("0.025")) == Decimal("0.03")  # half-even would give 0.02
    assert round_paisa(Decimal("0.035")) == Decimal("0.04")


def test_twenty_percent_of_a_total():
    assert round_paisa(Decimal("270.00") * Decimal("0.20")) == Decimal("54.00")


@pytest.mark.parametrize("bad", [10.5, 10, "10.00", None])
def test_non_decimal_is_rejected(bad):
    with pytest.raises(TypeError):
        round_paisa(bad)
