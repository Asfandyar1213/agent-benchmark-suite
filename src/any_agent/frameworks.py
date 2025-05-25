"""Agent framework definitions and utilities."""

from enum import Enum, auto
from typing import Dict, Optional


class AgentFramework(Enum):
    """Supported agent frameworks."""
    
    OPENAI = auto()
    LANGCHAIN = auto()
    LLAMAINDEX = auto()
    AUTOGEN = auto()
    SEMANTIC_KERNEL = auto()
    HAYSTACK = auto()
    ANTHROPIC = auto()
    
    @classmethod
    def from_string(cls, name: str) -> "AgentFramework":
        """Convert a string to an AgentFramework enum.
        
        Args:
            name: Name of the framework
            
        Returns:
            AgentFramework enum
            
        Raises:
            ValueError: If the name is not a valid framework
        """
        try:
            return cls[name.upper()]
        except KeyError:
            valid_frameworks = [f.name for f in cls]
            raise ValueError(f"Invalid framework: {name}. Valid frameworks: {', '.join(valid_frameworks)}")
    
    @property
    def display_name(self) -> str:
        """Get a display-friendly name for the framework."""
        name_map: Dict[AgentFramework, str] = {
            AgentFramework.OPENAI: "OpenAI",
            AgentFramework.LANGCHAIN: "LangChain",
            AgentFramework.LLAMAINDEX: "LlamaIndex",
            AgentFramework.AUTOGEN: "AutoGen",
            AgentFramework.SEMANTIC_KERNEL: "Semantic Kernel",
            AgentFramework.HAYSTACK: "Haystack",
            AgentFramework.ANTHROPIC: "Anthropic",
        }
        return name_map.get(self, self.name.capitalize())
