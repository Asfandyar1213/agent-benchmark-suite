"""Evaluation modules for benchmarking results."""

from typing import Dict, List, Optional, Union

from any_agent.evaluation import EvaluationCase, evaluate
from any_agent.evaluation.schemas import CheckpointCriteria, TraceEvaluationResult
from any_agent.tracing.agent_trace import AgentTrace

from benchmark_suite.config import TaskConfig


def evaluate_trace(trace: AgentTrace, task: TaskConfig, model_id: str = "gpt-4-turbo") -> TraceEvaluationResult:
    """Evaluate an agent trace against a task's criteria.
    
    Args:
        trace: The agent trace to evaluate
        task: The task configuration
        model_id: The model ID to use for evaluation
        
    Returns:
        Evaluation result
    """
    # Convert task evaluation criteria to checkpoint criteria
    checkpoints = [
        CheckpointCriteria(
            criteria=criterion["criteria"],
            points=criterion["points"],
        )
        for criterion in task.evaluation_criteria
    ]
    
    # Create evaluation case
    case = EvaluationCase(
        llm_judge=model_id,
        checkpoints=checkpoints,
    )
    
    # Evaluate trace
    result = evaluate(
        evaluation_case=case,
        trace=trace,
    )
    
    return result


def calculate_metrics(results: List[TraceEvaluationResult]) -> Dict[str, Union[float, int]]:
    """Calculate metrics from a list of evaluation results.
    
    Args:
        results: List of evaluation results
        
    Returns:
        Dictionary of metrics
    """
    if not results:
        return {}
    
    total_score = sum(result.score for result in results)
    avg_score = total_score / len(results)
    
    # Count passed criteria
    total_criteria = 0
    passed_criteria = 0
    for result in results:
        for checkpoint_result in result.checkpoint_results:
            total_criteria += 1
            if checkpoint_result.passed:
                passed_criteria += 1
    
    criteria_pass_rate = passed_criteria / total_criteria if total_criteria > 0 else 0
    
    return {
        "avg_score": avg_score,
        "criteria_pass_rate": criteria_pass_rate,
        "total_evaluations": len(results),
        "total_criteria": total_criteria,
        "passed_criteria": passed_criteria,
    } 