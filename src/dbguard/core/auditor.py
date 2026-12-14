"""Orchestrates read-only checks and creates an audit report."""

from dbguard.checks.schema import check_disabled_indexes, check_tables_without_primary_key
from dbguard.core.models import AuditReport


def run_audit(server_name: str, database_name: str) -> AuditReport:
    report = AuditReport(server_name=server_name, database_name=database_name)
    report.findings.extend(check_tables_without_primary_key())
    report.findings.extend(check_disabled_indexes())
    report.complete()
    return report
