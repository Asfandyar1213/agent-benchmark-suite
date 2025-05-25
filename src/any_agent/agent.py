"""Core agent implementation for the any-agent library."""

import time
from typing import Any, Callable, Dict, List, Optional, Union

from pydantic import BaseModel, Field

from any_agent.frameworks import AgentFramework
from any_agent.tracing.agent_trace import AgentTrace


class TracingConfig(BaseModel):
    """Configuration for agent tracing."""
    
    enabled: bool = True
    console: bool = True
    save_to_file: bool = False
    output_dir: Optional[str] = None


class AgentConfig(BaseModel):
    """Configuration for an agent."""
    
    model_id: str
    model_args: Dict[str, Any] = Field(default_factory=dict)
    instructions: Optional[str] = None
    tools: List[Callable] = Field(default_factory=list)


class AnyAgent:
    """Unified interface for different agent frameworks."""
    
    @classmethod
    def create(
        cls,
        framework: AgentFramework,
        config: AgentConfig,
        tracing: Optional[TracingConfig] = None,
    ) -> "AnyAgent":
        """Create an agent for the specified framework.
        
        Args:
            framework: Agent framework to use
            config: Agent configuration
            tracing: Tracing configuration
            
        Returns:
            AnyAgent instance
        """
        if tracing is None:
            tracing = TracingConfig()
        
        agent = cls(framework, config, tracing)
        return agent
    
    def __init__(
        self,
        framework: AgentFramework,
        config: AgentConfig,
        tracing: TracingConfig,
    ):
        """Initialize the agent.
        
        Args:
            framework: Agent framework to use
            config: Agent configuration
            tracing: Tracing configuration
        """
        self.framework = framework
        self.config = config
        self.tracing = tracing
        self._implementation = self._create_implementation()
    
    def _create_implementation(self) -> Any:
        """Create the framework-specific implementation.
        
        Returns:
            Framework-specific agent implementation
        """
        if self.framework == AgentFramework.OPENAI:
            from any_agent.implementations.openai import OpenAIAgent
            return OpenAIAgent(self.config, self.tracing)
        
        elif self.framework == AgentFramework.LANGCHAIN:
            from any_agent.implementations.langchain import LangChainAgent
            return LangChainAgent(self.config, self.tracing)
        
        elif self.framework == AgentFramework.LLAMAINDEX:
            from any_agent.implementations.llamaindex import LlamaIndexAgent
            return LlamaIndexAgent(self.config, self.tracing)
        
        elif self.framework == AgentFramework.AUTOGEN:
            from any_agent.implementations.autogen import AutoGenAgent
            return AutoGenAgent(self.config, self.tracing)
        
        elif self.framework == AgentFramework.SEMANTIC_KERNEL:
            from any_agent.implementations.semantic_kernel import SemanticKernelAgent
            return SemanticKernelAgent(self.config, self.tracing)
        
        elif self.framework == AgentFramework.HAYSTACK:
            from any_agent.implementations.haystack import HaystackAgent
            return HaystackAgent(self.config, self.tracing)
        
        elif self.framework == AgentFramework.ANTHROPIC:
            from any_agent.implementations.anthropic import AnthropicAgent
            return AnthropicAgent(self.config, self.tracing)
        
        else:
            raise ValueError(f"Unsupported framework: {self.framework}")
    
    def run(self, prompt: str) -> AgentTrace:
        """Run the agent on a prompt.
        
        Args:
            prompt: Input prompt
            
        Returns:
            Agent trace
        """
        start_time = time.time()
        trace = self._implementation.run(prompt)
        end_time = time.time()
        
        # Add execution time to trace
        trace.execution_time = end_time - start_time
        
        return trace
    
    def exit(self) -> None:
        """Clean up resources used by the agent."""
        if hasattr(self._implementation, "exit"):
            self._implementation.exit()
