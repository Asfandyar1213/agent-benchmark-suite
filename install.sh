#!/bin/bash
# Installation script for Agent Performance Benchmarking Suite

# Check for Python 3.11+
python_version=$(python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
required_version="3.11"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "Error: Python $required_version or higher is required. You have Python $python_version."
    exit 1
fi

# Create and activate virtual environment
echo "Creating virtual environment..."
python -m venv venv

if [ -d "venv/bin" ]; then
    source venv/bin/activate
else
    source venv/Scripts/activate
fi

# Upgrade pip
echo "Upgrading pip..."
python -m pip install --upgrade pip

# Install the package in development mode
echo "Installing Agent Performance Benchmarking Suite..."
pip install -e .

# Install development dependencies
echo "Installing development dependencies..."
pip install -e ".[dev]"

# Create default tasks
echo "Creating default benchmark tasks..."
python -c "from benchmark_suite.tasks import create_default_tasks; create_default_tasks()"

echo "Installation complete!"
echo "To use the benchmarking suite, activate the virtual environment:"
echo "  source venv/bin/activate  # On Linux/Mac"
echo "  venv\\Scripts\\activate    # On Windows"
echo ""
echo "Then run the benchmark CLI:"
echo "  benchmark --help" 