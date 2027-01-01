from decimal import Decimal

import pytest

from claimcheck.amounts import item_refund, larger_of, late_refund

TOTAL = Decimal("270.00")


@pytest.mark.parametrize(
    ("minutes_late", "expected"),
    [
        (-5, "0.00"),    # early
        (0, "0.00"),
        (30, "0.00"),    # last minute of the grace period
        (31, "54.00"),   # first minute of the 20% tier
        (60, "54.00"),   # last minute of the 20% tier
        (61, "135.00"),  # first minute of the 50% tier
        (90, "135.00"),
    ],
)
def test_tier_boundaries(minutes_late, expected):
    assert late_refund(TOTAL, minutes_late) == Decimal(expected)


def test_twenty_percent_tier_is_capped_at_100():
    assert late_refund(Decimal("1000.00"), 40) == Decimal("100.00")
    assert late_refund(Decimal("500.00"), 40) == Decimal("100.00")  # exactly at the cap


def test_fifty_percent_tier_is_capped_at_200():
    assert late_refund(Decimal("1000.00"), 90) == Decimal("200.00")
    assert late_refund(Decimal("400.00"), 90) == Decimal("200.00")  # exactly at the cap


def test_result_always_has_two_decimal_places():
    for minutes in (0, 40, 90):
        assert late_refund(TOTAL, minutes).as_tuple().exponent == -2


@pytest.mark.parametrize("minutes_late", [0, 40, 90])
def test_float_total_is_rejected_at_every_lateness(minutes_late):
    with pytest.raises(TypeError):
        late_refund(270.0, minutes_late)  # type: ignore[arg-type]


PRICE = Decimal("60.00")


def test_unstated_quantity_means_one_unit():
    assert item_refund(PRICE, quantity_ordered=2) == Decimal("60.00")


def test_claimed_units_multiply_the_unit_price():
    assert item_refund(PRICE, quantity_ordered=3, quantity_claimed=2) == Decimal("120.00")


def test_claiming_all_ordered_units():
    assert item_refund(PRICE, quantity_ordered=2, quantity_claimed=2) == Decimal("120.00")


def test_claim_above_ordered_quantity_is_capped():
    assert item_refund(PRICE, quantity_ordered=2, quantity_claimed=5) == Decimal("120.00")


def test_item_refund_has_two_decimal_places():
    assert item_refund(Decimal(60), quantity_ordered=1).as_tuple().exponent == -2


@pytest.mark.parametrize("claimed", [0, -1])
def test_non_positive_claim_is_rejected(claimed):
    with pytest.raises(ValueError, match="claimed units"):
        item_refund(PRICE, quantity_ordered=2, quantity_claimed=claimed)


def test_non_positive_ordered_quantity_is_rejected():
    with pytest.raises(ValueError, match="ordered units"):
        item_refund(PRICE, quantity_ordered=0)


def test_float_price_is_rejected():
    with pytest.raises(TypeError):
        item_refund(60.0, quantity_ordered=1)  # type: ignore[arg-type]


def test_larger_of_returns_the_larger_not_the_sum():
    assert larger_of(Decimal("60.00"), Decimal("54.00")) == Decimal("60.00")
    assert larger_of(Decimal("54.00"), Decimal("60.00")) == Decimal("60.00")


def test_larger_of_equal_amounts():
    assert larger_of(Decimal("54.00"), Decimal("54.00")) == Decimal("54.00")


def test_larger_of_single_amount_is_normalised_to_two_places():
    assert str(larger_of(Decimal(5))) == "5.00"


def test_larger_of_nothing_is_zero():
    result = larger_of()
    assert result == Decimal("0.00")
    assert result.as_tuple().exponent == -2


def test_larger_of_rejects_a_float_even_when_it_is_not_the_largest():
    with pytest.raises(TypeError):
        larger_of(Decimal("60.00"), 1.0)  # type: ignore[arg-type]
