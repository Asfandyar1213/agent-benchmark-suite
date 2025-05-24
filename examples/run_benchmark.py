#!/usr/bin/env python
"""Example script to run a benchmark using the Agent Performance Benchmarking Suite."""

import os
from pathlib import Path

from any_agent import AgentFramework
from rich.console import Console

from benchmark_suite.config import BenchmarkConfig, FrameworkConfig
from benchmark_suite.runner import BenchmarkRunner
from benchmark_suite.tasks import create_default_tasks
from benchmark_suite.visualizers import generate_report

# Create console for pretty output
console = Console()

def main():
    """Run a benchmark comparing OpenAI and LangChain frameworks on QA tasks."""
    # Ensure API keys are set
    if "OPENAI_API_KEY" not in os.environ:
        console.print("[bold red]Error: OPENAI_API_KEY environment variable not set[/bold red]")
        return
    
    # Create default tasks
    create_default_tasks()
    
    # Configure the benchmark
    benchmark_config = BenchmarkConfig(
        name="OpenAI vs LangChain QA Benchmark",
        description="Comparing OpenAI and LangChain frameworks on question answering tasks",
        tasks=["qa_capitals"],  # Use the default QA task
        frameworks=[
            FrameworkConfig(
                framework=AgentFramework.OPENAI,
                model_id="gpt-4-turbo",
                model_args={"temperature": 0.0},
            ),
            FrameworkConfig(
                framework=AgentFramework.LANGCHAIN,
                model_id="gpt-4-turbo",
                model_args={"temperature": 0.0},
            ),
        ],
        runs_per_task=2,  # Run each task twice for each framework
        output_dir=Path("examples/results"),
    )
    
    # Create the benchmark runner
    runner = BenchmarkRunner(benchmark_config)
    
    # Run the benchmark
    console.print("[bold blue]Running benchmark...[/bold blue]")
    results_df = runner.run()
    
    # Generate visualizations
    console.print("[bold blue]Generating visualizations...[/bold blue]")
    report_dir = Path("examples/results/report")
    generate_report(results_df, report_dir)
    
    console.print(f"[bold green]Benchmark complete! Report generated at {report_dir / 'report.html'}[/bold green]")

if __name__ == "__main__":
    main() 