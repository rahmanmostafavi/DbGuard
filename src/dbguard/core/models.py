"""Typed models shared by database checks, CLI, and reports."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum


class Severity(StrEnum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass(frozen=True, slots=True)
class Finding:
    rule_id: str
    title: str
    description: str
    severity: Severity
    object_name: str | None = None
    recommendation: str | None = None
    evidence: dict[str, str | int | float | bool | None] = field(default_factory=dict)


@dataclass(slots=True)
class AuditReport:
    server_name: str
    database_name: str
    findings: list[Finding] = field(default_factory=list)
    started_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    completed_at: datetime | None = None
    health_score: int = 100

    def complete(self) -> None:
        """Mark the audit complete and calculate its health score."""
        from dbguard.core.scoring import calculate_health_score

        self.completed_at = datetime.now(UTC)
        self.health_score = calculate_health_score(self.findings)
