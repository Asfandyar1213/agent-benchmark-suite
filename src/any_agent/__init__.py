"""Any-Agent: A unified interface for working with different agent frameworks."""

from enum import Enum
from typing import Any, Dict, List, Optional, Union

from any_agent.agent import AgentConfig, AnyAgent, TracingConfig
from any_agent.frameworks import AgentFramework

__version__ = "0.1.0"

__all__ = [
    "AgentConfig",
    "AgentFramework",
    "AnyAgent",
    "TracingConfig",
]
