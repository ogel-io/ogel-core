"""CLI entry point for ogel-core."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from ogel import __version__
from ogel.config import set_config_dir
from ogel.engine.pipeline import run_pipeline
from ogel.errors import OgelError

app = typer.Typer(
    name="ogel",
    help="Organized Generic Exchange Loader - Transform messy data to structured DuckDB",
)


@app.command()
def load(
    config: Annotated[str, typer.Option("--config", "-c", help="Config file path")],
    input: Annotated[
        Path, typer.Option("--input", "-i", help="Input CSV file path")
    ] = None,
    db: Annotated[
        Path, typer.Option("--db", "-d", help="Output DuckDB file path")
    ] = None,
    config_dir: Annotated[
        Path | None,
        typer.Option("--config-dir", help="Directory to search for configs"),
    ] = None,
    verbose: Annotated[
        bool, typer.Option("--verbose", "-v", help="Verbose output")
    ] = False,
) -> None:
    """Load CSV data to DuckDB using a config."""
    if config_dir:
        set_config_dir(config_dir)

    if not input:
        typer.echo("Error: --input is required", err=True)
        raise typer.Exit(1)
    if not db:
        typer.echo("Error: --db is required", err=True)
        raise typer.Exit(1)

    try:
        result = run_pipeline(config, input, db, mode="load")
        if verbose:
            typer.echo(f"Loaded: {result['loaded']} rows")
            typer.echo(f"Errors: {result['errors']} rows")
        else:
            typer.echo(f"Loaded {result['loaded']} rows")
    except OgelError as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def validate(
    config: Annotated[str, typer.Option("--config", "-c", help="Config file path")],
    input: Annotated[
        Path, typer.Option("--input", "-i", help="Input CSV file path")
    ] = None,
    config_dir: Annotated[
        Path | None,
        typer.Option("--config-dir", help="Directory to search for configs"),
    ] = None,
) -> None:
    """Validate input without loading."""
    if config_dir:
        set_config_dir(config_dir)

    if not input:
        typer.echo("Error: --input is required", err=True)
        raise typer.Exit(1)

    try:
        result = run_pipeline(config, input, mode="validate")
        typer.echo(f"Valid: {result['valid']} rows")
        typer.echo(f"Invalid: {result['invalid']} rows")
        if result["errors"]:
            typer.echo("Errors:")
            for error in result["errors"][:10]:
                typer.echo(f"  - {error}")
            if len(result["errors"]) > 10:
                typer.echo(f"  ... and {len(result['errors']) - 10} more")
    except OgelError as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def init_db(
    config: Annotated[str, typer.Option("--config", "-c", help="Config file path")],
    db: Annotated[
        Path, typer.Option("--db", "-d", help="Output DuckDB file path")
    ] = None,
    config_dir: Annotated[
        Path | None,
        typer.Option("--config-dir", help="Directory to search for configs"),
    ] = None,
) -> None:
    """Initialize empty DuckDB with schema from config."""
    if config_dir:
        set_config_dir(config_dir)

    if not db:
        typer.echo("Error: --db is required", err=True)
        raise typer.Exit(1)

    try:
        run_pipeline(config, mode="init-db", target=str(db))
        typer.echo(f"Initialized: {db}")
    except OgelError as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def version() -> None:
    """Show version."""
    typer.echo(f"ogel-core {__version__}")


if __name__ == "__main__":
    app()