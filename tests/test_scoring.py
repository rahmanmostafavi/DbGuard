from dbguard.core.models import Finding, Severity
from dbguard.core.scoring import calculate_health_score


def finding(severity: Severity) -> Finding:
    return Finding("TEST", "Test", "Test finding", severity)


def test_empty_findings_have_perfect_score() -> None:
    assert calculate_health_score([]) == 100


def test_severity_penalties_accumulate() -> None:
    findings = [finding(Severity.HIGH), finding(Severity.MEDIUM), finding(Severity.INFO)]
    assert calculate_health_score(findings) == 82


def test_score_never_drops_below_zero() -> None:
    findings = [finding(Severity.CRITICAL) for _ in range(10)]
    assert calculate_health_score(findings) == 0
