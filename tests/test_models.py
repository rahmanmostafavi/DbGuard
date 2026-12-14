from dbguard.core.models import AuditReport, Finding, Severity


def test_report_completion_sets_timestamp_and_score() -> None:
    report = AuditReport("server", "database")
    report.findings.append(
        Finding("SQL001", "Missing PK", "A table has no primary key.", Severity.HIGH)
    )

    report.complete()

    assert report.completed_at is not None
    assert report.health_score == 88
