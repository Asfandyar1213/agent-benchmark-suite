"""Haystack implementation for the any-agent library."""

from typing import Any, Dict, List, Optional

from haystack import Pipeline
from haystack.agents import Agent as HaystackAgent
from haystack.agents import Tool as HaystackTool
from haystack.nodes import PromptNode

from any_agent.agent import Agent, AgentConfig, MessageRole
from any_agent.tools.base import Tool, ToolResponse


class HaystackAgentWrapper(Agent):
    """Haystack agent implementation."""

    def __init__(self, config: AgentConfig):
        """Initialize a Haystack agent.
        
        Args:
            config: Agent configuration
        """
        super().__init__(config)
        
        # Map any-agent model IDs to Haystack models
        if "gpt" in config.model_id.lower():
            # OpenAI models
            prompt_node = PromptNode(
                model_name_or_path=config.model_id,
                api_key=config.api_key,
                model_kwargs={"temperature": 0.0}
            )
        else:
            # Could add support for other models here
            raise ValueError(f"Unsupported model: {config.model_id} for Haystack implementation")
        
        # Register tools
        self.haystack_tools = self._register_tools(config.tools or [])
        
        # Create Haystack agent
        self.agent = HaystackAgent(
            prompt_node=prompt_node,
            tools=self.haystack_tools
        )
        
        # Conversation history
        self.messages = []
    
    def _register_tools(self, tools: List[Tool]) -> List[HaystackTool]:
        """Convert any-agent tools to Haystack tools.
        
        Args:
            tools: List of any-agent tools
            
        Returns:
            List of Haystack tools
        """
        haystack_tools = []
        
        for tool in tools:
            # Create a wrapper function for the tool
            def tool_fn(**kwargs):
                return tool.execute(**kwargs).result
            
            # Create a Haystack tool
            haystack_tool = HaystackTool(
                name=tool.name,
                description=tool.description,
                pipeline_or_node=tool_fn
            )
            
            haystack_tools.append(haystack_tool)
        
        return haystack_tools
    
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
        
        # Update tools if provided
        if tools:
            self.haystack_tools = self._register_tools(tools)
            self.agent.tools = self.haystack_tools
        
        # Build context from conversation history
        context = "\n".join([
            f"{msg['role'].capitalize()}: {msg['content']}" 
            for msg in self.messages
        ])
        
        # Run the agent
        result = self.agent.run(query=query, context=context)
        response = result["answers"][0].answer if result.get("answers") else "I couldn't process that request."
        
        # Extract tool calls if they were executed
        # In a real implementation, we would extract actual tool calls from the result
        tool_results = []  # Simplified for now
        
        # Add response to conversation history
        self.add_message(response, MessageRole.ASSISTANT)
        
        return {
            "response": response,
            "tool_results": tool_results,
        }
    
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

Use these tools when appropriate to answer the user's question.
"""
