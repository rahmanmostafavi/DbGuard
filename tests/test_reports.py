import json
from datetime import UTC, datetime
from pathlib import Path

from dbguard.core.models import AuditReport, Finding, Severity
from dbguard.reports.export import write_html_report, write_json_report


def make_report() -> AuditReport:
    report = AuditReport("sql01", "Sales")
    report.findings.append(Finding(
        "SQL001", "Missing primary key", "A table has no PK.",
        Severity.HIGH, "[dbo].[Orders]", "Review the table design.",
    ))
    report.completed_at = datetime.now(UTC)
    report.health_score = 88
    return report


def test_json_export_is_machine_readable(tmp_path: Path) -> None:
    target = write_json_report(make_report(), tmp_path / "out" / "report.json")
    data = json.loads(target.read_text(encoding="utf-8"))
    assert data["database_name"] == "Sales"
    assert data["findings"][0]["severity"] == "high"


def test_html_export_escapes_untrusted_metadata(tmp_path: Path) -> None:
    report = make_report()
    report.database_name = "<script>alert(1)</script>"
    target = write_html_report(report, tmp_path / "report.html")
    content = target.read_text(encoding="utf-8")
    assert "<script>" not in content
    assert "&lt;script&gt;" in content
    assert "88/100" in content
