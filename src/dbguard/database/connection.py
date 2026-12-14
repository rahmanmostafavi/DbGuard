"""SQL Server connection factory.

The connection string is read only from the environment so secrets are not
stored in source code, command history, reports, or application settings.
"""

import os
from collections.abc import Iterator
from contextlib import contextmanager

ENV_CONNECTION_STRING = "DBGUARD_SQLSERVER_CONNECTION_STRING"


def get_connection_string() -> str:
    value = os.getenv(ENV_CONNECTION_STRING, "").strip()
    if not value:
        raise RuntimeError(
            f"Set the {ENV_CONNECTION_STRING} environment variable before running an audit."
        )
    return value


@contextmanager
def open_connection() -> Iterator[object]:
    """Open a pyodbc connection. Import lazily to keep core tests driver-independent."""
    try:
        import pyodbc
    except ImportError as exc:
        raise RuntimeError(
            "pyodbc is required. Install project dependencies with uv sync."
        ) from exc

    connection = pyodbc.connect(get_connection_string(), timeout=10)
    try:
        yield connection
    finally:
        connection.close()
