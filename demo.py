#!/usr/bin/env python
"""
Demonstration script for the Agent Performance Benchmarking Suite.
This script simulates a benchmark run without requiring full installation.
"""

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

# Add src directory to Python path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Import necessary modules
from benchmark_suite.config import BenchmarkConfig, FrameworkConfig, TaskConfig, TaskType
from benchmark_suite.runner import BenchmarkRunner

# Import any_agent modules
from any_agent.frameworks import AgentFramework
from any_agent.tracing.agent_trace import AgentTrace, CostInfo, Span, SpanType, TokenInfo

# Set up rich console for pretty output
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    console = Console()
except ImportError:
    # Fallback if rich is not installed
    class SimpleConsole:
        def print(self, text, **kwargs):
            print(text)
    console = SimpleConsole()

def load_tasks():
    """Load task configurations from JSON files."""
    tasks = []
    tasks_dir = Path(__file__).parent / "data" / "tasks"
    
    if not tasks_dir.exists():
        console.print("[bold red]Tasks directory not found. Creating default tasks...[/bold red]")
        return create_default_tasks()
    
    for task_file in tasks_dir.glob("*.json"):
        try:
            with open(task_file, "r") as f:
                task_data = json.load(f)
            
            # Convert task_type string to enum
            if isinstance(task_data.get("type"), str):
                task_data["type"] = TaskType[task_data["type"]]
            
            tasks.append(TaskConfig(**task_data))
        except Exception as e:
            console.print(f"[bold red]Error loading task {task_file}: {e}[/bold red]")
    
    return tasks

def create_default_tasks():
    """Create default tasks for demonstration."""
    return [
        TaskConfig(
            id="qa_capitals",
            name="Capital Cities Q&A",
            description="Answer questions about capital cities of countries",
            type=TaskType.QUESTION_ANSWERING,
            prompt="What is the capital of France?",
            expected_output="Paris",
            tools=["search_web"],
            evaluation_criteria=[
                {"criteria": "The answer correctly identifies Paris as the capital of France", "points": 1}
            ],
        ),
        TaskConfig(
            id="tool_weather",
            name="Weather Tool Usage",
            description="Use tools to find current weather information",
            type=TaskType.TOOL_USAGE,
            prompt="What is the current weather in New York City?",
            tools=["search_web"],
            evaluation_criteria=[
                {"criteria": "The agent used the search_web tool to find weather information", "points": 1},
                {"criteria": "The answer includes temperature information for New York City", "points": 1},
            ],
        ),
    ]

def simulate_benchmark_run(tasks, frameworks, runs_per_task=1):
    """Simulate a benchmark run without actually running the agents."""
    console.print(Panel("[bold blue]Agent Performance Benchmarking Suite Demo[/bold blue]", 
                        subtitle="Simulating benchmark run"))
    
    results = []
    
    # Create a progress indicator
    total_runs = len(tasks) * len(frameworks) * runs_per_task
    console.print(f"[bold]Running {total_runs} benchmarks across {len(frameworks)} frameworks and {len(tasks)} tasks...[/bold]")
    
    for task in tasks:
        console.print(f"\n[cyan]Task: {task.name}[/cyan]")
        
        for framework in frameworks:
            console.print(f"  [green]Framework: {framework.framework.name}[/green]")
            
            for run in range(runs_per_task):
                # Simulate execution time
                start_time = time.time()
                time.sleep(0.5)  # Simulate processing
                
                # Generate a simulated result
                result = simulate_agent_run(task, framework, run)
                results.append(result)
                
                # Display result summary
                console.print(f"    Run {run + 1}: {'✓' if result['success'] else '✗'} " +
                             f"Score: {result.get('score', 'N/A')}, " +
                             f"Time: {result['execution_time']:.2f}s, " +
                             f"Cost: ${result.get('total_cost', 0):.4f}")
    
    return results

def simulate_agent_run(task, framework, run_index):
    """Simulate an agent run and return a result dictionary."""
    # Simulate different behaviors for different frameworks
    if framework.framework == AgentFramework.OPENAI:
        success = True
        score = 1.0
        execution_time = 0.8 + (0.2 * run_index)  # Slight variation between runs
        tokens = {"input": 150, "output": 80, "total": 230}
        cost = {"input": 0.0015, "output": 0.0024, "total": 0.0039}
        output = "The capital of France is Paris." if "capital" in task.prompt.lower() else \
                "The current weather in New York City is 72°F and partly cloudy."
        tool_calls = 1 if task.type == TaskType.TOOL_USAGE else 0
        
    elif framework.framework == AgentFramework.LANGCHAIN:
        success = True
        score = 0.9
        execution_time = 1.2 + (0.3 * run_index)
        tokens = {"input": 180, "output": 100, "total": 280}
        cost = {"input": 0.0018, "output": 0.003, "total": 0.0048}
        output = "Paris is the capital of France." if "capital" in task.prompt.lower() else \
                "New York City is currently experiencing partly cloudy conditions with a temperature of 72°F."
        tool_calls = 1 if task.type == TaskType.TOOL_USAGE else 0
        
    elif framework.framework == AgentFramework.LLAMAINDEX:
        success = True
        score = 0.8
        execution_time = 1.5 + (0.4 * run_index)
        tokens = {"input": 200, "output": 120, "total": 320}
        cost = {"input": 0.002, "output": 0.0036, "total": 0.0056}
        output = "Based on my knowledge base, Paris is the capital of France." if "capital" in task.prompt.lower() else \
                "According to my search, the current weather in New York City is partly cloudy with a temperature of 72°F."
        tool_calls = 1 if task.type == TaskType.TOOL_USAGE else 0
        
    else:
        success = True
        score = 0.7
        execution_time = 1.8 + (0.5 * run_index)
        tokens = {"input": 220, "output": 150, "total": 370}
        cost = {"input": 0.0022, "output": 0.0045, "total": 0.0067}
        output = "I believe the capital of France is Paris." if "capital" in task.prompt.lower() else \
                "I found that the weather in New York is currently 72 degrees and partly cloudy."
        tool_calls = 1 if task.type == TaskType.TOOL_USAGE else 0
    
    return {
        "task_id": task.id,
        "task_name": task.name,
        "task_type": task.type.name,
        "framework": framework.framework.name,
        "model_id": framework.model_id,
        "run_index": run_index,
        "execution_time": execution_time,
        "success": success,
        "score": score,
        "output": output,
        "input_tokens": tokens["input"],
        "output_tokens": tokens["output"],
        "total_tokens": tokens["total"],
        "input_cost": cost["input"],
        "output_cost": cost["output"],
        "total_cost": cost["total"],
        "num_tool_calls": tool_calls,
        "num_llm_calls": 1,
    }

def display_results_table(results):
    """Display a summary table of benchmark results."""
    table = Table(title="Benchmark Results Summary")
    
    table.add_column("Framework", style="cyan")
    table.add_column("Avg Score", style="green")
    table.add_column("Avg Time (s)", style="yellow")
    table.add_column("Avg Cost ($)", style="red")
    table.add_column("Success Rate", style="blue")
    
    # Group results by framework
    frameworks = {}
    for result in results:
        framework = result["framework"]
        if framework not in frameworks:
            frameworks[framework] = []
        frameworks[framework].append(result)
    
    # Calculate averages for each framework
    for framework, framework_results in frameworks.items():
        avg_score = sum(r.get("score", 0) for r in framework_results) / len(framework_results)
        avg_time = sum(r["execution_time"] for r in framework_results) / len(framework_results)
        avg_cost = sum(r.get("total_cost", 0) for r in framework_results) / len(framework_results)
        success_rate = sum(1 for r in framework_results if r["success"]) / len(framework_results)
        
        table.add_row(
            framework,
            f"{avg_score:.2f}",
            f"{avg_time:.2f}",
            f"{avg_cost:.4f}",
            f"{success_rate:.0%}"
        )
    
    console.print("\n")
    console.print(table)

def generate_simulated_visualizations():
    """Simulate generating visualizations."""
    console.print("\n[bold blue]Generating visualizations...[/bold blue]")
    time.sleep(1)  # Simulate processing
    
    console.print("[green]✓[/green] Generated accuracy comparison chart")
    console.print("[green]✓[/green] Generated cost comparison chart")
    console.print("[green]✓[/green] Generated execution time comparison chart")
    console.print("[green]✓[/green] Generated tool usage chart")
    console.print("[green]✓[/green] Generated HTML report")
    
    console.print("\n[bold green]Benchmark complete![/bold green]")
    console.print("In a real run, an HTML report would be generated with interactive visualizations.")

def main():
    """Run the benchmark demo."""
    # Load tasks
    tasks = load_tasks()
    console.print(f"[bold]Loaded {len(tasks)} tasks[/bold]")
    
    # Configure frameworks to benchmark
    frameworks = [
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
        FrameworkConfig(
            framework=AgentFramework.LLAMAINDEX,
            model_id="gpt-4-turbo",
            model_args={"temperature": 0.0},
        ),
        FrameworkConfig(
            framework=AgentFramework.AUTOGEN,
            model_id="gpt-4-turbo",
            model_args={"temperature": 0.0},
        ),
    ]
    
    # Simulate benchmark run
    results = simulate_benchmark_run(tasks, frameworks, runs_per_task=2)
    
    # Display results
    display_results_table(results)
    
    # Simulate generating visualizations
    generate_simulated_visualizations()

if __name__ == "__main__":
    main()
