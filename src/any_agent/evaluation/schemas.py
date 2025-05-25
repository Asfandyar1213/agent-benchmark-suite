"""Schema definitions for evaluation."""

from typing import Dict, List, Optional

from pydantic import BaseModel, Field

from any_agent.tracing.agent_trace import AgentTrace


class CheckpointCriteria(BaseModel):
    """Criteria for evaluating a checkpoint in an agent trace."""
    
    criteria: str
    points: float = 1.0
    description: Optional[str] = None


class CheckpointResult(BaseModel):
    """Result of evaluating a checkpoint criteria."""
    
    criteria: str
    points: float
    passed: bool
    score: float
    explanation: str


class TraceEvaluationResult(BaseModel):
    """Result of evaluating an agent trace."""
    
    trace_id: str
    checkpoint_results: List[CheckpointResult] = Field(default_factory=list)
    score: float = 0.0
    max_score: float = 0.0
    metadata: Dict[str, str] = Field(default_factory=dict)
    
    def __init__(self, **data):
        super().__init__(**data)
        if not self.checkpoint_results:
            return
        
        # Calculate score and max_score if not provided
        if self.score == 0.0 and self.max_score == 0.0:
            self.score = sum(result.score for result in self.checkpoint_results)
            self.max_score = sum(result.points for result in self.checkpoint_results)


class EvaluationCase(BaseModel):
    """A case for evaluating an agent trace."""
    
    llm_judge: str = "gpt-4-turbo"
    checkpoints: List[CheckpointCriteria] = Field(default_factory=list)
    metadata: Dict[str, str] = Field(default_factory=dict)
