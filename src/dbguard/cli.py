"""Command-line entry point."""
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from dbguard.core.auditor import run_audit
from dbguard.database.sqlserver import fetch_server_and_database
from dbguard.reports.export import write_html_report, write_json_report

app = typer.Typer(help="Read-only SQL Server database health auditor.")
console = Console()
JSON_OPTION = typer.Option(None, "--json", help="Write a JSON report to this path.")
HTML_OPTION = typer.Option(None, "--html", help="Write a standalone HTML report to this path.")


@app.command()
def audit(
    json_out: Path | None = JSON_OPTION,
    html_out: Path | None = HTML_OPTION,
) -> None:
    """Run the configured SQL Server audit."""
    try:
        server_name, database_name = fetch_server_and_database()
        report = run_audit(server_name, database_name)
        if json_out:
            write_json_report(report, json_out)
        if html_out:
            write_html_report(report, html_out)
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
    if json_out:
        console.print(f"JSON report: {json_out}")
    if html_out:
        console.print(f"HTML report: {html_out}")


if __name__ == "__main__":
    app()
