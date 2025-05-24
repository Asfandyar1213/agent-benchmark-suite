@echo off
REM Installation script for Agent Performance Benchmarking Suite (Windows)

REM Check for Python 3.11+
python -c "import sys; version=sys.version_info; sys.exit(0 if version.major >= 3 and version.minor >= 11 else 1)" || (
    echo Error: Python 3.11 or higher is required.
    exit /b 1
)

REM Create and activate virtual environment
echo Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install the package in development mode
echo Installing Agent Performance Benchmarking Suite...
pip install -e .

REM Install development dependencies
echo Installing development dependencies...
pip install -e .[dev]

REM Create default tasks
echo Creating default benchmark tasks...
python -c "from benchmark_suite.tasks import create_default_tasks; create_default_tasks()"

echo Installation complete!
echo To use the benchmarking suite, activate the virtual environment:
echo   call venv\Scripts\activate.bat
echo.
echo Then run the benchmark CLI:
echo   benchmark --help 