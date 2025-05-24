# Agent Performance Benchmarking Suite

<div align="center">

![Version](https://img.shields.io/badge/version-0.1.0-blue)
![Python](https://img.shields.io/badge/python-3.11+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

</div>

A comprehensive benchmarking suite for evaluating and comparing different agent frameworks using the any-agent library.

## 📋 Overview

This project provides tools and methodologies to evaluate the performance, cost, and accuracy of various agent frameworks (OpenAI, LangChain, LlamaIndex, etc.) across standardized tasks. The suite generates quantitative results and visualizations to help users make informed decisions about which framework best suits their needs.

## ✨ Features

- **Standardized Tasks**: Evaluate agents on a variety of tasks from simple Q&A to complex reasoning
- **Comprehensive Metrics**: Measure performance across dimensions including:
  - Accuracy and correctness
  - Token usage and cost
  - Execution time
  - Tool usage patterns
- **Multiple Frameworks**: Test across all frameworks supported by any-agent
- **Visualization Tools**: Generate charts and reports comparing framework performance

## 🚀 Installation

```bash
# Clone the repository
git clone https://github.com/Asfandyar1213/agent-benchmark-suite.git
cd agent-benchmark-suite

# For Linux/Mac
./install.sh

# For Windows
.\install.bat
```

## 📊 Usage

### Command Line Interface

```bash
# Run a benchmark across all frameworks
benchmark run --task all --framework all

# Run a specific task on specific frameworks
benchmark run --task qa --framework openai,langchain

# Generate visualizations from results
benchmark visualize --results-file data/results/benchmark_results_20230525_123456.csv

# List available tasks
benchmark list-available-tasks

# List available frameworks
benchmark list-available-frameworks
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

## 📝 Task Categories

1. **Question Answering**: Simple factual questions
2. **Tool Usage**: Tasks requiring effective use of tools
3. **Multi-step Reasoning**: Complex problems requiring multiple reasoning steps
4. **Instruction Following**: Evaluating adherence to specific instructions
5. **Multi-turn Dialogues**: Conversations requiring context maintenance

## 📁 Project Structure

```
agent-benchmark-suite/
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

## ⚙️ Requirements

- Python 3.11+
- API keys for various LLM providers (OpenAI, etc.)

## 🔄 Supported Frameworks

- OpenAI Agents
- LangChain
- LlamaIndex
- Google ADK
- Smolagents
- TinyAgents
- Agno AI

## 📈 Example Report

The benchmarking suite generates comprehensive HTML reports with visualizations comparing frameworks across different metrics:

- Accuracy comparison by task type
- Cost comparison
- Execution time comparison
- Tool usage patterns

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details. 