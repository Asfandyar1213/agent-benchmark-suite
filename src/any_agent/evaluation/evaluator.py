"""Evaluation implementation for agent benchmarking."""

import json
import os
from typing import Dict, List, Optional

import openai
from rich.console import Console

from any_agent.evaluation.schemas import (
    CheckpointCriteria,
    CheckpointResult,
    EvaluationCase,
    TraceEvaluationResult,
)
from any_agent.tracing.agent_trace import AgentTrace

console = Console()


def evaluate(
    evaluation_case: EvaluationCase,
    trace: AgentTrace,
) -> TraceEvaluationResult:
    """Evaluate an agent trace against a set of criteria.
    
    Args:
        evaluation_case: The evaluation case
        trace: The agent trace to evaluate
        
    Returns:
        Evaluation result
    """
    # Create a new evaluation result
    result = TraceEvaluationResult(
        trace_id=trace.id,
        metadata=evaluation_case.metadata,
    )
    
    # Evaluate each checkpoint
    for checkpoint in evaluation_case.checkpoints:
        checkpoint_result = evaluate_checkpoint(
            checkpoint=checkpoint,
            trace=trace,
            llm_judge=evaluation_case.llm_judge,
        )
        result.checkpoint_results.append(checkpoint_result)
    
    # Calculate overall score
    result.score = sum(cr.score for cr in result.checkpoint_results)
    result.max_score = sum(cr.points for cr in result.checkpoint_results)
    
    return result


def evaluate_checkpoint(
    checkpoint: CheckpointCriteria,
    trace: AgentTrace,
    llm_judge: str,
) -> CheckpointResult:
    """Evaluate a single checkpoint against an agent trace.
    
    Args:
        checkpoint: The checkpoint criteria
        trace: The agent trace to evaluate
        llm_judge: The LLM model to use for evaluation
        
    Returns:
        Checkpoint result
    """
    # Prepare the evaluation prompt
    prompt = f"""
You are evaluating an AI agent's response against a specific criterion.

CRITERION: {checkpoint.criteria}

AGENT INPUT: {trace.prompt}

AGENT OUTPUT: {trace.final_output}

Evaluate whether the agent's output satisfies the criterion. 
First, provide a brief explanation of your reasoning.
Then, conclude with a clear PASS or FAIL judgment.

Your response format:
Explanation: [your detailed reasoning]
Judgment: [PASS or FAIL]
"""
    
    # Call the LLM judge
    try:
        response = openai.ChatCompletion.create(
            model=llm_judge,
            messages=[
                {"role": "system", "content": "You are an objective evaluator of AI agent outputs."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.0,
        )
        evaluation_text = response.choices[0].message.content
    except Exception as e:
        console.print(f"[bold red]Error evaluating checkpoint: {e}[/bold red]")
        evaluation_text = f"Error: {str(e)}\nJudgment: FAIL"
    
    # Parse the evaluation result
    explanation = ""
    judgment = "FAIL"  # Default to fail
    
    for line in evaluation_text.split("\n"):
        if line.lower().startswith("explanation:"):
            explanation = line[len("explanation:"):].strip()
        elif line.lower().startswith("judgment:"):
            judgment_text = line[len("judgment:"):].strip().upper()
            if "PASS" in judgment_text:
                judgment = "PASS"
    
    # Create the checkpoint result
    passed = judgment == "PASS"
    score = checkpoint.points if passed else 0.0
    
    return CheckpointResult(
        criteria=checkpoint.criteria,
        points=checkpoint.points,
        passed=passed,
        score=score,
        explanation=explanation,
    )
