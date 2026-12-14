# Architecture

DbGuard is organized around a database-independent audit model.

- database/ contains SQL Server connectivity and read-only metadata queries.
- checks/ contains independently testable audit rules.
- core/ defines findings, reports, scoring, and orchestration.
- cli.py is an interface adapter; it does not contain audit rules.
- gui/ will provide the Windows desktop interface in a later milestone.
- reports/ will provide JSON and HTML serialization.

## Safety boundaries

1. Audit queries are explicitly read-only SELECT statements against SQL Server metadata.
2. Credentials are provided through the DBGUARD_SQLSERVER_CONNECTION_STRING environment variable.
3. Routine audits should use a dedicated least-privilege SQL login.
4. The application must never log connection strings or passwords.
5. Findings are advisory; DbGuard does not automatically remediate database objects.

## Initial rules

- SQL001: user tables without a primary key.
- SQL002: disabled non-heap indexes.

Rules should be deterministic, documented, and covered by unit tests. Performance or security checks must be added only when their data source and required SQL Server permissions are clearly documented.
