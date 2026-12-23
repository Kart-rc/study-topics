#!/usr/bin/env python3
"""Day 1: Write-Audit-Publish (WAP) Circuit Breaker on AWS S3 + Apache Iceberg.

Executable stdlib simulation comparing:
  1. Direct Append (no circuit breaker)
  2. WAP with Iceberg Branching (fail-closed at batch level)
  3. WAP with Row-Level Quarantine (split clean vs. bad records)

Run: python3 aws-data-observability/Day1/example.py
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class BatchProfile:
    name: str
    description: str
    row_count: int
    avg_order_usd: float
    null_customer_pct: float
    duplicate_order_pct: float
    corrupt_row_pct: float  # % of rows actually invalid if split row-by-row


BASELINE = {
    "snapshot_id": "snap_100",
    "rolling_7d_rows": 10_000,
    "rolling_7d_avg_usd": 48.50,
    "downstream_consumers": ["Athena Exec Revenue", "Redshift Finance Mart", "SageMaker Fraud Features"],
}

THRESHOLDS = {
    "min_row_ratio": 0.70,          # Alert/block if rows < 70% of 7-day median
    "max_row_ratio": 1.40,          # Alert/block if rows > 140% of 7-day median
    "max_avg_multiplier": 2.00,     # Alert/block if avg order > 2x baseline
    "max_null_customer_pct": 1.0,   # Max 1% null customer_id
    "max_duplicate_pct": 0.1,       # Max 0.1% duplicate order_id
}

SCENARIOS: List[BatchProfile] = [
    BatchProfile(
        name="healthy",
        description="Normal hourly orders batch",
        row_count=10_240,
        avg_order_usd=49.10,
        null_customer_pct=0.05,
        duplicate_order_pct=0.0,
        corrupt_row_pct=0.0,
    ),
    BatchProfile(
        name="unit_bug_100x",
        description="Upstream service deploys cents instead of dollars (100x spike)",
        row_count=10_120,
        avg_order_usd=4890.00,
        null_customer_pct=0.04,
        duplicate_order_pct=0.0,
        corrupt_row_pct=100.0,
    ),
    BatchProfile(
        name="upstream_null_drop",
        description="CDC schema mismatch nulls customer_id on 38% of rows",
        row_count=9_980,
        avg_order_usd=47.80,
        null_customer_pct=38.0,
        duplicate_order_pct=0.0,
        corrupt_row_pct=38.0,
    ),
    BatchProfile(
        name="volume_cliff",
        description="MSK consumer lag stalls 88% of events before batch cutoff",
        row_count=1_200,
        avg_order_usd=48.90,
        null_customer_pct=0.08,
        duplicate_order_pct=0.0,
        corrupt_row_pct=0.0,
    ),
    BatchProfile(
        name="duplicate_replay",
        description="Un-deduped backfill replays the previous hour twice",
        row_count=19_900,
        avg_order_usd=48.40,
        null_customer_pct=0.05,
        duplicate_order_pct=49.2,
        corrupt_row_pct=49.2,
    ),
]


def audit_batch(batch: BatchProfile) -> Tuple[bool, List[str]]:
    """Run deterministic Data Quality checks equivalent to Glue Data Quality / PyDeequ."""
    failures: List[str] = []
    row_ratio = batch.row_count / BASELINE["rolling_7d_rows"]
    avg_ratio = batch.avg_order_usd / BASELINE["rolling_7d_avg_usd"]

    if row_ratio < THRESHOLDS["min_row_ratio"]:
        failures.append(f"VOLUME_LOW ({batch.row_count} rows = {row_ratio:.0%} of baseline)")
    if row_ratio > THRESHOLDS["max_row_ratio"]:
        failures.append(f"VOLUME_HIGH ({batch.row_count} rows = {row_ratio:.0%} of baseline)")
    if avg_ratio > THRESHOLDS["max_avg_multiplier"]:
        failures.append(f"DISTRIBUTION_SPIKE (avg=${batch.avg_order_usd:,.2f}, {avg_ratio:.1f}x baseline)")
    if batch.null_customer_pct > THRESHOLDS["max_null_customer_pct"]:
        failures.append(f"NULL_SPIKE (customer_id null={batch.null_customer_pct:.1f}%)")
    if batch.duplicate_order_pct > THRESHOLDS["max_duplicate_pct"]:
        failures.append(f"UNIQUENESS_FAIL (duplicate order_id={batch.duplicate_order_pct:.1f}%)")

    return (len(failures) == 0), failures


def simulate(batch: BatchProfile, mode: str) -> Dict[str, object]:
    """Simulate publishing a batch under direct_append, wap_fail_closed, or wap_quarantine."""
    passed, failures = audit_batch(batch)
    staged_snapshot = "snap_101"

    if mode == "direct_append":
        # Writes directly to main; consumers immediately read bad data on failure.
        return {
            "mode": mode,
            "scenario": batch.name,
            "audit_passed": passed,
            "main_snapshot": staged_snapshot,
            "quarantined_rows": 0,
            "downstream_poisoned": not passed,
            "blast_radius": len(BASELINE["downstream_consumers"]) if not passed else 0,
            "freshness_breached": False,
            "failures": failures,
        }

    if mode == "wap_fail_closed":
        # Writes to audit_branch; fast-forwards main ONLY if all audit gates pass.
        return {
            "mode": mode,
            "scenario": batch.name,
            "audit_passed": passed,
            "main_snapshot": staged_snapshot if passed else BASELINE["snapshot_id"],
            "quarantined_rows": 0 if passed else batch.row_count,
            "downstream_poisoned": False,
            "blast_radius": 0,
            "freshness_breached": not passed,
            "failures": failures,
        }

    if mode == "wap_quarantine":
        # Isolates invalid rows into orders_quarantine, BUT only safe when the batch
        # itself is not globally broken (e.g., volume cliff or 100% unit bug).
        global_batch_failure = any(
            f.startswith(("VOLUME_LOW", "DISTRIBUTION_SPIKE")) for f in failures
        )
        if passed:
            return {
                "mode": mode,
                "scenario": batch.name,
                "audit_passed": True,
                "main_snapshot": staged_snapshot,
                "quarantined_rows": 0,
                "downstream_poisoned": False,
                "blast_radius": 0,
                "freshness_breached": False,
                "failures": [],
            }
        if global_batch_failure:
            # Must still fail-closed! Row-level quarantine cannot rescue a missing-data cliff
            # or a 100% currency-unit bug.
            return {
                "mode": mode,
                "scenario": batch.name,
                "audit_passed": False,
                "main_snapshot": BASELINE["snapshot_id"],
                "quarantined_rows": batch.row_count,
                "downstream_poisoned": False,
                "blast_radius": 0,
                "freshness_breached": True,
                "failures": failures + ["ESCALATED_TO_FAIL_CLOSED"],
            }
        bad_rows = int(round(batch.row_count * (batch.corrupt_row_pct / 100.0)))
        clean_rows = batch.row_count - bad_rows
        # Warning: publishing only 62% of orders still distorts aggregate revenue totals!
        return {
            "mode": mode,
            "scenario": batch.name,
            "audit_passed": False,
            "main_snapshot": f"{staged_snapshot}_clean({clean_rows}r)",
            "quarantined_rows": bad_rows,
            "downstream_poisoned": False,
            "blast_radius": 1,  # Aggregate totals understated until quarantine is replayed
            "freshness_breached": False,
            "failures": failures + [f"QUARANTINED_{bad_rows}_ROWS"],
        }

    raise ValueError(f"Unknown mode: {mode}")


def main() -> None:
    modes = ["direct_append", "wap_fail_closed", "wap_quarantine"]
    print("=== Day 1: WAP Circuit Breaker Simulation (prod.orders on S3 + Iceberg) ===\n")
    for scenario in SCENARIOS:
        print(f"Scenario: {scenario.name} — {scenario.description}")
        for mode in modes:
            res = simulate(scenario, mode)
            print(
                f"  [{mode:15s}] main={res['main_snapshot']:22s} "
                f"poisoned={str(res['downstream_poisoned']):5s} "
                f"blast={res['blast_radius']} "
                f"stale={str(res['freshness_breached']):5s} "
                f"quarantined={res['quarantined_rows']:5d}"
            )
        print()

    # Deterministic assertions for CI / self-check
    r_direct = simulate(SCENARIOS[1], "direct_append")
    assert r_direct["downstream_poisoned"] is True and r_direct["blast_radius"] == 3

    r_wap = simulate(SCENARIOS[1], "wap_fail_closed")
    assert r_wap["main_snapshot"] == "snap_100"
    assert r_wap["downstream_poisoned"] is False
    assert r_wap["freshness_breached"] is True

    r_healthy = simulate(SCENARIOS[0], "wap_fail_closed")
    assert r_healthy["main_snapshot"] == "snap_101"
    assert r_healthy["downstream_poisoned"] is False

    r_quar_cliff = simulate(SCENARIOS[3], "wap_quarantine")
    assert r_quar_cliff["main_snapshot"] == "snap_100"
    assert "ESCALATED_TO_FAIL_CLOSED" in r_quar_cliff["failures"]

    print("All WAP simulation assertions passed.")


if __name__ == "__main__":
    main()
