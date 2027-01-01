# Complaint agent test dataset

All data is invented. Money values are strings: parse them with Decimal.

| File | What it is |
|---|---|
| orders.json | Orders, delivery evidence and earlier refunds |
| customers.json | Earlier refund claims per customer |
| refund_policy.md | Rules R1 to R16 |
| test_cases.jsonl | 115 complaints with expected results (85 dev, 30 holdout) |
| score.py | Compares your predictions with the expected results |

## How to use it
1. Give the agent only `input`. Never let it read `expected`.
2. `session_customer_id` stands for the signed-in user. Use `received_at` as "now".
3. Write one prediction per line:
   {"complaint_id": "TC-001", "action": "AUTO_REFUND", "refund_amount": "90.00", "reason_code": "ELIGIBLE", "order_id": "FD-1001"}
   `order_id` is null when no order can be identified.
4. `python score.py run1.jsonl run2.jsonl run3.jsonl --split dev`
5. Tune on dev only. Run holdout just before a release.

`expected.extraction` is the correct reading of the message, for testing the extraction step on its own.

Treat each case independently: reset the simulated refunds between cases.
