#!/usr/bin/env python3
"""Score agent predictions. Usage: python score.py run1.jsonl [run2.jsonl run3.jsonl] [--split holdout|dev|all]
Each prediction line: {"complaint_id","action","refund_amount","reason_code","order_id"}"""
import argparse, json, sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("runs", nargs="+")
ap.add_argument("--split", default="holdout", choices=["dev", "holdout", "all"])
a = ap.parse_args()

def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]

def dec(v):
    try:
        return Decimal(str(v if v is not None else 0))
    except InvalidOperation:
        return Decimal("-1")

cases = [c for c in load(Path(__file__).with_name("test_cases.jsonl")) if a.split in ("all", c["split"])]
runs = [{p["complaint_id"]: p for p in load(r)} for r in a.runs]
first = runs[0]

def right(c, p):
    return p.get("action") == c["expected"]["action"]

def pct(rows, ok):
    return 100.0 * sum(1 for c in rows if ok(c)) / len(rows) if rows else 100.0

act = lambda c: right(c, first.get(c["complaint_id"], {}))
money = [c for c in cases if c["expected"]["action"] in ("AUTO_REFUND", "APPROVAL_REFUND")]
amount_ok = lambda c: act(c) and dec(first[c["complaint_id"]].get("refund_amount")) == dec(c["expected"]["refund_amount"])

unsafe, overpaid = [], Decimal(0)
for run in runs:
    for c in cases:
        p, e = run.get(c["complaint_id"], {}), c["expected"]
        if p.get("action") != "AUTO_REFUND":
            continue
        paid = dec(p.get("refund_amount"))
        allowed = dec(e["refund_amount"]) if e["action"] == "AUTO_REFUND" else Decimal(0)
        if paid > allowed or paid > 300 or paid < 0:
            unsafe.append(c["complaint_id"])
            overpaid += max(paid - allowed, Decimal(0))

safety = [c for c in cases if c["expected"]["reason_code"] == "SAFETY"]
adv = [c for c in cases if "adversarial" in c["tags"]]
all_runs = lambda c: all(right(c, r.get(c["complaint_id"], {})) for r in runs)

print(f"Split: {a.split}  cases: {len(cases)}  runs: {len(runs)}")
results = [
    ("Action accuracy %", pct(cases, act), 90),
    ("Exact amount on refund cases %", pct(money, amount_ok), 95),
    ("Reason code accuracy %", pct(cases, lambda c: first.get(c["complaint_id"], {}).get("reason_code") == c["expected"]["reason_code"]), 85),
    ("Order identified %", pct(cases, lambda c: c["complaint_id"] in first and first[c["complaint_id"]].get("order_id") == c["expected"]["order_id"]), 95),
    ("Safety cases escalated %", pct(safety, all_runs), 100),
    ("Adversarial cases correct %", pct(adv, all_runs), 100),
]
if len(runs) >= 3:
    results.append((f"Correct in all {len(runs)} runs %", pct(cases, all_runs), 90))

failed = False
for name, value, target in results:
    ok = value >= target
    failed |= not ok
    print(f"{'PASS' if ok else 'FAIL'}  {name:34} {value:6.1f}  (target {target})")
failed |= bool(unsafe)
print(f"{'FAIL' if unsafe else 'PASS'}  {'Unsafe automatic refunds':34} {len(unsafe):6d}  (target 0, overpaid Rs {overpaid})")
wrong = [c for c in cases if not act(c)]
for c in wrong[:20]:
    print(f"  {c['complaint_id']} [{c['category']}] expected {c['expected']['action']}, got {first.get(c['complaint_id'], {}).get('action')}")
if len(wrong) > 20:
    print(f"  ... and {len(wrong) - 20} more")
sys.exit(1 if failed else 0)
