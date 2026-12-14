"""Command-line entry point."""

import typer
from rich.console import Console
from rich.table import Table

from dbguard.core.auditor import run_audit
from dbguard.database.sqlserver import fetch_server_and_database

app = typer.Typer(help="Read-only SQL Server database health auditor.")
console = Console()


@app.command()
def audit() -> None:
    """Run the configured SQL Server audit."""
    try:
        server_name, database_name = fetch_server_and_database()
        report = run_audit(server_name, database_name)
    except Exception as exc:
        console.print(f"[bold red]Audit failed:[/bold red] {exc}")
        raise typer.Exit(code=1) from exc

    table = Table(title=f"DbGuard — {report.database_name}")
    table.add_column("Severity")
    table.add_column("Rule")
    table.add_column("Object")
    table.add_column("Finding")
    for finding in report.findings:
        table.add_row(
            finding.severity.value.upper(),
            finding.rule_id,
            finding.object_name or "-",
            finding.title,
        )
    console.print(table)
    console.print(f"Health score: [bold]{report.health_score}/100[/bold]")


if __name__ == "__main__":
    app()
