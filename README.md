# DbGuard

**A read-only database health auditor for Microsoft SQL Server.**

DbGuard inspects database metadata, identifies structural and configuration risks, and produces actionable findings for database developers and administrators.

> Safety first: audit rules use read-only queries. Use a dedicated SQL Server login with only the permissions required in your environment. DbGuard does not enforce read-only permissions; SQL Server permissions remain the security boundary.

## Current audit rules

- Tables without primary keys
- Disabled indexes
- Disabled and untrusted foreign keys
- Exact duplicate index definitions
- Selected database options: TRUSTWORTHY, cross-database ownership chaining, AUTO_CLOSE, and PAGE_VERIFY

See [docs/rules.md](docs/rules.md) for rule IDs, severity, interpretation, and permissions notes.

## Planned product milestones

- [x] SQL Server metadata audit foundation
- [x] Structural and database-option checks
- [ ] JSON and HTML reports
- [ ] Windows desktop application
- [ ] Windows executable packaging

## Requirements

- Python 3.12+
- Microsoft SQL Server
- Microsoft ODBC Driver for SQL Server
- uv

## Setup

    uv sync --extra dev

Set DBGUARD_SQLSERVER_CONNECTION_STRING in your environment. PowerShell example:

    $env:DBGUARD_SQLSERVER_CONNECTION_STRING = "DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost;DATABASE=YourDatabase;Trusted_Connection=yes;TrustServerCertificate=yes"

Run an audit:

    uv run dbguard audit

Run tests:

    uv run pytest

## Safety model

- Audit queries are SELECT statements against SQL Server metadata.
- DbGuard does not create, alter, or delete database objects.
- Use a dedicated least-privilege account.
- Credentials must never be written to logs or reports.
- Findings are advisory; remediation is always an administrator decision.

## License

MIT. See LICENSE.
