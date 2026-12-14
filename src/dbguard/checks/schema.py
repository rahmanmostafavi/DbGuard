"""Schema-level SQL Server audit checks."""

from dbguard.core.models import Finding, Severity
from dbguard.database import sqlserver


def check_tables_without_primary_key() -> list[Finding]:
    return [
        Finding(
            rule_id="SQL001",
            title="Table without primary key",
            description=f"User table {table_name} does not have a primary key.",
            severity=Severity.HIGH,
            object_name=table_name,
            recommendation=(
                "Review whether the table needs a stable unique identifier. "
                "Add a primary key only after validating existing data and "
                "application dependencies."
            ),
        )
        for table_name in sqlserver.fetch_tables_without_primary_key()
    ]


def check_disabled_indexes() -> list[Finding]:
    findings: list[Finding] = []
    for schema_name, table_name, index_name in sqlserver.fetch_disabled_indexes():
        object_name = f"[{schema_name}].[{table_name}].[{index_name}]"
        findings.append(
            Finding(
                rule_id="SQL002",
                title="Disabled index",
                description=f"Index {object_name} is disabled.",
                severity=Severity.MEDIUM,
                object_name=object_name,
                recommendation=(
                    "Check why the index was disabled and assess workload impact "
                    "before rebuilding it."
                ),
            )
        )
    return findings
