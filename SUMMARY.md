# Agent Performance Benchmarking Suite

## Project Overview

This project provides a comprehensive benchmarking suite for evaluating and comparing different agent frameworks using the any-agent library. It enables users to run standardized tests across multiple agent frameworks (OpenAI, LangChain, LlamaIndex, etc.) and generate detailed reports with visualizations to compare their performance.

## Key Features

1. **Standardized Task Framework**
   - Predefined task categories (Q&A, tool usage, reasoning, instruction following, dialogue)
   - Configurable evaluation criteria for each task
   - Easy to extend with custom tasks

2. **Multi-Framework Support**
   - Leverages any-agent to support all major agent frameworks
   - Consistent configuration and evaluation across frameworks
   - Fair comparison using the same underlying models

3. **Comprehensive Metrics**
   - Accuracy and correctness (based on evaluation criteria)
   - Token usage and cost
   - Execution time
   - Tool usage patterns
   - Success rates

4. **Visualization and Reporting**
   - Interactive HTML reports
   - Comparative charts (bar charts, line charts)
   - Summary statistics tables
   - Detailed trace analysis

5. **Command-Line Interface**
   - Easy-to-use CLI for running benchmarks
   - Commands for listing available tasks and frameworks
   - Options for customizing benchmark runs

## Project Structure

```
Agent Performance Benchmarking Suite/
├── data/
│   ├── results/     # Benchmark results
│   └── tasks/       # Task definitions
├── examples/        # Example scripts
├── src/
│   └── benchmark_suite/
│       ├── evaluators/    # Evaluation modules
│       ├── tasks/         # Task definitions
│       └── visualizers/   # Visualization tools
└── tests/
    ├── integration/  # Integration tests
    └── unit/         # Unit tests
```

## Usage

### Basic Usage

```bash
# Run a benchmark across all frameworks
benchmark run --task all --framework all

# Run a specific task on specific frameworks
benchmark run --task qa_capitals --framework openai,langchain

# Generate visualizations from results
benchmark visualize --results-file data/results/benchmark_results_20230525_123456.csv
```

### Programmatic Usage

```python
from benchmark_suite.config import BenchmarkConfig, FrameworkConfig
from benchmark_suite.runner import BenchmarkRunner
from any_agent import AgentFramework

# Configure the benchmark
config = BenchmarkConfig(
    name="My Benchmark",
    description="Comparing frameworks on QA tasks",
    tasks=["qa_capitals"],
    frameworks=[
        FrameworkConfig(framework=AgentFramework.OPENAI, model_id="gpt-4-turbo"),
        FrameworkConfig(framework=AgentFramework.LANGCHAIN, model_id="gpt-4-turbo"),
    ],
)

# Run the benchmark
runner = BenchmarkRunner(config)
results = runner.run()
```

## Future Enhancements

1. **More Task Types**
   - Multi-agent collaboration tasks
   - Long-context reasoning
   - Creative generation tasks

2. **Advanced Metrics**
   - Hallucination detection
   - Reasoning path analysis
   - Tool efficiency metrics

3. **Automated Optimization**
   - Parameter tuning for each framework
   - Suggest optimal framework for specific task types

4. **Expanded Visualizations**
   - Interactive dashboards
   - Time-series performance tracking
   - Detailed error analysis 