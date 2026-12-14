"""Orchestrates read-only checks and creates an audit report."""
from dbguard.checks.schema import (
    check_disabled_indexes,
    check_duplicate_indexes,
    check_foreign_keys,
    check_tables_without_primary_key,
)
from dbguard.checks.security import check_database_options
from dbguard.core.models import AuditReport


def run_audit(server_name: str, database_name: str) -> AuditReport:
    report = AuditReport(server_name=server_name, database_name=database_name)
    checks = (
        check_tables_without_primary_key,
        check_disabled_indexes,
        check_foreign_keys,
        check_duplicate_indexes,
        check_database_options,
    )
    for check in checks:
        report.findings.extend(check())
    report.complete()
    return report
