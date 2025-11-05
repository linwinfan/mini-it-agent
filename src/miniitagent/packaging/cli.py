"""CLI interface for EXE packaging tool."""

import json
import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console

from miniitagent.packaging.builder import EXEBuilder, BuildConfiguration, PackagingResult

app = typer.Typer(rich_markup_mode="rich")
console = Console()


@app.command()
def main(
    entry_point: str = typer.Option(
        "mini",
        "-e",
        "--entry-point",
        help="Entry point name (mini, mini-swe-agent, mini-extra, mini-e)",
    ),
    output: Path = typer.Option(
        "./mini-it-agent.exe",
        "-o",
        "--output",
        help="Output path: for onefile mode, specify EXE file path; for onedir mode, specify directory path",
    ),
    icon: Optional[Path] = typer.Option(
        None,
        "-i",
        "--icon",
        help="EXE icon file path (.ico)",
    ),
    version: Optional[str] = typer.Option(
        None,
        "-v",
        "--version",
        help="Version information",
    ),
    company: Optional[str] = typer.Option(
        None,
        "-c",
        "--company",
        help="Company/author name",
    ),
    description: Optional[str] = typer.Option(
        None,
        "-d",
        "--description",
        help="File description",
    ),
    optimize: bool = typer.Option(
        False,
        "-O",
        "--optimize",
        help="Enable size optimization",
    ),
    onefile: bool = typer.Option(
        True,
        "-1",
        "--onefile/--no-onefile",
        help="Use single file mode (default: True)",
    ),
    verbose: bool = typer.Option(
        False,
        "-V",
        "--verbose",
        help="Verbose output",
    ),
):
    """Build EXE file from mini-it-agent project."""
    try:
        # Create build configuration
        config = BuildConfiguration(
            entry_point=entry_point,
            output_path=output,
            icon_path=icon,
            version=version,
            company_name=company,
            file_description=description,
            optimize_size=optimize,
            onefile=onefile,
            verbose=verbose,
        )

        # Create and run builder
        builder = EXEBuilder(config)
        result = builder.build()

        # Output result
        if result.success:
            console.print(f"[green]✅ Build successful![/green]")
            console.print(f"   EXE path: {result.exe_path}")
            if result.file_size:
                size_mb = result.file_size / (1024 * 1024)
                console.print(f"   File size: {size_mb:.2f} MB")
            console.print(f"   Entry point: {entry_point}")
        else:
            console.print(f"[red]❌ Build failed![/red]")
            for error in result.errors:
                console.print(f"   Error: {error}")

        # Output JSON result for scripting
        json_result = {
            "success": result.success,
            "exe_path": str(result.exe_path) if result.exe_path else None,
            "file_size": result.file_size,
            "build_time": result.build_time,
            "errors": result.errors,
            "warnings": result.warnings,
        }
        console.print(json.dumps(json_result, indent=2))

        # Exit with appropriate code
        sys.exit(0 if result.success else 1)

    except Exception as e:
        console.print(f"[red]❌ Unexpected error: {e}[/red]")
        sys.exit(1)