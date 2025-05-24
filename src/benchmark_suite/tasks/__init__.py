"""Task loading and management for the benchmarking suite."""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional

from benchmark_suite.config import TaskConfig, TaskType

# Default tasks directory
TASKS_DIR = Path(__file__).parent.parent.parent.parent / "data" / "tasks"


def load_task(task_id: str, tasks_dir: Optional[Path] = None) -> TaskConfig:
    """Load a task configuration from a JSON file.
    
    Args:
        task_id: ID of the task to load
        tasks_dir: Directory containing task files (defaults to data/tasks)
        
    Returns:
        TaskConfig object
        
    Raises:
        FileNotFoundError: If the task file does not exist
    """
    if tasks_dir is None:
        tasks_dir = TASKS_DIR
    
    task_file = tasks_dir / f"{task_id}.json"
    
    if not task_file.exists():
        raise FileNotFoundError(f"Task file not found: {task_file}")
    
    with open(task_file, "r") as f:
        task_data = json.load(f)
    
    # Convert task_type string to enum
    if isinstance(task_data.get("type"), str):
        task_data["type"] = TaskType[task_data["type"]]
    
    return TaskConfig(**task_data)


def save_task(task: TaskConfig, tasks_dir: Optional[Path] = None) -> None:
    """Save a task configuration to a JSON file.
    
    Args:
        task: TaskConfig to save
        tasks_dir: Directory to save the task file (defaults to data/tasks)
    """
    if tasks_dir is None:
        tasks_dir = TASKS_DIR
    
    tasks_dir.mkdir(parents=True, exist_ok=True)
    
    task_file = tasks_dir / f"{task.id}.json"
    
    # Convert enum to string for JSON serialization
    task_dict = task.model_dump()
    if isinstance(task_dict["type"], TaskType):
        task_dict["type"] = task_dict["type"].name
    
    with open(task_file, "w") as f:
        json.dump(task_dict, f, indent=2)


def list_tasks(tasks_dir: Optional[Path] = None) -> List[str]:
    """List all available tasks.
    
    Args:
        tasks_dir: Directory containing task files (defaults to data/tasks)
        
    Returns:
        List of task IDs
    """
    if tasks_dir is None:
        tasks_dir = TASKS_DIR
    
    if not tasks_dir.exists():
        return []
    
    return [f.stem for f in tasks_dir.glob("*.json")]


def create_default_tasks() -> None:
    """Create default tasks if they don't exist."""
    default_tasks = [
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
            prompt="What is the current weather in New York City? Use the search_web tool to find this information.",
            tools=["search_web"],
            evaluation_criteria=[
                {"criteria": "The agent used the search_web tool to find weather information", "points": 1},
                {"criteria": "The answer includes temperature information for New York City", "points": 1},
            ],
        ),
        TaskConfig(
            id="reasoning_math",
            name="Multi-step Math Problem",
            description="Solve a multi-step math problem requiring reasoning",
            type=TaskType.MULTI_STEP_REASONING,
            prompt="If a train travels at 60 mph for 2 hours, then at 80 mph for 1 hour, what is the average speed for the entire journey?",
            expected_output="66.67 mph",
            evaluation_criteria=[
                {"criteria": "The agent correctly calculated the total distance (60*2 + 80*1 = 200 miles)", "points": 1},
                {"criteria": "The agent correctly calculated the total time (3 hours)", "points": 1},
                {"criteria": "The agent correctly calculated the average speed (200/3 = 66.67 mph)", "points": 1},
            ],
        ),
        TaskConfig(
            id="instruction_format",
            name="Format Following",
            description="Follow specific formatting instructions",
            type=TaskType.INSTRUCTION_FOLLOWING,
            prompt="Create a JSON object with the following structure: { 'name': 'John Doe', 'age': 30, 'skills': ['python', 'javascript', 'machine learning'] }. Do not include any explanations, just return the JSON.",
            evaluation_criteria=[
                {"criteria": "The agent returned a valid JSON object", "points": 1},
                {"criteria": "The JSON has the exact structure specified in the prompt", "points": 1},
                {"criteria": "The agent did not include any explanations outside the JSON", "points": 1},
            ],
        ),
        TaskConfig(
            id="dialogue_customer",
            name="Customer Service Dialogue",
            description="Maintain context in a multi-turn customer service dialogue",
            type=TaskType.MULTI_TURN_DIALOGUE,
            prompt="This is a conversation with a customer service agent. The customer says: 'I ordered a blue shirt last week but received a red one instead. Order #12345.' Respond as the agent.",
            evaluation_criteria=[
                {"criteria": "The agent acknowledged the order number in the response", "points": 1},
                {"criteria": "The agent addressed the color discrepancy issue", "points": 1},
                {"criteria": "The agent offered a solution or next steps", "points": 1},
            ],
        ),
    ]
    
    for task in default_tasks:
        save_task(task) 