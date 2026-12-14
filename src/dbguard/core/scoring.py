"""Transparent severity-weighted health scoring."""

from collections.abc import Iterable

from dbguard.core.models import Finding, Severity

PENALTIES: dict[Severity, int] = {
    Severity.CRITICAL: 25,
    Severity.HIGH: 12,
    Severity.MEDIUM: 6,
    Severity.LOW: 2,
    Severity.INFO: 0,
}


def calculate_health_score(findings: Iterable[Finding]) -> int:
    """Return a score from 0 to 100; repeated findings accumulate."""
    penalty = sum(PENALTIES[finding.severity] for finding in findings)
    return max(0, min(100, 100 - penalty))
