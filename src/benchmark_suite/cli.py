"""Command-line interface for the benchmarking suite."""

from pathlib import Path
from typing import List, Optional

import pandas as pd
import typer
from any_agent import AgentFramework
from rich.console import Console

from benchmark_suite.config import BenchmarkConfig, FrameworkConfig
from benchmark_suite.runner import BenchmarkRunner
from benchmark_suite.tasks import create_default_tasks, list_tasks
from benchmark_suite.visualizers import generate_report
from benchmark_suite.visualizers.html_report import HTMLReportGenerator

app = typer.Typer(help="Agent Framework Benchmarking Suite")
console = Console()


@app.command()
def run(
    task: List[str] = typer.Option(
        ["all"], "--task", "-t", help="Task IDs to run (use 'all' for all tasks)"
    ),
    framework: List[str] = typer.Option(
        ["all"], "--framework", "-f", help="Frameworks to benchmark (use 'all' for all frameworks)"
    ),
    model_id: str = typer.Option(
        "gpt-4-turbo", "--model-id", "-m", help="Model ID to use for benchmarking"
    ),
    runs: int = typer.Option(3, "--runs", "-r", help="Number of runs per task"),
    output_dir: Path = typer.Option(
        Path("data/results"), "--output-dir", "-o", help="Directory to save results"
    ),
    generate_visualizations: bool = typer.Option(
        True, "--visualize/--no-visualize", help="Generate visualizations after benchmarking"
    ),
):
    """Run benchmarks on specified tasks and frameworks."""
    # Create default tasks if they don't exist
    create_default_tasks()
    
    # Get available tasks
    available_tasks = list_tasks()
    if not available_tasks:
        console.print("[bold red]No tasks found. Default tasks should have been created.[/bold red]")
        return
    
    # Determine which tasks to run
    if "all" in task:
        task_ids = available_tasks
    else:
        task_ids = [t for t in task if t in available_tasks]
        if not task_ids:
            console.print("[bold red]No valid tasks specified.[/bold red]")
            return
    
    # Determine which frameworks to benchmark
    if "all" in framework:
        frameworks = [fw.name for fw in AgentFramework]
    else:
        frameworks = []
        for fw in framework:
            try:
                AgentFramework.from_string(fw)
                frameworks.append(fw)
            except ValueError:
                console.print(f"[bold yellow]Warning: Invalid framework '{fw}', skipping.[/bold yellow]")
    
    if not frameworks:
        console.print("[bold red]No valid frameworks specified.[/bold red]")
        return
    
    # Create benchmark config
    benchmark_config = BenchmarkConfig(
        name=f"Benchmark {'-'.join(task_ids)} on {'-'.join(frameworks)}",
        description=f"Benchmarking {len(task_ids)} tasks on {len(frameworks)} frameworks",
        tasks=task_ids,
        frameworks=[
            FrameworkConfig(
                framework=AgentFramework.from_string(fw),
                model_id=model_id,
            )
            for fw in frameworks
        ],
        runs_per_task=runs,
        output_dir=output_dir,
    )
    
    # Run benchmarks
    console.print(f"[bold blue]Running benchmarks on {len(task_ids)} tasks with {len(frameworks)} frameworks...[/bold blue]")
    runner = BenchmarkRunner(benchmark_config)
    results_df = runner.run()
    
    # Generate visualizations if requested
    if generate_visualizations:
        console.print("[bold blue]Generating visualizations...[/bold blue]")
        report_dir = output_dir / "report"
        generate_report(results_df, report_dir)
        console.print(f"[bold green]Report generated at {report_dir / 'report.html'}[/bold green]")
    
    console.print("[bold green]Benchmarking complete![/bold green]")


@app.command()
def visualize(
    results_file: Path = typer.Argument(..., help="Path to benchmark results CSV file"),
    output_dir: Path = typer.Option(
        Path("data/results/report"), "--output-dir", "-o", help="Directory to save visualizations"
    ),
):
    """Generate visualizations from benchmark results."""
    if not results_file.exists():
        console.print(f"[bold red]Results file not found: {results_file}[/bold red]")
        return
    
    # Load results
    try:
        df = pd.read_csv(results_file)
    except Exception as e:
        console.print(f"[bold red]Error loading results file: {e}[/bold red]")
        return
    
    # Generate visualizations
    console.print("[bold blue]Generating visualizations...[/bold blue]")
    generate_report(df, output_dir)
    console.print(f"[bold green]Report generated at {output_dir / 'report.html'}[/bold green]")


@app.command()
def generate_html_report(
    results_file: Path = typer.Argument(..., help="Path to results CSV file"),
    config_file: Path = typer.Option(None, "--config", "-c", help="Path to benchmark configuration JSON file"),
    output_dir: Path = typer.Option("html_report", "--output-dir", "-o", help="Directory to save HTML report")
) -> None:
    """Generate an enhanced HTML report from benchmark results."""
    console = Console()
    
    # Check if the results file exists
    if not results_file.exists():
        console.print(f"[bold red]Error:[/bold red] Results file {results_file} does not exist.")
        raise typer.Exit(code=1)
    
    # Check if the config file exists (if provided)
    config = None
    if config_file:
        if not config_file.exists():
            console.print(f"[bold red]Error:[/bold red] Config file {config_file} does not exist.")
            raise typer.Exit(code=1)
        
        # Load config from JSON
        try:
            with open(config_file, "r") as f:
                config_data = json.load(f)
                
                # Convert frameworks to enum
                frameworks = []
                for fw in config_data.get("frameworks", []):
                    framework = AgentFramework.from_string(fw["framework"])
                    frameworks.append(FrameworkConfig(
                        framework=framework,
                        model_id=fw.get("model_id", "")
                    ))
                
                config = BenchmarkConfig(
                    name=config_data.get("name", "Benchmark"),
                    description=config_data.get("description", ""),
                    tasks=config_data.get("tasks", []),
                    frameworks=frameworks,
                    runs_per_task=config_data.get("runs_per_task", 1)
                )
        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] Failed to load config file: {str(e)}")
            raise typer.Exit(code=1)
    
    # Load results from CSV
    try:
        # Read CSV as DataFrame
        df = pd.read_csv(results_file)
        
        # Generate HTML report
        report_generator = HTMLReportGenerator(df, config, output_dir)
        report_path = report_generator.generate()
        
        console.print(f"[bold green]Success:[/bold green] HTML report generated at {report_path}")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] Failed to generate HTML report: {str(e)}")
        raise typer.Exit(code=1)


@app.command()
def list_available_tasks():
    """List all available benchmark tasks."""
    # Create default tasks if they don't exist
    create_default_tasks()
    
    # Get available tasks
    available_tasks = list_tasks()
    if not available_tasks:
        console.print("[bold red]No tasks found. Default tasks should have been created.[/bold red]")
        return
    
    console.print("[bold blue]Available benchmark tasks:[/bold blue]")
    for task_id in available_tasks:
        console.print(f"  - {task_id}")


@app.command()
def list_available_frameworks():
    """List all available agent frameworks."""
    console.print("[bold blue]Available agent frameworks:[/bold blue]")
    for framework in AgentFramework:
        console.print(f"  - {framework.name}")


if __name__ == "__main__":
    app() 