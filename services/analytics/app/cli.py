from __future__ import annotations

import json
import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from app.reconciliation.parsing import parse_serial_text

app = typer.Typer(help="CarbonLedger evidence and dataset tools.", no_args_is_help=True)
serial_app = typer.Typer(help="Inspect exact integer serial intervals.", no_args_is_help=True)
app.add_typer(serial_app, name="serial")


@serial_app.command("parse")
def serial_parse(
    namespace: str = typer.Option(..., help="Complete namespace, for example registry:project:vintage:unit."),
    input_text: str | None = typer.Option(None, "--input", help="Text or @path to a file; omit to read stdin."),
    human: bool = typer.Option(False, "--human", help="Print a readable table instead of JSON."),
) -> None:
    """Parse the explicit generic integer-range grammar; no registry format is inferred."""
    try:
        if input_text is None:
            text = sys.stdin.read()
        elif input_text.startswith("@"):
            text = Path(input_text[1:]).read_text(encoding="utf-8")
        else:
            text = input_text
        result = parse_serial_text(namespace, text)
    except (OSError, ValueError) as exc:
        typer.echo(f"serial parse failed: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    payload = result.model_dump(mode="json")
    if not human:
        typer.echo(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
        return
    console = Console()
    table = Table(title=f"Parsed intervals · {result.parser}")
    table.add_column("Namespace")
    table.add_column("Start", justify="right")
    table.add_column("End", justify="right")
    table.add_column("Credits", justify="right")
    for interval in result.intervals:
        table.add_row(interval.namespace, interval.start, interval.end, interval.quantity)
    console.print(table)
    console.print(f"Unique union quantity: {result.total_quantity}")
    console.print("Registry-specific format validated: no")
    console.print("Published retirement evidence checked: no")


if __name__ == "__main__":
    app()
