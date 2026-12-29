#!/usr/bin/env python3
"""Day 3: Data Contracts in Practice: Producer-Owned Schemas, Breaking-Change Budgets & CI/CD CDC Gates on AWS.

Executable stdlib simulation proving:
  1. Producer-owned schema evolution & compatibility rules in GitHub Actions CI gates.
  2. The Breaking-Change Budget & Tombstoning protocol (grace window vs. unannounced drop).
  3. Runtime CDC ingestion failure modes:
     - Naive pass-through (downstream pipeline crash, 4h MTTR, wrong alert attribution).
     - Silent quarantine (silent business revenue undercount, zero alert).
     - Staff contract circuit breaker (WAP fail-closed, producer-attributed P1 alert, 15m MTTR).

Run: python3 aws-data-observability/Day3/example.py
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class FieldContract:
    name: str
    data_type: str
    nullable: bool
    description: str
    is_deprecated: bool = False
    deprecated_days_ago: Optional[int] = None
    removal_grace_days: int = 30


@dataclass(frozen=True)
class DataContract:
    contract_id: str
    producer_service: str
    dataset: str
    version: str
    fields: Dict[str, FieldContract]
    max_quarantine_pct: float = 2.0
    sla_freshness_seconds: int = 300
    downstream_consumers: Tuple[str, ...] = (
        "finance_reconciliation",
        "tax_dbt_model",
        "fraud_inference_v2",
        "executive_arr_dashboard",
    )


@dataclass(frozen=True)
class PRChangeScenario:
    scenario_id: str
    title: str
    description: str
    change_type: str  # ADD_FIELD, DROP_FIELD, MUTATE_TYPE, RENAME_FIELD
    target_field: str
    new_data_type: Optional[str]
    new_nullable: Optional[bool]
    has_default: bool
    is_tombstoned_in_contract: bool
    days_since_deprecation: int
    blast_radius_services: Tuple[str, ...]


@dataclass(frozen=True)
class PRGateResult:
    scenario_id: str
    ci_decision: str  # PASS or REJECT
    is_backward_compatible: bool
    violations: Tuple[str, ...]
    blast_radius_services: Tuple[str, ...]
    requires_producer_action: bool


@dataclass(frozen=True)
class StreamSimulationResult:
    runtime_mode: str
    total_records: int
    corrupted_records: int
    clean_records: int
    error_rate_pct: float
    quarantine_threshold_pct: float
    records_quarantined: int
    records_published: int
    quarantine_rate_pct: float
    circuit_breaker_tripped: bool
    downstream_status: str  # HEALTHY, FATAL_PIPELINE_CRASH, SILENT_DATA_CORRUPTION, BLOCKED_FAIL_CLOSED
    lakehouse_corrupted: bool
    completeness_pct: float
    alert_target: str       # none, data_platform_oncall, producer_service_oncall, producer_slack_warning
    estimated_mttr_minutes: int
    business_impact: str


# Baseline contract for checkout order stream (v1.2.0)
BASELINE_CONTRACT = DataContract(
    contract_id="contract_order_events",
    producer_service="checkout-service",
    dataset="orders_stream",
    version="1.2.0",
    max_quarantine_pct=2.0,
    fields={
        "order_id": FieldContract("order_id", "string", False, "Global UUID of order"),
        "customer_id": FieldContract("customer_id", "string", False, "Customer UUID"),
        "order_total": FieldContract("order_total", "float", False, "Total order amount in USD"),
        "billing_country": FieldContract("billing_country", "string", False, "ISO2 country code"),
        "legacy_promo_code": FieldContract(
            name="legacy_promo_code",
            data_type="string",
            nullable=True,
            description="Deprecated voucher code",
            is_deprecated=True,
            deprecated_days_ago=45,
            removal_grace_days=30,
        ),
    },
)

# Catalog of CI PR scenarios
PR_SCENARIOS: Dict[str, PRChangeScenario] = {
    "add_optional_field": PRChangeScenario(
        scenario_id="add_optional_field",
        title="Add Optional Field",
        description="Add optional field 'delivery_notes' (type: string, nullable: true)",
        change_type="ADD_FIELD",
        target_field="delivery_notes",
        new_data_type="string",
        new_nullable=True,
        has_default=True,
        is_tombstoned_in_contract=False,
        days_since_deprecation=0,
        blast_radius_services=(),
    ),
    "add_required_field_no_default": PRChangeScenario(
        scenario_id="add_required_field_no_default",
        title="Add Required Field Without Default",
        description="Add required field 'tax_identifier' without default value",
        change_type="ADD_FIELD",
        target_field="tax_identifier",
        new_data_type="string",
        new_nullable=False,
        has_default=False,
        is_tombstoned_in_contract=False,
        days_since_deprecation=0,
        blast_radius_services=(
            "finance_reconciliation",
            "tax_dbt_model",
            "fraud_inference_v2",
        ),
    ),
    "drop_field_unannounced": PRChangeScenario(
        scenario_id="drop_field_unannounced",
        title="Drop Field Unannounced",
        description="Drop active field 'billing_country' without prior contract deprecation notice",
        change_type="DROP_FIELD",
        target_field="billing_country",
        new_data_type=None,
        new_nullable=None,
        has_default=False,
        is_tombstoned_in_contract=False,
        days_since_deprecation=0,
        blast_radius_services=(
            "finance_reconciliation",
            "tax_dbt_model",
        ),
    ),
    "drop_field_tombstoned_expired": PRChangeScenario(
        scenario_id="drop_field_tombstoned_expired",
        title="Drop Tombstoned Field Post-Grace",
        description="Drop 'legacy_promo_code' tombstoned 45 days ago (grace window: 30 days)",
        change_type="DROP_FIELD",
        target_field="legacy_promo_code",
        new_data_type=None,
        new_nullable=None,
        has_default=False,
        is_tombstoned_in_contract=True,
        days_since_deprecation=45,
        blast_radius_services=(),
    ),
    "type_mutation_float_to_string": PRChangeScenario(
        scenario_id="type_mutation_float_to_string",
        title="Type Mutation Float to String",
        description="Mutate 'order_total' from float to formatted string (e.g. '$129.50')",
        change_type="MUTATE_TYPE",
        target_field="order_total",
        new_data_type="string",
        new_nullable=False,
        has_default=False,
        is_tombstoned_in_contract=False,
        days_since_deprecation=0,
        blast_radius_services=(
            "finance_reconciliation",
            "tax_dbt_model",
            "fraud_inference_v2",
            "executive_arr_dashboard",
        ),
    ),
    "rename_field_without_alias": PRChangeScenario(
        scenario_id="rename_field_without_alias",
        title="Rename Field Without Dual-Write Alias",
        description="Rename 'customer_id' to 'account_uuid' without backward-compatible dual-write alias",
        change_type="RENAME_FIELD",
        target_field="customer_id",
        new_data_type="string",
        new_nullable=False,
        has_default=False,
        is_tombstoned_in_contract=False,
        days_since_deprecation=0,
        blast_radius_services=(
            "finance_reconciliation",
            "fraud_inference_v2",
            "executive_arr_dashboard",
        ),
    ),
}


def evaluate_pr_gate(scenario_id: str) -> PRGateResult:
    """Evaluate a proposed producer schema change against the contract in CI."""
    scenario = PR_SCENARIOS[scenario_id]
    violations: List[str] = []

    if scenario.change_type == "ADD_FIELD":
        if not scenario.new_nullable and not scenario.has_default:
            violations.append(
                f"Required field '{scenario.target_field}' added without default value (breaks backward compatibility)"
            )

    elif scenario.change_type == "DROP_FIELD":
        if not scenario.is_tombstoned_in_contract:
            violations.append(
                f"Field '{scenario.target_field}' dropped without 30-day deprecation grace window"
            )
        elif scenario.days_since_deprecation < 30:
            violations.append(
                f"Field '{scenario.target_field}' has only been tombstoned for {scenario.days_since_deprecation}d "
                f"(SLA requires 30d grace window)"
            )

    elif scenario.change_type == "MUTATE_TYPE":
        violations.append(
            f"Type mismatch on '{scenario.target_field}': expected float, received string"
        )

    elif scenario.change_type == "RENAME_FIELD":
        violations.append(
            f"Field '{scenario.target_field}' removed; new field missing backward-compatible alias"
        )

    is_compatible = len(violations) == 0
    ci_decision = "PASS" if is_compatible else "REJECT"

    return PRGateResult(
        scenario_id=scenario_id,
        ci_decision=ci_decision,
        is_backward_compatible=is_compatible,
        violations=tuple(violations),
        blast_radius_services=scenario.blast_radius_services,
        requires_producer_action=not is_compatible,
    )


def run_stream_simulation(
    runtime_mode: str,
    error_rate_pct: float,
    quarantine_threshold_pct: float = 2.0,
    total_records: int = 10_000,
) -> StreamSimulationResult:
    """Simulate runtime CDC ingestion stream when an uncontracted change slips past CI.

    Modes:
      - 'naive_pass_through': No contract gate; all records land in Lakehouse Bronze.
      - 'silent_quarantine': Bad records filtered to DLQ, but no threshold circuit breaker.
      - 'staff_circuit_breaker': Bounded quarantine; trips if quarantine_rate > threshold.
    """
    error_rate_pct = float(error_rate_pct)
    quarantine_threshold_pct = float(quarantine_threshold_pct)
    corrupted_records = int(round(total_records * (error_rate_pct / 100.0)))
    clean_records = total_records - corrupted_records

    if runtime_mode == "naive_pass_through":
        records_quarantined = 0
        records_published = total_records
        quarantine_rate_pct = 0.0
        circuit_breaker_tripped = False
        lakehouse_corrupted = error_rate_pct > 0.0
        completeness_pct = 100.0
        downstream_status = (
            "FATAL_PIPELINE_CRASH" if error_rate_pct > 0.0 else "HEALTHY"
        )
        alert_target = "data_platform_oncall" if error_rate_pct > 0.0 else "none"
        estimated_mttr_minutes = 240 if error_rate_pct > 0.0 else 0
        business_impact = (
            "Critical: Downstream dbt models fail on parse; financial reports blocked; 4h recovery"
            if error_rate_pct > 0.0
            else "Normal: Clean ingestion"
        )

    elif runtime_mode == "silent_quarantine":
        records_quarantined = corrupted_records
        records_published = clean_records
        quarantine_rate_pct = round(error_rate_pct, 1)
        circuit_breaker_tripped = False
        lakehouse_corrupted = False
        completeness_pct = round((clean_records / total_records) * 100.0, 1)
        downstream_status = (
            "SILENT_DATA_CORRUPTION" if error_rate_pct > 0.0 else "HEALTHY"
        )
        alert_target = "none"
        estimated_mttr_minutes = 720 if error_rate_pct > 0.0 else 0
        dollars_lost = corrupted_records * 125
        business_impact = (
            f"Silent data corruption: Lakehouse queries succeed but understate revenue by ${dollars_lost:,} USD!"
            if error_rate_pct > 0.0
            else "Normal: Clean ingestion"
        )

    elif runtime_mode == "staff_circuit_breaker":
        records_quarantined = corrupted_records
        quarantine_rate_pct = round(error_rate_pct, 1)
        circuit_breaker_tripped = error_rate_pct > quarantine_threshold_pct
        lakehouse_corrupted = False

        if circuit_breaker_tripped:
            # WAP fail-closed: uncommitted branch dropped, zero corrupted or partial records published
            records_published = 0
            completeness_pct = 0.0
            downstream_status = "BLOCKED_FAIL_CLOSED"
            alert_target = "producer_service_oncall"
            estimated_mttr_minutes = 15
            business_impact = (
                "Protected: Pipeline fails closed; producer paged immediately with contract violation diff; 15m rollback"
            )
        else:
            records_published = clean_records
            completeness_pct = round((clean_records / total_records) * 100.0, 1)
            downstream_status = (
                "PARTIAL_DEGRADED" if error_rate_pct > 0.0 else "HEALTHY"
            )
            alert_target = (
                "producer_slack_warning" if error_rate_pct > 0.0 else "none"
            )
            estimated_mttr_minutes = 30 if error_rate_pct > 0.0 else 0
            business_impact = (
                f"Tolerable quarantine ({quarantine_rate_pct}% <= {quarantine_threshold_pct}% threshold); warning sent to producer"
                if error_rate_pct > 0.0
                else "Normal: Clean ingestion"
            )

    else:
        raise ValueError(f"Unknown runtime mode: {runtime_mode}")

    return StreamSimulationResult(
        runtime_mode=runtime_mode,
        total_records=total_records,
        corrupted_records=corrupted_records,
        clean_records=clean_records,
        error_rate_pct=error_rate_pct,
        quarantine_threshold_pct=quarantine_threshold_pct,
        records_quarantined=records_quarantined,
        records_published=records_published,
        quarantine_rate_pct=quarantine_rate_pct,
        circuit_breaker_tripped=circuit_breaker_tripped,
        downstream_status=downstream_status,
        lakehouse_corrupted=lakehouse_corrupted,
        completeness_pct=completeness_pct,
        alert_target=alert_target,
        estimated_mttr_minutes=estimated_mttr_minutes,
        business_impact=business_impact,
    )


def main() -> None:
    print("=" * 78)
    print("DAY 3 SIMULATION: PRODUCER-OWNED DATA CONTRACTS & CDC CIRCUIT BREAKERS")
    print("=" * 78)

    # 1. Evaluate PR Gate Scenarios
    print("\n--- 1. GitHub Actions Pre-Merge CI Contract Linter ---")
    for s_key in PR_SCENARIOS:
        res = evaluate_pr_gate(s_key)
        icon = "✅" if res.ci_decision == "PASS" else "❌"
        print(f"{icon} [{res.ci_decision}] {s_key:<30} -> Violations: {len(res.violations)}, Broken Consumers: {len(res.blast_radius_services)}")
        if res.violations:
            for v in res.violations:
                print(f"     └─ Cause: {v}")
            print(f"     └─ Blast Radius: {', '.join(res.blast_radius_services)}")

    # PR Gate Assertions
    opt_res = evaluate_pr_gate("add_optional_field")
    assert opt_res.ci_decision == "PASS"
    assert len(opt_res.violations) == 0

    req_res = evaluate_pr_gate("add_required_field_no_default")
    assert req_res.ci_decision == "REJECT"
    assert len(req_res.violations) == 1
    assert len(req_res.blast_radius_services) == 3

    drop_unannounced = evaluate_pr_gate("drop_field_unannounced")
    assert drop_unannounced.ci_decision == "REJECT"
    assert len(drop_unannounced.violations) == 1

    drop_tombstoned = evaluate_pr_gate("drop_field_tombstoned_expired")
    assert drop_tombstoned.ci_decision == "PASS"
    assert len(drop_tombstoned.violations) == 0

    mutate_type = evaluate_pr_gate("type_mutation_float_to_string")
    assert mutate_type.ci_decision == "REJECT"
    assert len(mutate_type.blast_radius_services) == 4

    rename_no_alias = evaluate_pr_gate("rename_field_without_alias")
    assert rename_no_alias.ci_decision == "REJECT"

    # 2. Evaluate Runtime Stream Scenarios (8% corrupted records)
    print("\n--- 2. Runtime CDC Ingestion Stream (10,000 Events, 8.0% Corrupted Records) ---")
    modes = ["naive_pass_through", "silent_quarantine", "staff_circuit_breaker"]
    results = {}
    for m in modes:
        sim = run_stream_simulation(m, error_rate_pct=8.0, quarantine_threshold_pct=2.0)
        results[m] = sim
        print(f"\nMode: {m}")
        print(f"  Published: {sim.records_published} | Quarantined: {sim.records_quarantined} ({sim.quarantine_rate_pct}%)")
        print(f"  Breaker Tripped: {sim.circuit_breaker_tripped} | Status: {sim.downstream_status}")
        print(f"  Lakehouse Corrupted: {sim.lakehouse_corrupted} | Alert Target: {sim.alert_target} | MTTR: {sim.estimated_mttr_minutes}m")
        print(f"  Impact: {sim.business_impact}")

    # Runtime Assertions
    # Mode 1: Naive pass through publishes everything and poisons lakehouse
    n_sim = results["naive_pass_through"]
    assert n_sim.records_published == 10_000
    assert n_sim.records_quarantined == 0
    assert n_sim.lakehouse_corrupted is True
    assert n_sim.alert_target == "data_platform_oncall"
    assert n_sim.estimated_mttr_minutes == 240

    # Mode 2: Silent quarantine drops bad records, publishes partial data, no alerts
    s_sim = results["silent_quarantine"]
    assert s_sim.records_published == 9_200
    assert s_sim.records_quarantined == 800
    assert s_sim.lakehouse_corrupted is False
    assert s_sim.circuit_breaker_tripped is False
    assert s_sim.downstream_status == "SILENT_DATA_CORRUPTION"
    assert s_sim.alert_target == "none"
    assert s_sim.estimated_mttr_minutes == 720

    # Mode 3: Staff circuit breaker trips (8% > 2%), fails closed, pages producer
    c_sim = results["staff_circuit_breaker"]
    assert c_sim.records_published == 0
    assert c_sim.records_quarantined == 800
    assert c_sim.circuit_breaker_tripped is True
    assert c_sim.downstream_status == "BLOCKED_FAIL_CLOSED"
    assert c_sim.alert_target == "producer_service_oncall"
    assert c_sim.estimated_mttr_minutes == 15

    # Test baseline clean run (0% error) across all modes
    for m in modes:
        clean_sim = run_stream_simulation(m, error_rate_pct=0.0)
        assert clean_sim.records_published == 10_000
        assert clean_sim.records_quarantined == 0
        assert clean_sim.downstream_status == "HEALTHY"
        assert clean_sim.circuit_breaker_tripped is False
        assert clean_sim.alert_target == "none"

    # Test sub-threshold error rate (1% error <= 2% threshold) for staff_circuit_breaker
    sub_sim = run_stream_simulation("staff_circuit_breaker", error_rate_pct=1.0, quarantine_threshold_pct=2.0)
    assert sub_sim.records_published == 9_900
    assert sub_sim.records_quarantined == 100
    assert sub_sim.circuit_breaker_tripped is False
    assert sub_sim.downstream_status == "PARTIAL_DEGRADED"
    assert sub_sim.alert_target == "producer_slack_warning"
    assert sub_sim.estimated_mttr_minutes == 30

    print("\n" + "=" * 78)
    print("ALL ASSERTIONS PASSED: Data Contracts & Circuit Breakers Verified.")
    print("=" * 78)


if __name__ == "__main__":
    main()
