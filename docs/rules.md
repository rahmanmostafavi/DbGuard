# SQL Server audit rules

DbGuard reports observations; it does not change database configuration or objects.

| Rule | Check | Default severity |
|---|---|---|
| SQL001 | User table without a primary key | High |
| SQL002 | Disabled non-heap index | Medium |
| SQL003 | Disabled foreign key | High |
| SQL004 | Enabled but untrusted foreign key | Medium |
| SQL005 | Exact duplicate index definitions | Medium |
| SQL006 | TRUSTWORTHY database option enabled | High |
| SQL007 | Cross-database ownership chaining enabled | High |
| SQL008 | AUTO_CLOSE enabled | Low |
| SQL009 | PAGE_VERIFY is not CHECKSUM | Medium |

## Interpretation notes

- A table without a primary key is a design warning, not proof of corruption.
- An untrusted foreign key has not been fully validated by SQL Server; existing rows may violate the relationship.
- SQL005 detects exact duplicates only. It does not infer whether overlapping or prefix indexes are redundant. Unique and non-unique definitions remain separate; filter definitions are part of the comparison.
- Security and database-option findings are context-dependent. Review application requirements before changing settings.
- No remediation is automatic.

## Data access and permissions

The rules query SQL Server catalog views using SELECT statements. Visibility depends on the connecting principal's metadata permissions and SQL Server metadata-visibility rules. Grant only the minimum permissions required by the target environment; do not grant broad server roles solely to make every check return data.

The audit currently does not inspect server logins, role membership, SQL Agent, encryption keys, or runtime performance DMVs.
