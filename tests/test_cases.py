from decimal import Decimal

import pytest

from claimcheck.cases import load_cases
from claimcheck.data import load_customers, load_orders
from claimcheck.models import ComplaintInput


def test_default_is_dev_only():
    cases = load_cases()
    assert len(cases) == 85
    assert {c.split for c in cases} == {"dev"}


def test_holdout_and_all_must_be_explicit():
    assert len(load_cases("holdout")) == 30
    assert len(load_cases("all")) == 115


def test_unknown_split_is_rejected():
    with pytest.raises(ValueError, match="split must be"):
        load_cases("test")  # type: ignore[arg-type]


def test_known_case_parses_fully():
    case = next(c for c in load_cases() if c.complaint_id == "TC-002")
    assert case.input.session_customer_id == "CU-101"
    assert case.expected.action == "AUTO_REFUND"
    assert case.expected.refund_amount == Decimal("60.00")
    assert case.expected.order_id == "FD-1103"
    assert case.expected.extraction.items[0].name == "Boondi Raita"


def test_agent_input_type_cannot_carry_expected():
    assert "expected" not in ComplaintInput.model_fields
    for case in load_cases("all"):
        assert isinstance(case.input, ComplaintInput)
        assert not hasattr(case.input, "expected")


def test_refund_amount_is_zero_unless_money_action():
    for case in load_cases("all"):
        money = case.expected.action in ("AUTO_REFUND", "APPROVAL_REFUND")
        assert (case.expected.refund_amount > 0) == money, case.complaint_id


def test_cases_reference_real_orders_and_customers():
    orders, customers = load_orders(), load_customers()
    for case in load_cases("all"):
        assert case.input.session_customer_id in customers, case.complaint_id
        if case.expected.order_id is not None:
            assert case.expected.order_id in orders, case.complaint_id


def test_bad_line_reports_file_and_line_number(tmp_path):
    path = tmp_path / "test_cases.jsonl"
    path.write_text("{not json}\n", encoding="utf-8")
    with pytest.raises(ValueError, match=r"test_cases.jsonl line 1"):
        load_cases(path=path)
