"""Schema-level SQL Server audit checks."""
from collections import defaultdict

from dbguard.core.models import Finding, Severity
from dbguard.database import sqlserver


def check_tables_without_primary_key() -> list[Finding]:
    return [
        Finding(
            "SQL001", "Table without primary key",
            f"User table {name} does not have a primary key.", Severity.HIGH,
            object_name=name,
            recommendation=(
                "Review whether the table needs a stable unique identifier. "
                "Add a primary key only after validating existing data and dependencies."
            ),
        )
        for name in sqlserver.fetch_tables_without_primary_key()
    ]


def check_disabled_indexes() -> list[Finding]:
    return [
        Finding(
            "SQL002", "Disabled index",
            f"Index [{schema}].[{table}].[{index}] is disabled.", Severity.MEDIUM,
            object_name=f"[{schema}].[{table}].[{index}]",
            recommendation="Assess workload impact and rebuild only after review.",
        )
        for schema, table, index in sqlserver.fetch_disabled_indexes()
    ]


def check_foreign_keys() -> list[Finding]:
    findings: list[Finding] = []
    for schema, table, name, disabled, untrusted in sqlserver.fetch_foreign_keys():
        obj = f"[{schema}].[{table}].[{name}]"
        if disabled:
            findings.append(Finding(
                "SQL003", "Disabled foreign key",
                f"Foreign key {obj} is disabled.", Severity.HIGH, obj,
                "Review the reason and validate existing data before enabling and checking it.",
                {"is_disabled": True, "is_not_trusted": untrusted},
            ))
        elif untrusted:
            findings.append(Finding(
                "SQL004", "Untrusted foreign key",
                f"Foreign key {obj} is enabled but SQL Server does not trust it.",
                Severity.MEDIUM, obj,
                "Validate existing rows and consider re-enabling the constraint WITH CHECK.",
                {"is_disabled": False, "is_not_trusted": True},
            ))
    return findings


def check_duplicate_indexes() -> list[Finding]:
    """Find exact duplicate definitions, not merely overlapping indexes."""
    definitions: dict[tuple, dict[str, list[tuple]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for row in sqlserver.fetch_index_definitions():
        (
            schema, table, index, unique, index_type, filter_def,
            ordinal, column, included, descending,
        ) = row
        definitions[(schema, table, unique, index_type, filter_def)][index].append(
            (ordinal, column, included, descending)
        )

    findings: list[Finding] = []
    for (schema, table, unique, index_type, filter_def), indexes in definitions.items():
        signatures: dict[tuple, list[str]] = defaultdict(list)
        for index, columns in indexes.items():
            keys = tuple(sorted(
                ((ordinal, column, descending)
                 for ordinal, column, included, descending in columns if not included),
                key=lambda item: item[0],
            ))
            includes = tuple(sorted(
                column for _, column, included, _ in columns if included
            ))
            signatures[(keys, includes)].append(index)

        for names in signatures.values():
            if len(names) < 2:
                continue
            names.sort()
            findings.append(Finding(
                "SQL005", "Duplicate index definitions",
                f"Indexes {', '.join(names)} on [{schema}].[{table}] have identical "
                "key/include columns and filter definitions.",
                Severity.MEDIUM, f"[{schema}].[{table}]",
                "Review index usage and constraints; remove an index only after "
                "confirming dependencies and workload impact.",
                {"indexes": ", ".join(names), "unique": unique,
                 "index_type": index_type, "filter": filter_def},
            ))
    return findings
