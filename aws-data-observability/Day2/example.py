#!/usr/bin/env python3
"""Day 2: Apache Iceberg Metadata Internals: Manifest Pruning, Compaction & S3 Read Amplification.

Executable stdlib simulation proving:
  1. Manifest List Pruning vs. Manifest File Pruning
  2. Why `rewrite_data_files` alone leaves query planning slow (the uncompacted manifest trap)
  3. The exponential latency & S3 503 SlowDown cliff under high query concurrency
  4. The impact of `rewrite_manifests` and `write.object-storage.enabled`

Run: python3 aws-data-observability/Day2/example.py
"""

from dataclasses import dataclass
import math
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class DataFile:
    file_id: str
    partition_date: str
    tenant_min: str
    tenant_max: str
    size_mb: int
    row_count: int
    s3_prefix: str


@dataclass(frozen=True)
class ManifestEntry:
    manifest_id: str
    partition_min: str
    partition_max: str
    data_files: Tuple[DataFile, ...]
    manifest_size_kb: int = 12


@dataclass(frozen=True)
class TableState:
    name: str
    description: str
    manifest_list: Tuple[ManifestEntry, ...]
    has_object_storage_hash: bool
    is_manifest_compacted: bool
    is_data_compacted: bool


@dataclass(frozen=True)
class QuerySpec:
    name: str
    description: str
    filter_dates: Optional[Tuple[str, ...]]  # None means full scan across all dates
    filter_tenant: Optional[str]            # None means all tenants


@dataclass(frozen=True)
class PlanResult:
    scenario_name: str
    query_name: str
    manifests_total: int
    manifests_read: int
    manifest_pruning_pct: float
    data_files_total: int
    data_files_read: int
    file_pruning_pct: float
    planning_s3_gets: int
    planning_latency_ms: float
    s3_503_throttled: bool
    bytes_scanned_mb: int
    concurrency_tested: int


# Partitions: 4 days (2026-12-21 to 2026-12-24)
DATES = ["2026-12-21", "2026-12-22", "2026-12-23", "2026-12-24"]


def build_table_states() -> Dict[str, TableState]:
    """Build the 4 representative production table states."""
    # 1. UNCOMPACTED STREAMING:
    # 80 micro-batch streaming commits (20 per day).
    # Each commit wrote 1 manifest with 2 small files (15 MB each).
    # Total: 80 manifests, 160 data files (2,400 MB).
    # Tenant IDs are randomly distributed in each file (tenant_01 to tenant_20).
    streaming_manifests: List[ManifestEntry] = []
    file_counter = 0
    for d_idx, d in enumerate(DATES):
        for c in range(20):
            m_id = f"m_stream_{d_idx}_{c:02d}"
            df1 = DataFile(
                file_id=f"f_{file_counter:03d}",
                partition_date=d,
                tenant_min="tenant_01",
                tenant_max="tenant_20",
                size_mb=15,
                row_count=15_000,
                s3_prefix="prod_orders/data/",
            )
            file_counter += 1
            df2 = DataFile(
                file_id=f"f_{file_counter:03d}",
                partition_date=d,
                tenant_min="tenant_01",
                tenant_max="tenant_20",
                size_mb=15,
                row_count=15_000,
                s3_prefix="prod_orders/data/",
            )
            file_counter += 1
            streaming_manifests.append(
                ManifestEntry(
                    manifest_id=m_id,
                    partition_min=d,
                    partition_max=d,
                    data_files=(df1, df2),
                    manifest_size_kb=8,
                )
            )

    uncompacted = TableState(
        name="uncompacted_streaming",
        description="80 streaming commits: 80 small manifests, 160 small 15MB data files",
        manifest_list=tuple(streaming_manifests),
        has_object_storage_hash=False,
        is_manifest_compacted=False,
        is_data_compacted=False,
    )

    # 2. DATA COMPACTED ONLY:
    # Team ran `CALL system.rewrite_data_files` (bin-packed to 8 large 300MB files, 2 per day).
    # BUT they did NOT run `CALL system.rewrite_manifests`.
    # Iceberg retains individual manifests for rewritten batches if rewrite_manifests was omitted.
    # We still have 80 manifests (76 empty/tombstoned or tracking older appends, 4 with the new files),
    # meaning query planner must still fetch/inspect manifests.
    # To model the real phenomenon faithfully: 80 manifests exist in manifest list,
    # 4 contain the 8 compacted data files, 76 contain 0 data files.
    data_compacted_manifests: List[ManifestEntry] = []
    compact_file_id = 0
    for d_idx, d in enumerate(DATES):
        # 1 manifest with 2 large 300MB files
        df1 = DataFile(
            file_id=f"f_comp_{compact_file_id:02d}",
            partition_date=d,
            tenant_min="tenant_01",
            tenant_max="tenant_20",
            size_mb=300,
            row_count=300_000,
            s3_prefix="prod_orders/data/",
        )
        compact_file_id += 1
        df2 = DataFile(
            file_id=f"f_comp_{compact_file_id:02d}",
            partition_date=d,
            tenant_min="tenant_01",
            tenant_max="tenant_20",
            size_mb=300,
            row_count=300_000,
            s3_prefix="prod_orders/data/",
        )
        compact_file_id += 1
        data_compacted_manifests.append(
            ManifestEntry(
                manifest_id=f"m_active_{d_idx}",
                partition_min=d,
                partition_max=d,
                data_files=(df1, df2),
                manifest_size_kb=8,
            )
        )
        # 19 legacy uncoalesced manifests per date left in manifest list
        for c in range(1, 20):
            data_compacted_manifests.append(
                ManifestEntry(
                    manifest_id=f"m_legacy_{d_idx}_{c:02d}",
                    partition_min=d,
                    partition_max=d,
                    data_files=(),
                    manifest_size_kb=6,
                )
            )

    data_compacted_only = TableState(
        name="data_compacted_only",
        description="Ran rewrite_data_files only: 8 large 300MB files, BUT still 80 uncoalesced manifests",
        manifest_list=tuple(data_compacted_manifests),
        has_object_storage_hash=False,
        is_manifest_compacted=False,
        is_data_compacted=True,
    )

    # 3. FULLY COMPACTED:
    # Team ran BOTH `rewrite_data_files` and `rewrite_manifests`.
    # Manifests are coalesced by partition date into exactly 4 manifests (1 per date).
    # Furthermore, within each partition, data files are clustered/sorted by tenant_id:
    # file 1 has tenant_01 to tenant_10, file 2 has tenant_11 to tenant_20.
    fully_compacted_manifests: List[ManifestEntry] = []
    fc_file_id = 0
    for d_idx, d in enumerate(DATES):
        df1 = DataFile(
            file_id=f"f_opt_{fc_file_id:02d}",
            partition_date=d,
            tenant_min="tenant_01",
            tenant_max="tenant_10",
            size_mb=300,
            row_count=300_000,
            s3_prefix="prod_orders/data/",
        )
        fc_file_id += 1
        df2 = DataFile(
            file_id=f"f_opt_{fc_file_id:02d}",
            partition_date=d,
            tenant_min="tenant_11",
            tenant_max="tenant_20",
            size_mb=300,
            row_count=300_000,
            s3_prefix="prod_orders/data/",
        )
        fc_file_id += 1
        fully_compacted_manifests.append(
            ManifestEntry(
                manifest_id=f"m_compact_{d_idx}",
                partition_min=d,
                partition_max=d,
                data_files=(df1, df2),
                manifest_size_kb=16,
            )
        )

    fully_compacted = TableState(
        name="fully_compacted",
        description="Ran rewrite_data_files AND rewrite_manifests: 4 consolidated manifests + sorted tenant bounds",
        manifest_list=tuple(fully_compacted_manifests),
        has_object_storage_hash=False,
        is_manifest_compacted=True,
        is_data_compacted=True,
    )

    # 4. OPTIMIZED OBJECT STORAGE:
    # Fully compacted + `write.object-storage.enabled = true`.
    # Data files are prefixed with cryptographic hashes (e.g. `9f3c-prod_orders/data/...`).
    # S3 request limits apply per distinct prefix, spreading IO across partitions.
    obj_manifests: List[ManifestEntry] = []
    for m in fully_compacted_manifests:
        hashed_files = []
        for f in m.data_files:
            prefix_hash = f"h{hash(f.file_id) % 9000 + 1000:04x}"
            hashed_files.append(
                DataFile(
                    file_id=f.file_id,
                    partition_date=f.partition_date,
                    tenant_min=f.tenant_min,
                    tenant_max=f.tenant_max,
                    size_mb=f.size_mb,
                    row_count=f.row_count,
                    s3_prefix=f"{prefix_hash}/prod_orders/data/",
                )
            )
        obj_manifests.append(
            ManifestEntry(
                manifest_id=m.manifest_id,
                partition_min=m.partition_min,
                partition_max=m.partition_max,
                data_files=tuple(hashed_files),
                manifest_size_kb=m.manifest_size_kb,
            )
        )

    optimized_object_storage = TableState(
        name="optimized_object_storage",
        description="Fully compacted + write.object-storage.enabled: hash-partitioned S3 prefixes",
        manifest_list=tuple(obj_manifests),
        has_object_storage_hash=True,
        is_manifest_compacted=True,
        is_data_compacted=True,
    )

    return {
        "uncompacted_streaming": uncompacted,
        "data_compacted_only": data_compacted_only,
        "fully_compacted": fully_compacted,
        "optimized_object_storage": optimized_object_storage,
    }


QUERIES: Dict[str, QuerySpec] = {
    "point_lookup": QuerySpec(
        name="point_lookup",
        description="SELECT * WHERE date = '2026-12-24' AND tenant_id = 'tenant_05'",
        filter_dates=("2026-12-24",),
        filter_tenant="tenant_05",
    ),
    "partition_range": QuerySpec(
        name="partition_range",
        description="SELECT * WHERE date BETWEEN '2026-12-23' AND '2026-12-24'",
        filter_dates=("2026-12-23", "2026-12-24"),
        filter_tenant=None,
    ),
    "full_scan": QuerySpec(
        name="full_scan",
        description="SELECT SUM(amount) FROM orders (no filters)",
        filter_dates=None,
        filter_tenant=None,
    ),
}


def simulate_query_planning(
    table: TableState,
    query: QuerySpec,
    concurrency: int = 1,
) -> PlanResult:
    """Simulate two-phase Iceberg query planning and S3 request dynamics."""
    manifests_total = len(table.manifest_list)
    manifests_read = 0
    manifests_skipped = 0

    total_data_files = sum(len(m.data_files) for m in table.manifest_list)
    data_files_read = 0
    bytes_scanned_mb = 0

    # Phase 1: Manifest List Level Pruning (in memory from manifest list avro)
    surviving_manifests: List[ManifestEntry] = []
    for m in table.manifest_list:
        if query.filter_dates is not None:
            # Check partition lower/upper bounds in manifest summary
            # Matches if any filter date falls within [m.partition_min, m.partition_max]
            overlaps = any(
                m.partition_min <= fd <= m.partition_max for fd in query.filter_dates
            )
            if not overlaps:
                manifests_skipped += 1
                continue
        # Survives manifest list pruning -> query engine must issue S3 GET for manifest file
        surviving_manifests.append(m)
        manifests_read += 1

    # S3 GET requests made by Athena / Spark coordinator during planning
    planning_s3_gets = manifests_read

    # Phase 2: Manifest File Level Pruning (inspecting entries inside fetched manifests)
    for m in surviving_manifests:
        for f in m.data_files:
            # Date filter check
            if query.filter_dates is not None and f.partition_date not in query.filter_dates:
                continue
            # Column min/max stats check (tenant_id)
            if query.filter_tenant is not None:
                if not (f.tenant_min <= query.filter_tenant <= f.tenant_max):
                    # Pruned by column bounds without touching Parquet data!
                    continue
            data_files_read += 1
            bytes_scanned_mb += f.size_mb

    data_files_skipped = total_data_files - data_files_read

    manifest_pruning_pct = (
        (manifests_skipped / manifests_total * 100.0) if manifests_total > 0 else 0.0
    )
    file_pruning_pct = (
        (data_files_skipped / total_data_files * 100.0) if total_data_files > 0 else 0.0
    )

    # Latency model:
    # Athena/Spark coordinator fetches manifests in parallel pools (up to 16 threads).
    # Base network RTT per S3 GET batch: ~15ms per wave + 5ms parsing.
    waves = math.ceil(planning_s3_gets / 16) if planning_s3_gets > 0 else 0
    base_planning_ms = 8.0 + (waves * 18.0)

    # Concurrency S3 503 SlowDown model:
    # S3 prefix limit is 5,500 GET requests/second per prefix.
    # In table metadata without hash partitioning, all manifest GETs target `prod_orders/metadata/`.
    total_concurrent_metadata_gets = planning_s3_gets * concurrency
    # If concurrent queries fire thousands of GETs/sec at the single metadata prefix:
    s3_503_throttled = False
    planning_latency_ms = base_planning_ms

    if total_concurrent_metadata_gets > 350 and not table.has_object_storage_hash:
        # S3 starts returning 503 SlowDown, forcing exponential backoff
        s3_503_throttled = True
        # Exponential backoff penalty (1.5s to 8s)
        planning_latency_ms += 1500.0 * (total_concurrent_metadata_gets / 350)
    elif concurrency > 1:
        # Normal queuing overhead under non-throttled concurrency
        planning_latency_ms += concurrency * 1.5

    return PlanResult(
        scenario_name=table.name,
        query_name=query.name,
        manifests_total=manifests_total,
        manifests_read=manifests_read,
        manifest_pruning_pct=manifest_pruning_pct,
        data_files_total=total_data_files,
        data_files_read=data_files_read,
        file_pruning_pct=file_pruning_pct,
        planning_s3_gets=planning_s3_gets,
        planning_latency_ms=round(planning_latency_ms, 1),
        s3_503_throttled=s3_503_throttled,
        bytes_scanned_mb=bytes_scanned_mb,
        concurrency_tested=concurrency,
    )


def run_all_assertions() -> None:
    """Verify core Staff-level invariants across tables and workloads."""
    tables = build_table_states()

    # --- Assertion Set 1: The "rewrite_data_files only" trap ---
    # In point lookup, data_compacted_only still reads 20 manifests because manifests were not coalesced!
    res_uncompacted = simulate_query_planning(tables["uncompacted_streaming"], QUERIES["point_lookup"], concurrency=1)
    res_data_only = simulate_query_planning(tables["data_compacted_only"], QUERIES["point_lookup"], concurrency=1)
    res_fully_compact = simulate_query_planning(tables["fully_compacted"], QUERIES["point_lookup"], concurrency=1)

    assert res_uncompacted.manifests_total == 80
    assert res_uncompacted.manifests_read == 20  # 20 manifests for 2026-12-24
    assert res_uncompacted.data_files_read == 40  # All 40 files in 2026-12-24 read because tenant was unclustered

    # Proof that compacting only data files leaves manifest GETs identical (20 manifests read)
    assert res_data_only.manifests_read == 20
    assert res_data_only.planning_s3_gets == 20
    assert res_data_only.data_files_read == 2  # Only 2 data files exist for that date

    # Proof that fully compacted drops manifest reads to exactly 1 (>95% manifest pruning)
    assert res_fully_compact.manifests_total == 4
    assert res_fully_compact.manifests_read == 1
    assert res_fully_compact.planning_s3_gets == 1
    # Inside the 1 manifest, tenant_05 only matches file 1 (tenant_01..10), file 2 (tenant_11..20) is pruned!
    assert res_fully_compact.data_files_read == 1
    assert res_fully_compact.bytes_scanned_mb == 300

    # --- Assertion Set 2: S3 503 SlowDown Under Concurrency ---
    # With 20 concurrent queries on uncompacted table: 20 * 20 = 400 GETs at metadata prefix -> Throttled!
    res_conc_uncomp = simulate_query_planning(tables["uncompacted_streaming"], QUERIES["point_lookup"], concurrency=20)
    assert res_conc_uncomp.s3_503_throttled is True
    assert res_conc_uncomp.planning_latency_ms > 1000.0

    # Fully compacted under same 20 concurrent queries: 20 * 1 = 20 GETs -> Clean & Fast (<50ms)
    res_conc_compact = simulate_query_planning(tables["fully_compacted"], QUERIES["point_lookup"], concurrency=20)
    assert res_conc_compact.s3_503_throttled is False
    assert res_conc_compact.planning_latency_ms < 100.0

    # --- Assertion Set 3: Range Scan & Full Scan ---
    res_range_compact = simulate_query_planning(tables["fully_compacted"], QUERIES["partition_range"], concurrency=1)
    assert res_range_compact.manifests_read == 2
    assert res_range_compact.manifest_pruning_pct == 50.0
    assert res_range_compact.data_files_read == 4

    res_full_compact = simulate_query_planning(tables["fully_compacted"], QUERIES["full_scan"], concurrency=1)
    assert res_full_compact.manifests_read == 4
    assert res_full_compact.manifest_pruning_pct == 0.0
    assert res_full_compact.data_files_read == 8
    assert res_full_compact.bytes_scanned_mb == 2400

    print("All Day 2 Iceberg metadata planning & S3 throttling simulation assertions passed successfully.")


def print_simulation_report() -> None:
    tables = build_table_states()
    print("=== Day 2: Apache Iceberg Metadata Internals & S3 Read Amplification ===\n")

    for q_key, query in QUERIES.items():
        print(f"--- Query: {query.description} ---")
        for t_key in ["uncompacted_streaming", "data_compacted_only", "fully_compacted"]:
            table = tables[t_key]
            res1 = simulate_query_planning(table, query, concurrency=1)
            res20 = simulate_query_planning(table, query, concurrency=20)
            print(
                f"  [{table.name:<24}] "
                f"Manifests: {res1.manifests_read:2d}/{res1.manifests_total:2d} ({res1.manifest_pruning_pct:4.1f}% pruned) | "
                f"Files Read: {res1.data_files_read:2d} ({res1.bytes_scanned_mb:4d} MB) | "
                f"Planning: {res1.planning_latency_ms:5.1f}ms (c=1) -> "
                f"{res20.planning_latency_ms:6.1f}ms (c=20, 503={res20.s3_503_throttled})"
            )
        print()


if __name__ == "__main__":
    run_all_assertions()
    print_simulation_report()
