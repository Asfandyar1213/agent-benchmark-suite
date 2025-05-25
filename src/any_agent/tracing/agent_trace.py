"""Agent trace data structures for capturing execution details."""

import json
from datetime import datetime
from enum import Enum, auto
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field


class SpanType(Enum):
    """Types of spans in an agent trace."""
    
    LLM_CALL = auto()
    TOOL_EXECUTION = auto()
    AGENT_ACTION = auto()
    SYSTEM = auto()


class TokenInfo(BaseModel):
    """Information about token usage."""
    
    input_tokens: int
    output_tokens: int
    total_tokens: int = 0
    
    def __init__(self, **data):
        super().__init__(**data)
        if self.total_tokens == 0:
            self.total_tokens = self.input_tokens + self.output_tokens


class CostInfo(BaseModel):
    """Information about cost."""
    
    input_cost: float
    output_cost: float
    total_cost: float = 0.0
    
    def __init__(self, **data):
        super().__init__(**data)
        if self.total_cost == 0.0:
            self.total_cost = self.input_cost + self.output_cost


class Span(BaseModel):
    """A span representing a single operation in an agent trace."""
    
    id: str
    parent_id: Optional[str] = None
    type: SpanType
    name: str
    start_time: datetime
    end_time: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    def is_llm_call(self) -> bool:
        """Check if this span is an LLM call."""
        return self.type == SpanType.LLM_CALL
    
    def is_tool_execution(self) -> bool:
        """Check if this span is a tool execution."""
        return self.type == SpanType.TOOL_EXECUTION
    
    def duration_seconds(self) -> Optional[float]:
        """Get the duration of this span in seconds."""
        if self.end_time is None:
            return None
        return (self.end_time - self.start_time).total_seconds()


class AgentTrace(BaseModel):
    """A trace of an agent's execution."""
    
    id: str
    framework: str
    model_id: str
    prompt: str
    final_output: str
    spans: List[Span] = Field(default_factory=list)
    tokens: Optional[TokenInfo] = None
    cost: Optional[CostInfo] = None
    execution_time: Optional[float] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    def add_span(self, span: Span) -> None:
        """Add a span to the trace."""
        self.spans.append(span)
    
    def to_json(self) -> str:
        """Convert the trace to a JSON string."""
        return self.model_dump_json(indent=2)
    
    @classmethod
    def from_json(cls, json_str: str) -> "AgentTrace":
        """Create a trace from a JSON string."""
        data = json.loads(json_str)
        return cls(**data)
