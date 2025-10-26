#!/usr/bin/env python
"""
Command-line interface for the AI Data Warehouse system.
"""
import os
import sys
from typing import Optional
import typer
from rich.console import Console
from rich.table import Table
from rich import print as rprint
from dotenv import load_dotenv

from data_warehouse.schemas.star_schema import StarSchema
from data_warehouse.utils.db_manager import DatabaseManager
from ai_agent.agents.navigator import DataWarehouseNavigator
from ai_agent.agents.query_optimizer import QueryOptimizer

load_dotenv()

app = typer.Typer(help="AI-Powered Data Warehouse CLI")
console = Console()

# Global configuration
DATABASE_URL = os.getenv("DW_DATABASE_URL", "duckdb:///data_warehouse.db")
API_KEY = os.getenv("ANTHROPIC_API_KEY", "")


@app.command()
def init():
    """Initialize the data warehouse schema."""
    console.print("[bold blue]Initializing data warehouse...[/bold blue]")

    try:
        schema = StarSchema(DATABASE_URL)
        schema.create_schema()
        console.print("[bold green]✓ Schema created successfully![/bold green]")

        validation = schema.validate_schema()
        if validation['is_valid']:
            console.print("[bold green]✓ Schema validation passed![/bold green]")
        else:
            console.print("[bold yellow]⚠ Schema validation warnings[/bold yellow]")

        # Display schema info
        schema_info = schema.get_schema_info()
        console.print(f"\n[bold]Total tables:[/bold] {schema_info['total_tables']}")
        console.print(f"[bold]Dimensions:[/bold] {len(schema_info['dimensions'])}")
        console.print(f"[bold]Facts:[/bold] {len(schema_info['facts'])}")

    except Exception as e:
        console.print(f"[bold red]✗ Error: {e}[/bold red]")
        sys.exit(1)


@app.command()
def schema():
    """Display data warehouse schema information."""
    try:
        star_schema = StarSchema(DATABASE_URL)
        schema_info = star_schema.get_schema_info()

        # Dimensions table
        console.print("\n[bold cyan]Dimension Tables[/bold cyan]")
        dim_table = Table(show_header=True, header_style="bold magenta")
        dim_table.add_column("Table Name", style="dim")
        dim_table.add_column("Columns", justify="right")

        for dim_name, dim_info in schema_info['dimensions'].items():
            dim_table.add_row(dim_name, str(dim_info['column_count']))

        console.print(dim_table)

        # Facts table
        console.print("\n[bold cyan]Fact Tables[/bold cyan]")
        fact_table = Table(show_header=True, header_style="bold magenta")
        fact_table.add_column("Table Name", style="dim")
        fact_table.add_column("Columns", justify="right")

        for fact_name, fact_info in schema_info['facts'].items():
            fact_table.add_row(fact_name, str(fact_info['column_count']))

        console.print(fact_table)

    except Exception as e:
        console.print(f"[bold red]✗ Error: {e}[/bold red]")
        sys.exit(1)


@app.command()
def query(sql: str, limit: int = typer.Option(100, help="Maximum rows to return")):
    """Execute a SQL query against the data warehouse."""
    try:
        db_manager = DatabaseManager(DATABASE_URL)
        console.print(f"\n[bold blue]Executing query...[/bold blue]")

        # Add limit if not present
        if "limit" not in sql.lower():
            sql = f"{sql.rstrip(';')} LIMIT {limit}"

        results = db_manager.execute_query(sql)

        console.print(f"[bold green]✓ Query returned {len(results)} rows[/bold green]\n")

        if results:
            # Create results table
            table = Table(show_header=True, header_style="bold magenta")

            # Add columns
            for col in results[0].keys():
                table.add_column(col)

            # Add rows (limit to first 20 for display)
            for row in results[:20]:
                table.add_row(*[str(v) for v in row.values()])

            console.print(table)

            if len(results) > 20:
                console.print(f"\n[dim]... and {len(results) - 20} more rows[/dim]")
        else:
            console.print("[yellow]No results returned[/yellow]")

    except Exception as e:
        console.print(f"[bold red]✗ Error: {e}[/bold red]")
        sys.exit(1)


@app.command()
def ask(question: str):
    """Ask a question in natural language and get SQL + results."""
    if not API_KEY:
        console.print("[bold red]✗ Error: ANTHROPIC_API_KEY not set[/bold red]")
        sys.exit(1)

    try:
        console.print(f"\n[bold blue]Question:[/bold blue] {question}\n")

        # Initialize components
        schema = StarSchema(DATABASE_URL)
        db_manager = DatabaseManager(DATABASE_URL)
        schema_info = schema.get_schema_info()

        navigator = DataWarehouseNavigator(API_KEY, schema_info)

        # Navigate
        console.print("[dim]Thinking...[/dim]")
        result = navigator.navigate(question)

        if 'error' in result:
            console.print(f"[bold red]✗ Error: {result['error']}[/bold red]")
            return

        # Display SQL
        if result.get('sql_query'):
            console.print("[bold cyan]Generated SQL:[/bold cyan]")
            console.print(f"[dim]{result['sql_query']}[/dim]\n")

        # Display explanation
        if result.get('explanation'):
            console.print("[bold cyan]Explanation:[/bold cyan]")
            console.print(result['explanation'])
            console.print()

        # Execute query
        if result.get('sql_query'):
            console.print("[bold blue]Executing query...[/bold blue]")
            query_results = navigator.execute_query(result['sql_query'], db_manager)

            console.print(f"[bold green]✓ Found {len(query_results)} results[/bold green]\n")

            # Display results
            if query_results:
                table = Table(show_header=True, header_style="bold magenta")

                for col in query_results[0].keys():
                    table.add_column(col)

                for row in query_results[:10]:
                    table.add_row(*[str(v) for v in row.values()])

                console.print(table)

                if len(query_results) > 10:
                    console.print(f"\n[dim]... and {len(query_results) - 10} more rows[/dim]")

        # Display suggested questions
        if result.get('suggested_questions'):
            console.print("\n[bold cyan]Suggested follow-up questions:[/bold cyan]")
            for sq in result['suggested_questions']:
                console.print(f"  • {sq}")

    except Exception as e:
        console.print(f"[bold red]✗ Error: {e}[/bold red]")
        import traceback
        console.print(traceback.format_exc())
        sys.exit(1)


@app.command()
def optimize(sql: str):
    """Optimize a SQL query."""
    if not API_KEY:
        console.print("[bold red]✗ Error: ANTHROPIC_API_KEY not set[/bold red]")
        sys.exit(1)

    try:
        console.print("\n[bold blue]Optimizing query...[/bold blue]\n")

        schema = StarSchema(DATABASE_URL)
        schema_info = schema.get_schema_info()
        optimizer = QueryOptimizer(API_KEY)

        result = optimizer.optimize_query(sql, schema_info)

        # Display original query
        console.print("[bold cyan]Original Query:[/bold cyan]")
        console.print(f"[dim]{sql}[/dim]\n")

        # Display optimized query
        if result.get('optimized_query'):
            console.print("[bold cyan]Optimized Query:[/bold cyan]")
            console.print(f"[green]{result['optimized_query']}[/green]\n")

        # Display improvements
        if result.get('improvements'):
            console.print("[bold cyan]Improvements:[/bold cyan]")
            for improvement in result['improvements']:
                console.print(f"  ✓ {improvement}")
            console.print()

        # Display performance impact
        if result.get('performance_impact'):
            console.print("[bold cyan]Performance Impact:[/bold cyan]")
            console.print(result['performance_impact'])

    except Exception as e:
        console.print(f"[bold red]✗ Error: {e}[/bold red]")
        sys.exit(1)


@app.command()
def serve(
    host: str = typer.Option("0.0.0.0", help="Host to bind to"),
    port: int = typer.Option(8000, help="Port to bind to")
):
    """Start the API server."""
    console.print(f"[bold blue]Starting API server on {host}:{port}...[/bold blue]")

    try:
        import uvicorn
        from api.server import app

        uvicorn.run(app, host=host, port=port)
    except ImportError:
        console.print("[bold red]✗ Error: uvicorn not installed[/bold red]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[bold red]✗ Error: {e}[/bold red]")
        sys.exit(1)


@app.command()
def info():
    """Display system information."""
    console.print("\n[bold cyan]AI Data Warehouse System[/bold cyan]\n")
    console.print(f"[bold]Database URL:[/bold] {DATABASE_URL}")
    console.print(f"[bold]API Key Set:[/bold] {'Yes' if API_KEY else 'No'}")

    try:
        schema = StarSchema(DATABASE_URL)
        validation = schema.validate_schema()

        console.print(f"[bold]Schema Valid:[/bold] {'Yes' if validation['is_valid'] else 'No'}")

        if validation['is_valid']:
            schema_info = schema.get_schema_info()
            console.print(f"[bold]Total Tables:[/bold] {schema_info['total_tables']}")

    except Exception:
        console.print("[bold]Schema Valid:[/bold] Not initialized")

    console.print("\n[bold cyan]Available Commands:[/bold cyan]")
    console.print("  • init      - Initialize the data warehouse")
    console.print("  • schema    - View schema information")
    console.print("  • query     - Execute SQL queries")
    console.print("  • ask       - Ask questions in natural language")
    console.print("  • optimize  - Optimize SQL queries")
    console.print("  • serve     - Start API server")
    console.print()


if __name__ == "__main__":
    app()
