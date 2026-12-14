from unittest.mock import patch

from dbguard.checks.security import check_database_options


@patch("dbguard.checks.security.sqlserver.fetch_database_options")
def test_database_option_findings(mock_fetch) -> None:
    mock_fetch.return_value = {
        "trustworthy_on": True,
        "db_chaining_on": True,
        "auto_close_on": False,
        "page_verify": "TORN_PAGE_DETECTION",
    }
    findings = check_database_options()
    assert {item.rule_id for item in findings} == {"SQL006", "SQL007", "SQL009"}
