"""Read-only SQL Server metadata queries."""
from dbguard.database.connection import open_connection


def _fetch_all(query: str) -> list[tuple]:
    with open_connection() as connection:
        cursor = connection.cursor()
        try:
            return list(cursor.execute(query).fetchall())
        finally:
            cursor.close()


def fetch_server_and_database() -> tuple[str, str]:
    query = "SELECT CONVERT(nvarchar(128), SERVERPROPERTY('ServerName')), DB_NAME()"
    rows = _fetch_all(query)
    if not rows:
        raise RuntimeError("SQL Server did not return server/database metadata.")
    return str(rows[0][0]), str(rows[0][1])


def fetch_tables_without_primary_key() -> list[str]:
    query = """
        SELECT QUOTENAME(s.name) + N'.' + QUOTENAME(t.name)
        FROM sys.tables AS t
        INNER JOIN sys.schemas AS s ON s.schema_id = t.schema_id
        WHERE t.is_ms_shipped = 0
          AND NOT EXISTS (
              SELECT 1 FROM sys.indexes AS i
              WHERE i.object_id = t.object_id AND i.is_primary_key = 1
          )
        ORDER BY s.name, t.name;
    """
    return [str(row[0]) for row in _fetch_all(query)]


def fetch_disabled_indexes() -> list[tuple[str, str, str]]:
    query = """
        SELECT s.name, t.name, i.name
        FROM sys.indexes AS i
        INNER JOIN sys.tables AS t ON t.object_id = i.object_id
        INNER JOIN sys.schemas AS s ON s.schema_id = t.schema_id
        WHERE t.is_ms_shipped = 0 AND i.index_id > 0 AND i.is_disabled = 1
        ORDER BY s.name, t.name, i.name;
    """
    return [(str(r[0]), str(r[1]), str(r[2])) for r in _fetch_all(query)]


def fetch_foreign_keys() -> list[tuple[str, str, str, bool, bool]]:
    query = """
        SELECT s.name, t.name, fk.name, fk.is_disabled, fk.is_not_trusted
        FROM sys.foreign_keys AS fk
        INNER JOIN sys.tables AS t ON t.object_id = fk.parent_object_id
        INNER JOIN sys.schemas AS s ON s.schema_id = t.schema_id
        WHERE t.is_ms_shipped = 0
        ORDER BY s.name, t.name, fk.name;
    """
    return [(str(r[0]), str(r[1]), str(r[2]), bool(r[3]), bool(r[4]))
            for r in _fetch_all(query)]


def fetch_index_definitions() -> list[tuple]:
    """Return index columns used to identify structurally identical indexes."""
    query = """
        SELECT s.name, t.name, i.name, i.is_unique, i.type, i.filter_definition,
               ic.key_ordinal, c.name, ic.is_included_column, ic.is_descending_key
        FROM sys.indexes AS i
        INNER JOIN sys.tables AS t ON t.object_id = i.object_id
        INNER JOIN sys.schemas AS s ON s.schema_id = t.schema_id
        INNER JOIN sys.index_columns AS ic
          ON ic.object_id = i.object_id AND ic.index_id = i.index_id
        INNER JOIN sys.columns AS c
          ON c.object_id = ic.object_id AND c.column_id = ic.column_id
        WHERE t.is_ms_shipped = 0 AND i.index_id > 0
          AND i.is_disabled = 0 AND i.is_hypothetical = 0 AND i.type IN (1, 2)
        ORDER BY s.name, t.name, i.name, ic.key_ordinal, ic.index_column_id;
    """
    return [
        (str(r[0]), str(r[1]), str(r[2]), bool(r[3]), int(r[4]),
         str(r[5]) if r[5] is not None else None, int(r[6]),
         str(r[7]), bool(r[8]), bool(r[9]))
        for r in _fetch_all(query)
    ]


def fetch_database_options() -> dict[str, str | bool]:
    query = """
        SELECT is_trustworthy_on, is_db_chaining_on, is_auto_close_on,
               page_verify_option_desc
        FROM sys.databases WHERE database_id = DB_ID();
    """
    rows = _fetch_all(query)
    if not rows:
        raise RuntimeError("SQL Server did not return database options.")
    row = rows[0]
    return {
        "trustworthy_on": bool(row[0]),
        "db_chaining_on": bool(row[1]),
        "auto_close_on": bool(row[2]),
        "page_verify": str(row[3]),
    }
