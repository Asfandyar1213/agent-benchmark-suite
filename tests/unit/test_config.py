"""Unit tests for the config module."""

import pytest
from any_agent import AgentFramework

from benchmark_suite.config import BenchmarkConfig, FrameworkConfig, TaskConfig, TaskType


def test_task_config():
    """Test TaskConfig creation."""
    task = TaskConfig(
        id="test_task",
        name="Test Task",
        description="A test task",
        type=TaskType.QUESTION_ANSWERING,
        prompt="What is the capital of France?",
        expected_output="Paris",
        tools=["search_web"],
        evaluation_criteria=[
            {"criteria": "The answer correctly identifies Paris as the capital of France", "points": 1}
        ],
    )
    
    assert task.id == "test_task"
    assert task.name == "Test Task"
    assert task.description == "A test task"
    assert task.type == TaskType.QUESTION_ANSWERING
    assert task.prompt == "What is the capital of France?"
    assert task.expected_output == "Paris"
    assert task.tools == ["search_web"]
    assert len(task.evaluation_criteria) == 1
    assert task.evaluation_criteria[0]["criteria"] == "The answer correctly identifies Paris as the capital of France"
    assert task.evaluation_criteria[0]["points"] == 1


def test_framework_config():
    """Test FrameworkConfig creation."""
    framework = FrameworkConfig(
        framework=AgentFramework.OPENAI,
        model_id="gpt-4-turbo",
        model_args={"temperature": 0.0},
    )
    
    assert framework.framework == AgentFramework.OPENAI
    assert framework.model_id == "gpt-4-turbo"
    assert framework.model_args == {"temperature": 0.0}


def test_benchmark_config():
    """Test BenchmarkConfig creation."""
    tasks = [
        TaskConfig(
            id="test_task",
            name="Test Task",
            description="A test task",
            type=TaskType.QUESTION_ANSWERING,
            prompt="What is the capital of France?",
        )
    ]
    
    frameworks = [
        FrameworkConfig(
            framework=AgentFramework.OPENAI,
            model_id="gpt-4-turbo",
        )
    ]
    
    config = BenchmarkConfig(
        name="Test Benchmark",
        description="A test benchmark",
        tasks=tasks,
        frameworks=frameworks,
        runs_per_task=2,
    )
    
    assert config.name == "Test Benchmark"
    assert config.description == "A test benchmark"
    assert len(config.tasks) == 1
    assert len(config.frameworks) == 1
    assert config.runs_per_task == 2 