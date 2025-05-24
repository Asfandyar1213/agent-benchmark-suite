# Contributing to Agent Performance Benchmarking Suite

Thank you for your interest in contributing to the Agent Performance Benchmarking Suite! This document provides guidelines and instructions for contributing.

## Code of Conduct

Please be respectful and considerate of others when contributing to this project. We aim to foster an inclusive and welcoming community.

## How to Contribute

### Reporting Bugs

If you find a bug, please create an issue on GitHub with the following information:

- A clear, descriptive title
- Steps to reproduce the bug
- Expected behavior
- Actual behavior
- Any relevant logs or screenshots
- Your environment (OS, Python version, etc.)

### Suggesting Features

We welcome feature suggestions! Please create an issue on GitHub with:

- A clear, descriptive title
- A detailed description of the proposed feature
- Any relevant examples or use cases
- If possible, a description of how you envision the implementation

### Pull Requests

1. Fork the repository
2. Create a new branch for your feature or bugfix
3. Make your changes
4. Add tests for your changes
5. Ensure all tests pass
6. Submit a pull request

#### Pull Request Guidelines

- Follow the existing code style (we use Black, isort, and ruff)
- Include tests for new features or bug fixes
- Update documentation as needed
- Keep pull requests focused on a single change
- Link to any relevant issues

## Development Setup

1. Clone the repository:
```bash
git clone https://github.com/Asfandyar1213/agent-benchmark-suite.git
cd agent-benchmark-suite
```

2. Create and activate a virtual environment:
```bash
# Linux/Mac
python -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
.\venv\Scripts\activate
```

3. Install development dependencies:
```bash
pip install -e ".[dev]"
```

4. Install pre-commit hooks:
```bash
pre-commit install
```

## Running Tests

```bash
pytest
```

## Code Style

We use the following tools to maintain code quality:

- Black for code formatting
- isort for import sorting
- ruff for linting
- mypy for type checking

You can run these tools with:

```bash
# Format code
black .
isort .

# Lint code
ruff .

# Type check
mypy .
```

## Adding New Tasks

To add a new benchmark task:

1. Create a new task configuration in `data/tasks/`
2. Update the task loading mechanism in `src/benchmark_suite/tasks/__init__.py` if needed
3. Add tests for the new task

## Adding Support for New Frameworks

To add support for a new agent framework:

1. Ensure the framework is supported by any-agent
2. Update the documentation to include the new framework
3. Add tests for the new framework

## License

By contributing to this project, you agree that your contributions will be licensed under the project's MIT License. 