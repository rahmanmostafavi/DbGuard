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

## Interfaces and reports

CLI audit:

    uv run dbguard audit

Export reports:

    uv run dbguard audit --json reports/audit.json --html reports/audit.html

Windows desktop app (requires the desktop extra):

    uv sync --extra desktop --extra dev
    uv run dbguard-gui

The desktop app accepts a SQL Server connection string for the current audit only. It does not save credentials in application settings or reports.

## Windows executable

The GitHub Actions workflow named **Build Windows Desktop** builds a Windows desktop application on pushes to main, tags beginning with v, or manual dispatch. Download the DbGuard-Windows artifact from the workflow run. The build is a folder-based PyInstaller distribution; run DbGuard.exe from the extracted folder.

## Requirements

- Python 3.12+
- Microsoft SQL Server
- Microsoft ODBC Driver for SQL Server
- uv

## Setup

    uv sync --extra dev

Set DBGUARD_SQLSERVER_CONNECTION_STRING in your environment for CLI use. PowerShell example:

    $env:DBGUARD_SQLSERVER_CONNECTION_STRING = "DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost;DATABASE=YourDatabase;Trusted_Connection=yes;TrustServerCertificate=yes"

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
