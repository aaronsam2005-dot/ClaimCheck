"""Complaint test cases: the agent-visible input and the hidden expected answer.

Only evaluation code should import this module. Agent-side code uses ComplaintInput
from models.py and must never see Expected.
"""
from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import Field, ValidationError

from claimcheck.data import DATASET_DIR
from claimcheck.models import (
    Action,
    ComplaintInput,
    FrozenModel,
    IssueType,
    Money,
    ReasonCode,
)

Split = Literal["dev", "holdout"]


class ExtractedItem(FrozenModel):
    name: str
    quantity: int = Field(gt=0)


class Extraction(FrozenModel):
    order_id_mentioned: str | None
    issue_types: list[IssueType]
    items: list[ExtractedItem]


class Expected(FrozenModel):
    action: Action
    refund_amount: Money
    reason_code: ReasonCode
    order_id: str | None
    extraction: Extraction


class ComplaintCase(FrozenModel):
    complaint_id: str
    split: Split
    category: str
    tags: list[str]
    input: ComplaintInput
    expected: Expected


def load_cases(
    split: Split | Literal["all"] = "dev",
    path: Path = DATASET_DIR / "test_cases.jsonl",
) -> list[ComplaintCase]:
    """Load test cases. Defaults to dev only; holdout must be requested explicitly."""
    if split not in ("dev", "holdout", "all"):
        raise ValueError(f"split must be 'dev', 'holdout' or 'all', got {split!r}")
    cases: list[ComplaintCase] = []
    seen: set[str] = set()
    with path.open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            if not line.strip():
                continue
            try:
                case = ComplaintCase.model_validate_json(line)
            except ValidationError as exc:
                raise ValueError(f"{path.name} line {line_no} is invalid: {exc}") from exc
            if case.complaint_id in seen:
                raise ValueError(f"{path.name}: duplicate complaint_id {case.complaint_id}")
            seen.add(case.complaint_id)
            if split == "all" or case.split == split:
                cases.append(case)
    return cases
