# DbGuard

**A read-only database health auditor for Microsoft SQL Server.**

DbGuard inspects database metadata, identifies structural risks, and produces actionable health reports for database developers, administrators, and software teams.

> Safety first: audit rules are read-only. Use a dedicated SQL Server login with only the permissions required by your environment.

## Planned features
- SQL Server metadata discovery
- Tables without primary keys
- Disabled and suspicious indexes
- Extensible audit rules and severity-based scoring
- JSON and HTML reports
- CLI and Windows desktop application
- Automated tests and Windows builds

## Status
Early development. Initial architecture and read-only audit foundation.

## Requirements
- Python 3.12+
- Microsoft SQL Server
- Microsoft ODBC Driver for SQL Server
- uv

## Setup
    uv sync

Set DBGUARD_SQLSERVER_CONNECTION_STRING in your environment. Example for PowerShell:

    $env:DBGUARD_SQLSERVER_CONNECTION_STRING = "DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost;DATABASE=YourDatabase;Trusted_Connection=yes;TrustServerCertificate=yes"

Run an audit:

    uv run dbguard audit

Run tests:

    uv run pytest

## Safety model
- Audit rules use metadata/read queries only.
- DbGuard does not create, alter, or delete database objects.
- Use a dedicated least-privilege account.
- Credentials must never be written to logs or reports.

## License
MIT. See LICENSE.
