"""Configuration classes for the benchmarking suite."""

from enum import Enum, auto
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from any_agent import AgentFramework
from pydantic import BaseModel, Field


class TaskType(Enum):
    """Types of tasks for benchmarking."""
    
    QUESTION_ANSWERING = auto()
    TOOL_USAGE = auto()
    MULTI_STEP_REASONING = auto()
    INSTRUCTION_FOLLOWING = auto()
    MULTI_TURN_DIALOGUE = auto()


class TaskConfig(BaseModel):
    """Configuration for a benchmark task."""
    
    id: str
    name: str
    description: str
    type: TaskType
    prompt: str
    expected_output: Optional[str] = None
    tools: List[str] = Field(default_factory=list)
    evaluation_criteria: List[Dict[str, Any]] = Field(default_factory=list)
    max_tokens: int = 4000
    timeout_seconds: int = 120


class FrameworkConfig(BaseModel):
    """Configuration for a framework to benchmark."""
    
    framework: AgentFramework
    model_id: str
    model_args: Dict[str, Any] = Field(default_factory=dict)


class BenchmarkConfig(BaseModel):
    """Configuration for a benchmark run."""
    
    name: str
    description: str
    tasks: List[Union[str, TaskConfig]]
    frameworks: List[Union[str, FrameworkConfig]]
    runs_per_task: int = 3
    output_dir: Path = Field(default=Path("data/results"))
    
    class Config:
        arbitrary_types_allowed = True 