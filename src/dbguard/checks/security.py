"""Database-level security and operational configuration checks."""
from dbguard.core.models import Finding, Severity
from dbguard.database import sqlserver


def check_database_options() -> list[Finding]:
    options = sqlserver.fetch_database_options()
    findings: list[Finding] = []
    checks = [
        ("SQL006", "TRUSTWORTHY database option is ON", "trustworthy_on",
         Severity.HIGH,
         "Turn TRUSTWORTHY OFF unless a documented, reviewed feature requires it."),
        ("SQL007", "Cross-database ownership chaining is ON", "db_chaining_on",
         Severity.HIGH,
         "Disable DB_CHAINING unless cross-database ownership chaining is required."),
        ("SQL008", "AUTO_CLOSE is ON", "auto_close_on", Severity.LOW,
         "Consider disabling AUTO_CLOSE for routinely accessed databases."),
    ]
    for rule_id, title, key, severity, recommendation in checks:
        if options[key]:
            findings.append(Finding(
                rule_id, title, f"Database option {key} is enabled.",
                severity, recommendation=recommendation, evidence={key: True},
            ))
    page_verify = str(options["page_verify"]).upper()
    if page_verify != "CHECKSUM":
        findings.append(Finding(
            "SQL009", "PAGE_VERIFY is not CHECKSUM",
            f"PAGE_VERIFY is configured as {page_verify}.", Severity.MEDIUM,
            recommendation=(
                "Use PAGE_VERIFY CHECKSUM unless a documented compatibility reason prevents it."
            ),
            evidence={"page_verify": page_verify},
        ))
    return findings
