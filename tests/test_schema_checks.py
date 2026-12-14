from unittest.mock import patch

from dbguard.checks.schema import check_duplicate_indexes, check_foreign_keys
from dbguard.core.models import Severity


@patch("dbguard.checks.schema.sqlserver.fetch_foreign_keys")
def test_foreign_key_checks_report_disabled_and_untrusted(mock_fetch) -> None:
    mock_fetch.return_value = [
        ("dbo", "Orders", "FK_disabled", True, False),
        ("dbo", "Items", "FK_untrusted", False, True),
        ("dbo", "Users", "FK_ok", False, False),
    ]
    findings = check_foreign_keys()
    assert [item.rule_id for item in findings] == ["SQL003", "SQL004"]
    assert findings[0].severity == Severity.HIGH
    assert findings[1].severity == Severity.MEDIUM


@patch("dbguard.checks.schema.sqlserver.fetch_index_definitions")
def test_duplicate_indexes_requires_identical_definition(mock_fetch) -> None:
    mock_fetch.return_value = [
        ("dbo", "Orders", "IX_A", False, 2, None, 1, "OrderId", False, False),
        ("dbo", "Orders", "IX_B", False, 2, None, 1, "OrderId", False, False),
        ("dbo", "Orders", "IX_C", False, 2, None, 1, "CustomerId", False, False),
    ]
    findings = check_duplicate_indexes()
    assert len(findings) == 1
    assert findings[0].rule_id == "SQL005"
    assert "IX_A, IX_B" in findings[0].description


@patch("dbguard.checks.schema.sqlserver.fetch_index_definitions")
def test_included_columns_are_part_of_duplicate_signature(mock_fetch) -> None:
    mock_fetch.return_value = [
        ("dbo", "T", "IX_A", False, 2, None, 1, "A", False, False),
        ("dbo", "T", "IX_A", False, 2, None, 0, "C", True, False),
        ("dbo", "T", "IX_B", False, 2, None, 1, "A", False, False),
        ("dbo", "T", "IX_B", False, 2, None, 0, "D", True, False),
    ]
    assert check_duplicate_indexes() == []
