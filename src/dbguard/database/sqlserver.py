"""Read-only SQL Server metadata queries."""

from dbguard.database.connection import open_connection


def fetch_server_and_database() -> tuple[str, str]:
    """Return the connected server and database names."""
    with open_connection() as connection:
        cursor = connection.cursor()
        try:
            row = cursor.execute(
                "SELECT CONVERT(nvarchar(128), SERVERPROPERTY('ServerName')), DB_NAME()"
            ).fetchone()
            if row is None:
                raise RuntimeError("SQL Server did not return server/database metadata.")
            return str(row[0]), str(row[1])
        finally:
            cursor.close()


def fetch_tables_without_primary_key() -> list[str]:
    """List user tables that have no primary key."""
    query = """
        SELECT QUOTENAME(s.name) + N'.' + QUOTENAME(t.name)
        FROM sys.tables AS t
        INNER JOIN sys.schemas AS s ON s.schema_id = t.schema_id
        WHERE t.is_ms_shipped = 0
          AND NOT EXISTS (
              SELECT 1
              FROM sys.indexes AS i
              WHERE i.object_id = t.object_id
                AND i.is_primary_key = 1
          )
        ORDER BY s.name, t.name;
    """
    with open_connection() as connection:
        cursor = connection.cursor()
        try:
            return [str(row[0]) for row in cursor.execute(query).fetchall()]
        finally:
            cursor.close()


def fetch_disabled_indexes() -> list[tuple[str, str, str]]:
    """List disabled indexes on user tables."""
    query = """
        SELECT s.name, t.name, i.name
        FROM sys.indexes AS i
        INNER JOIN sys.tables AS t ON t.object_id = i.object_id
        INNER JOIN sys.schemas AS s ON s.schema_id = t.schema_id
        WHERE t.is_ms_shipped = 0
          AND i.index_id > 0
          AND i.is_disabled = 1
        ORDER BY s.name, t.name, i.name;
    """
    with open_connection() as connection:
        cursor = connection.cursor()
        try:
            return [
                (str(row[0]), str(row[1]), str(row[2]))
                for row in cursor.execute(query).fetchall()
            ]
        finally:
            cursor.close()
