"""Benchmark runner for executing tasks across different frameworks."""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import pandas as pd
from any_agent import AgentConfig, AgentFramework, AnyAgent, TracingConfig
from any_agent.tools import search_web, visit_webpage
from any_agent.tracing.agent_trace import AgentTrace
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, TimeElapsedColumn

from benchmark_suite.config import BenchmarkConfig, FrameworkConfig, TaskConfig
from benchmark_suite.tasks import load_task

console = Console()


class BenchmarkRunner:
    """Runner for executing benchmarks across different frameworks."""
    
    def __init__(self, config: BenchmarkConfig):
        """Initialize the benchmark runner.
        
        Args:
            config: Benchmark configuration
        """
        self.config = config
        self.results: List[Dict[str, Any]] = []
        self.output_dir = config.output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def run(self) -> pd.DataFrame:
        """Run the benchmark across all tasks and frameworks.
        
        Returns:
            DataFrame containing the benchmark results
        """
        start_time = time.time()
        run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            main_task = progress.add_task(f"[bold blue]Running benchmark: {self.config.name}", total=len(self.config.tasks) * len(self.config.frameworks) * self.config.runs_per_task)
            
            # Load tasks
            tasks = []
            for task_config in self.config.tasks:
                if isinstance(task_config, str):
                    task = load_task(task_config)
                else:
                    task = task_config
                tasks.append(task)
            
            # Load frameworks
            frameworks = []
            for fw_config in self.config.frameworks:
                if isinstance(fw_config, str):
                    # Create default framework config
                    framework = AgentFramework.from_string(fw_config)
                    frameworks.append(FrameworkConfig(framework=framework, model_id="gpt-4-turbo"))
                else:
                    frameworks.append(fw_config)
            
            # Run benchmarks
            for task in tasks:
                task_progress = progress.add_task(f"[cyan]Task: {task.name}", total=len(frameworks) * self.config.runs_per_task)
                
                for framework_config in frameworks:
                    framework_progress = progress.add_task(f"[green]Framework: {framework_config.framework.name}", total=self.config.runs_per_task)
                    
                    for run in range(self.config.runs_per_task):
                        run_progress = progress.add_task(f"[yellow]Run {run + 1}/{self.config.runs_per_task}", total=1)
                        
                        result = self._run_single_benchmark(task, framework_config, run)
                        self.results.append(result)
                        
                        progress.update(run_progress, advance=1)
                        progress.update(framework_progress, advance=1)
                        progress.update(task_progress, advance=1)
                        progress.update(main_task, advance=1)
                        
                        # Save intermediate results
                        self._save_results(run_id)
        
        total_time = time.time() - start_time
        console.print(f"[bold green]Benchmark completed in {total_time:.2f} seconds")
        
        # Convert results to DataFrame
        df = pd.DataFrame(self.results)
        return df
    
    def _run_single_benchmark(self, task: TaskConfig, framework_config: FrameworkConfig, run_index: int) -> Dict[str, Any]:
        """Run a single benchmark for a task and framework.
        
        Args:
            task: Task configuration
            framework_config: Framework configuration
            run_index: Run index
            
        Returns:
            Dictionary containing the benchmark results
        """
        # Configure the agent
        tools_list = self._get_tools_for_task(task)
        
        agent_config = AgentConfig(
            model_id=framework_config.model_id,
            model_args=framework_config.model_args,
            instructions=f"Complete the following task: {task.description}",
            tools=tools_list,
        )
        
        # Create and run the agent
        start_time = time.time()
        agent = AnyAgent.create(
            framework_config.framework,
            agent_config,
            tracing=TracingConfig(console=False),  # Disable console output during benchmarking
        )
        
        try:
            trace = agent.run(task.prompt)
            success = True
            error_msg = None
        except Exception as e:
            trace = None
            success = False
            error_msg = str(e)
        finally:
            agent.exit()
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Collect results
        result = {
            "task_id": task.id,
            "task_name": task.name,
            "task_type": task.type.name,
            "framework": framework_config.framework.name,
            "model_id": framework_config.model_id,
            "run_index": run_index,
            "execution_time": execution_time,
            "success": success,
            "error": error_msg,
        }
        
        if trace:
            result.update({
                "output": trace.final_output,
                "input_tokens": trace.tokens.input_tokens if trace.tokens else None,
                "output_tokens": trace.tokens.output_tokens if trace.tokens else None,
                "total_tokens": trace.tokens.total_tokens if trace.tokens else None,
                "input_cost": trace.cost.input_cost if trace.cost else None,
                "output_cost": trace.cost.output_cost if trace.cost else None,
                "total_cost": trace.cost.total_cost if trace.cost else None,
                "num_tool_calls": sum(1 for span in trace.spans if span.is_tool_execution()),
                "num_llm_calls": sum(1 for span in trace.spans if span.is_llm_call()),
            })
            
            # Save trace for detailed analysis
            self._save_trace(trace, task, framework_config, run_index)
        
        return result
    
    def _get_tools_for_task(self, task: TaskConfig) -> List[Any]:
        """Get the tools for a task.
        
        Args:
            task: Task configuration
            
        Returns:
            List of tools
        """
        tools_map = {
            "search_web": search_web,
            "visit_webpage": visit_webpage,
            # Add more tools as needed
        }
        
        return [tools_map[tool_name] for tool_name in task.tools if tool_name in tools_map]
    
    def _save_results(self, run_id: str) -> None:
        """Save the benchmark results to a file.
        
        Args:
            run_id: Unique ID for the benchmark run
        """
        results_file = self.output_dir / f"benchmark_results_{run_id}.json"
        with open(results_file, "w") as f:
            json.dump(self.results, f, indent=2, default=str)
        
        # Also save as CSV for easier analysis
        df = pd.DataFrame(self.results)
        csv_file = self.output_dir / f"benchmark_results_{run_id}.csv"
        df.to_csv(csv_file, index=False)
    
    def _save_trace(self, trace: AgentTrace, task: TaskConfig, framework_config: FrameworkConfig, run_index: int) -> None:
        """Save the agent trace to a file.
        
        Args:
            trace: Agent trace
            task: Task configuration
            framework_config: Framework configuration
            run_index: Run index
        """
        traces_dir = self.output_dir / "traces"
        traces_dir.mkdir(exist_ok=True)
        
        trace_file = traces_dir / f"{task.id}_{framework_config.framework.name}_{run_index}.json"
        with open(trace_file, "w") as f:
            f.write(trace.model_dump_json(indent=2)) 