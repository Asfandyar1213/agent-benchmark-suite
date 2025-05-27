"""Semantic Kernel implementation for the any-agent library."""

import json
from typing import Any, Dict, List, Optional

import semantic_kernel as sk
from semantic_kernel.connectors.ai.open_ai import (
    OpenAIChatCompletion,
    OpenAITextEmbedding,
)
from semantic_kernel.memory import VolatileMemoryStore

from any_agent.agent import Agent, AgentConfig, MessageRole
from any_agent.tools.base import Tool, ToolResponse


class SemanticKernelAgent(Agent):
    """Semantic Kernel agent implementation."""

    def __init__(self, config: AgentConfig):
        """Initialize a Semantic Kernel agent.
        
        Args:
            config: Agent configuration
        """
        super().__init__(config)
        self.kernel = sk.Kernel()
        
        # Configure AI service
        if "gpt" in config.model_id.lower() or "text-embedding" in config.model_id.lower():
            # OpenAI models
            self.kernel.add_text_completion_service(
                service_id="default",
                service=OpenAIChatCompletion(
                    ai_model_id=config.model_id,
                    api_key=config.api_key,
                )
            )
            # Add embedding service if needed
            self.kernel.add_text_embedding_generation_service(
                service_id="default-embedding",
                service=OpenAITextEmbedding(
                    ai_model_id="text-embedding-ada-002",
                    api_key=config.api_key,
                )
            )
        else:
            # Could add other model providers here (Anthropic, Cohere, etc.)
            raise ValueError(f"Unsupported model: {config.model_id} for Semantic Kernel implementation")
        
        # Set up memory
        self.memory_store = VolatileMemoryStore()
        self.memory = self.kernel.register_memory_store(self.memory_store)
        
        # Register tools as kernel functions
        self.register_tools(config.tools or [])
        
        # Conversation history
        self.messages = []

    def register_tools(self, tools: List[Tool]) -> None:
        """Register tools as semantic functions in the kernel.
        
        Args:
            tools: List of tools to register
        """
        for tool in tools:
            # Create a native function to wrap the tool
            @sk.kernel_function(
                name=tool.name,
                description=tool.description,
            )
            def tool_function(
                context: sk.SKContext, 
                **kwargs
            ) -> str:
                tool_result = tool.execute(**kwargs)
                return json.dumps(tool_result.result)
            
            # Register the function with the kernel
            self.kernel.add_native_function(tool_function)
    
    def add_message(self, content: str, role: MessageRole) -> None:
        """Add a message to the conversation history.
        
        Args:
            content: Message content
            role: Message role
        """
        self.messages.append({"role": role.value, "content": content})
    
    async def process(
        self, 
        query: str, 
        tools: Optional[List[Tool]] = None
    ) -> Dict[str, Any]:
        """Process a query using the agent.
        
        Args:
            query: User query
            tools: Optional list of tools to use for this query
            
        Returns:
            Agent response
        """
        # Add user query to history
        self.add_message(query, MessageRole.USER)
        
        # Register any new tools
        if tools:
            self.register_tools(tools)
        
        # Create the system prompt
        system_prompt = self.build_system_prompt(tools or [])
        
        # Prepare the chat prompt
        chat_prompt = sk.ChatPromptTemplate(
            "chat-template",
            sk.PromptTemplateConfig.from_dict({
                "completion": {"max_tokens": 1000, "temperature": 0},
                "schema": 1
            })
        )
        
        # Add system message
        chat_prompt.add_system_message(system_prompt)
        
        # Add conversation history
        for msg in self.messages:
            if msg["role"] == "user":
                chat_prompt.add_user_message(msg["content"])
            elif msg["role"] == "assistant":
                chat_prompt.add_assistant_message(msg["content"])
        
        # Get response
        prompt_execution = await self.kernel.invoke_prompt_template_async(
            chat_prompt, self.kernel.create_new_context()
        )
        response = prompt_execution.result
        
        # Extract tool calls if present
        tool_results = []
        if tools:
            # Parse and execute tool calls if they exist
            tool_results = self._process_tool_calls_from_response(response, tools)
        
        # Add response to conversation history
        self.add_message(response, MessageRole.ASSISTANT)
        
        return {
            "response": response,
            "tool_results": tool_results,
        }
        
    def _process_tool_calls_from_response(
        self, 
        response: str, 
        tools: List[Tool]
    ) -> List[ToolResponse]:
        """Process tool calls from agent response.
        
        Args:
            response: Agent response text
            tools: Available tools
            
        Returns:
            List of tool responses
        """
        tool_results = []
        # In a real implementation, we would parse function calls from the response
        # This is a simplified version as the exact format depends on the Semantic Kernel version
        
        # For now, we'll return an empty list as the actual implementation
        # would require knowing the exact format of tool calls in the response
        return tool_results
    
    def build_system_prompt(self, tools: List[Tool]) -> str:
        """Build a system prompt with available tools.
        
        Args:
            tools: Available tools
            
        Returns:
            System prompt
        """
        if not tools:
            return "You are a helpful assistant."
        
        tools_str = "\n".join([
            f"- {tool.name}: {tool.description}" for tool in tools
        ])
        
        return f"""You are a helpful assistant with access to the following tools:

{tools_str}

To use a tool, respond using the format:
<tool>
{{
  "name": "tool_name",
  "parameters": {{
    "param1": "value1",
    "param2": "value2"
  }}
}}
</tool>

Provide a clear and concise response to the user's query.
"""
