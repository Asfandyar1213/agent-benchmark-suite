"""Anthropic Claude implementation for the any-agent library."""

import json
import re
from typing import Any, Dict, List, Optional, Tuple

import anthropic

from any_agent.agent import Agent, AgentConfig, MessageRole
from any_agent.tools.base import Tool, ToolResponse


class AnthropicClaudeAgent(Agent):
    """Anthropic Claude agent implementation."""

    def __init__(self, config: AgentConfig):
        """Initialize an Anthropic Claude agent.
        
        Args:
            config: Agent configuration
        """
        super().__init__(config)
        
        # Initialize Anthropic client
        self.client = anthropic.Anthropic(api_key=config.api_key)
        
        # Map any-agent model IDs to Anthropic models
        if "claude" in config.model_id.lower():
            self.model = config.model_id
        else:
            # Default to Claude 3 Opus if model ID not specified correctly
            self.model = "claude-3-opus-20240229"
        
        # Store available tools
        self.tools = config.tools or []
        
        # Conversation history
        self.messages = []
    
    def add_message(self, content: str, role: MessageRole) -> None:
        """Add a message to the conversation history.
        
        Args:
            content: Message content
            role: Message role
        """
        # Map any-agent roles to Anthropic roles
        role_map = {
            MessageRole.USER: anthropic.HUMAN_ROLE,
            MessageRole.ASSISTANT: anthropic.AI_ROLE,
            MessageRole.SYSTEM: "system"  # Anthropic uses a different approach for system
        }
        
        self.messages.append({"role": role_map.get(role, anthropic.HUMAN_ROLE), "content": content})
    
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
        # Update tools if provided
        if tools:
            self.tools = tools
        
        # Add user query to history
        self.add_message(query, MessageRole.USER)
        
        # Prepare messages for the API call
        anthropic_messages = []
        system_prompt = None
        
        for msg in self.messages:
            if msg["role"] == "system":
                system_prompt = msg["content"]
            else:
                anthropic_messages.append({"role": msg["role"], "content": msg["content"]})
        
        # If no system prompt, build one with the tools
        if not system_prompt:
            system_prompt = self.build_system_prompt(self.tools)
        
        # Format tools for Claude
        tool_specs = self._format_tools_for_claude(self.tools)
        
        # Call the Anthropic API
        response = self.client.messages.create(
            model=self.model,
            messages=anthropic_messages,
            system=system_prompt,
            tools=tool_specs if tool_specs else None,
            max_tokens=1024,
            temperature=0
        )
        
        assistant_response = response.content[0].text
        
        # Process tool calls if present
        tool_results = []
        if self.tools and response.tool_use:
            tool_results = self._process_tool_calls(response.tool_use)
        
        # Add assistant response to history
        self.add_message(assistant_response, MessageRole.ASSISTANT)
        
        return {
            "response": assistant_response,
            "tool_results": tool_results,
        }
    
    def _format_tools_for_claude(self, tools: List[Tool]) -> List[Dict[str, Any]]:
        """Format tools in Claude's expected format.
        
        Args:
            tools: List of tools
            
        Returns:
            List of tool specifications in Claude's format
        """
        if not tools:
            return []
        
        tool_specs = []
        
        for tool in tools:
            # Convert tool parameter information
            parameters = {
                "type": "object",
                "properties": {},
                "required": []
            }
            
            # In a real implementation, we would parse the tool's parameter schema
            # This is simplified for now
            for param_name, param_info in getattr(tool, "parameters", {}).items():
                parameters["properties"][param_name] = {
                    "type": param_info.get("type", "string"),
                    "description": param_info.get("description", "")
                }
                if param_info.get("required", False):
                    parameters["required"].append(param_name)
            
            tool_specs.append({
                "name": tool.name,
                "description": tool.description,
                "input_schema": parameters
            })
        
        return tool_specs
    
    def _process_tool_calls(self, tool_use: Dict[str, Any]) -> List[ToolResponse]:
        """Process tool calls from Claude's response.
        
        Args:
            tool_use: Tool use information from Claude
            
        Returns:
            List of tool responses
        """
        tool_results = []
        
        # Find the matching tool
        for tool_call in tool_use:
            tool_name = tool_call.get("name")
            tool_params = tool_call.get("input", {})
            
            matching_tools = [t for t in self.tools if t.name == tool_name]
            if matching_tools:
                tool = matching_tools[0]
                try:
                    # Execute the tool
                    result = tool.execute(**tool_params)
                    tool_results.append(result)
                except Exception as e:
                    # Handle tool execution errors
                    error_response = ToolResponse(
                        tool_name=tool_name,
                        success=False,
                        result=f"Error executing tool: {str(e)}"
                    )
                    tool_results.append(error_response)
        
        return tool_results
    
    def build_system_prompt(self, tools: List[Tool]) -> str:
        """Build a system prompt with available tools.
        
        Args:
            tools: Available tools
            
        Returns:
            System prompt
        """
        if not tools:
            return "You are Claude, a helpful AI assistant created by Anthropic."
        
        tools_str = "\n".join([
            f"- {tool.name}: {tool.description}" for tool in tools
        ])
        
        return f"""You are Claude, a helpful AI assistant created by Anthropic. You have access to the following tools:

{tools_str}

When you need to use a tool, use the <tool></tool> XML tags and specify the tool name and parameters.
Provide a clear and concise response to the user's query.
"""
