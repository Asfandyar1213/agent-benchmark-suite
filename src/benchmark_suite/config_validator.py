"""Configuration validator for benchmark suite."""

import os
from typing import Dict, List, Optional, Union

from pydantic import BaseModel, Field, root_validator, validator

from any_agent.frameworks import AgentFramework
from benchmark_suite.config import BenchmarkConfig, FrameworkConfig
from benchmark_suite.tasks import list_tasks


class ValidationError(Exception):
    """Raised when a configuration is invalid."""
    pass


class ConfigValidator:
    """Validates benchmark configurations."""
    
    @staticmethod
    def validate(config: BenchmarkConfig) -> Dict[str, List[str]]:
        """Validate a benchmark configuration.
        
        Args:
            config: Benchmark configuration to validate
            
        Returns:
            Dictionary mapping validation categories to lists of error messages.
            An empty dictionary means the configuration is valid.
            
        Example:
            {
                "tasks": ["Task 'invalid_task' does not exist"],
                "frameworks": ["Model ID is required for framework OpenAI"]
            }
        """
        errors = {}
        
        # Validate tasks
        task_errors = ConfigValidator._validate_tasks(config.tasks)
        if task_errors:
            errors["tasks"] = task_errors
        
        # Validate frameworks
        framework_errors = ConfigValidator._validate_frameworks(config.frameworks)
        if framework_errors:
            errors["frameworks"] = framework_errors
        
        # Validate API keys
        api_key_errors = ConfigValidator._validate_api_keys(config.frameworks)
        if api_key_errors:
            errors["api_keys"] = api_key_errors
        
        # Validate runs_per_task
        if config.runs_per_task < 1:
            errors["general"] = errors.get("general", [])
            errors["general"].append(f"runs_per_task must be at least 1, got {config.runs_per_task}")
        
        return errors
    
    @staticmethod
    def _validate_tasks(tasks: List[str]) -> List[str]:
        """Validate task IDs.
        
        Args:
            tasks: List of task IDs to validate
            
        Returns:
            List of error messages, empty if valid
        """
        errors = []
        available_tasks = list_tasks()
        
        if not tasks:
            errors.append("No tasks specified")
            return errors
        
        for task_id in tasks:
            if task_id not in available_tasks:
                errors.append(f"Task '{task_id}' does not exist")
        
        return errors
    
    @staticmethod
    def _validate_frameworks(frameworks: List[FrameworkConfig]) -> List[str]:
        """Validate framework configurations.
        
        Args:
            frameworks: List of framework configurations to validate
            
        Returns:
            List of error messages, empty if valid
        """
        errors = []
        
        if not frameworks:
            errors.append("No frameworks specified")
            return errors
        
        for fw_config in frameworks:
            if not fw_config.model_id:
                errors.append(f"Model ID is required for framework {fw_config.framework.display_name}")
        
        return errors
    
    @staticmethod
    def _validate_api_keys(frameworks: List[FrameworkConfig]) -> List[str]:
        """Validate that required API keys are present in environment variables.
        
        Args:
            frameworks: List of framework configurations to validate
            
        Returns:
            List of error messages, empty if valid
        """
        errors = []
        framework_to_api_key = {
            AgentFramework.OPENAI: "OPENAI_API_KEY",
            AgentFramework.ANTHROPIC: "ANTHROPIC_API_KEY",
        }
        
        checked_keys = set()
        for fw_config in frameworks:
            key_name = framework_to_api_key.get(fw_config.framework)
            if key_name and key_name not in checked_keys:
                checked_keys.add(key_name)
                if not os.environ.get(key_name):
                    errors.append(f"API key for {fw_config.framework.display_name} not found in environment variables (set {key_name})")
        
        return errors


def validate_config(config: BenchmarkConfig) -> None:
    """Validate a benchmark configuration and raise an exception if invalid.
    
    Args:
        config: Benchmark configuration to validate
        
    Raises:
        ValidationError: If the configuration is invalid
    """
    errors = ConfigValidator.validate(config)
    if errors:
        error_messages = []
        for category, messages in errors.items():
            error_messages.append(f"{category.capitalize()} errors:")
            for msg in messages:
                error_messages.append(f"  - {msg}")
        
        raise ValidationError("\n".join(error_messages))
