"""OpenAI implementation for the any-agent library."""

import json
import time
import uuid
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

import openai
from rich.console import Console

from any_agent.agent import AgentConfig, TracingConfig
from any_agent.frameworks import AgentFramework
from any_agent.tracing.agent_trace import AgentTrace, CostInfo, Span, SpanType, TokenInfo

console = Console()


class OpenAIAgent:
    """OpenAI agent implementation."""
    
    def __init__(self, config: AgentConfig, tracing: TracingConfig):
        """Initialize the OpenAI agent.
        
        Args:
            config: Agent configuration
            tracing: Tracing configuration
        """
        self.config = config
        self.tracing = tracing
        self.tools = self._prepare_tools(config.tools)
    
    def _prepare_tools(self, tools: List[Callable]) -> List[Dict[str, Any]]:
        """Prepare tools for the OpenAI API.
        
        Args:
            tools: List of tool functions
            
        Returns:
            List of tool definitions for the OpenAI API
        """
        tool_defs = []
        
        for tool in tools:
            # Extract function name and docstring
            name = tool.__name__
            docstring = tool.__doc__ or ""
            
            # Create tool definition
            tool_def = {
                "type": "function",
                "function": {
                    "name": name,
                    "description": docstring.strip(),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "The search query"
                            }
                        },
                        "required": ["query"]
                    }
                }
            }
            
            tool_defs.append(tool_def)
        
        return tool_defs
    
    def run(self, prompt: str) -> AgentTrace:
        """Run the agent on a prompt.
        
        Args:
            prompt: Input prompt
            
        Returns:
            Agent trace
        """
        trace_id = str(uuid.uuid4())
        
        # Create the trace
        trace = AgentTrace(
            id=trace_id,
            framework=AgentFramework.OPENAI.name,
            model_id=self.config.model_id,
            prompt=prompt,
            final_output="",  # Will be populated later
        )
        
        # Prepare messages
        messages = []
        
        # Add system message if instructions are provided
        if self.config.instructions:
            messages.append({"role": "system", "content": self.config.instructions})
        
        # Add user message
        messages.append({"role": "user", "content": prompt})
        
        # Run the conversation
        try:
            # Create LLM call span
            llm_span = Span(
                id=str(uuid.uuid4()),
                type=SpanType.LLM_CALL,
                name="Initial LLM Call",
                start_time=datetime.now(),
            )
            
            # Call the OpenAI API
            response = openai.ChatCompletion.create(
                model=self.config.model_id,
                messages=messages,
                tools=self.tools if self.tools else None,
                **self.config.model_args
            )
            
            # Update LLM span
            llm_span.end_time = datetime.now()
            llm_span.metadata["tokens"] = {
                "input": response.usage.prompt_tokens,
                "output": response.usage.completion_tokens,
                "total": response.usage.total_tokens,
            }
            trace.add_span(llm_span)
            
            # Process response
            message = response.choices[0].message
            assistant_message = {"role": "assistant", "content": message.content}
            messages.append(assistant_message)
            
            # Handle tool calls if present
            if hasattr(message, "tool_calls") and message.tool_calls:
                for tool_call in message.tool_calls:
                    # Create tool execution span
                    tool_span = Span(
                        id=str(uuid.uuid4()),
                        parent_id=llm_span.id,
                        type=SpanType.TOOL_EXECUTION,
                        name=f"Tool: {tool_call.function.name}",
                        start_time=datetime.now(),
                    )
                    
                    # Parse arguments
                    args = json.loads(tool_call.function.arguments)
                    
                    # Find the tool function
                    tool_func = next((t for t in self.config.tools if t.__name__ == tool_call.function.name), None)
                    
                    if tool_func:
                        try:
                            # Execute the tool
                            tool_result = tool_func(**args)
                            
                            # Add tool result to messages
                            messages.append({
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "content": json.dumps(tool_result),
                            })
                            
                            # Update tool span
                            tool_span.metadata["args"] = args
                            tool_span.metadata["result"] = tool_result
                            tool_span.end_time = datetime.now()
                            trace.add_span(tool_span)
                            
                        except Exception as e:
                            # Handle tool execution error
                            error_message = f"Error executing tool {tool_call.function.name}: {str(e)}"
                            messages.append({
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "content": json.dumps({"error": error_message}),
                            })
                            
                            # Update tool span with error
                            tool_span.metadata["error"] = error_message
                            tool_span.end_time = datetime.now()
                            trace.add_span(tool_span)
                    else:
                        # Tool not found
                        error_message = f"Tool {tool_call.function.name} not found"
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps({"error": error_message}),
                        })
                        
                        # Update tool span with error
                        tool_span.metadata["error"] = error_message
                        tool_span.end_time = datetime.now()
                        trace.add_span(tool_span)
                
                # Make a follow-up call to get the final response
                follow_up_span = Span(
                    id=str(uuid.uuid4()),
                    type=SpanType.LLM_CALL,
                    name="Follow-up LLM Call",
                    start_time=datetime.now(),
                )
                
                follow_up_response = openai.ChatCompletion.create(
                    model=self.config.model_id,
                    messages=messages,
                    **self.config.model_args
                )
                
                # Update follow-up span
                follow_up_span.end_time = datetime.now()
                follow_up_span.metadata["tokens"] = {
                    "input": follow_up_response.usage.prompt_tokens,
                    "output": follow_up_response.usage.completion_tokens,
                    "total": follow_up_response.usage.total_tokens,
                }
                trace.add_span(follow_up_span)
                
                # Set final output
                final_message = follow_up_response.choices[0].message
                trace.final_output = final_message.content or ""
                
                # Calculate token usage
                input_tokens = response.usage.prompt_tokens + follow_up_response.usage.prompt_tokens
                output_tokens = response.usage.completion_tokens + follow_up_response.usage.completion_tokens
                total_tokens = response.usage.total_tokens + follow_up_response.usage.total_tokens
                
                # Calculate cost (approximate)
                input_cost = input_tokens * 0.00001  # $0.01 per 1K tokens
                output_cost = output_tokens * 0.00003  # $0.03 per 1K tokens
                total_cost = input_cost + output_cost
                
                # Set token and cost info
                trace.tokens = TokenInfo(
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    total_tokens=total_tokens,
                )
                
                trace.cost = CostInfo(
                    input_cost=input_cost,
                    output_cost=output_cost,
                    total_cost=total_cost,
                )
            else:
                # No tool calls, set final output directly
                trace.final_output = message.content or ""
                
                # Set token and cost info
                trace.tokens = TokenInfo(
                    input_tokens=response.usage.prompt_tokens,
                    output_tokens=response.usage.completion_tokens,
                    total_tokens=response.usage.total_tokens,
                )
                
                # Calculate cost (approximate)
                input_cost = response.usage.prompt_tokens * 0.00001  # $0.01 per 1K tokens
                output_cost = response.usage.completion_tokens * 0.00003  # $0.03 per 1K tokens
                total_cost = input_cost + output_cost
                
                trace.cost = CostInfo(
                    input_cost=input_cost,
                    output_cost=output_cost,
                    total_cost=total_cost,
                )
            
            # Print trace to console if enabled
            if self.tracing.console:
                console.print(f"[bold blue]Trace ID:[/bold blue] {trace.id}")
                console.print(f"[bold blue]Framework:[/bold blue] {trace.framework}")
                console.print(f"[bold blue]Model:[/bold blue] {trace.model_id}")
                console.print(f"[bold blue]Tokens:[/bold blue] {trace.tokens.total_tokens}")
                console.print(f"[bold blue]Cost:[/bold blue] ${trace.cost.total_cost:.6f}")
                console.print(f"[bold blue]Final Output:[/bold blue] {trace.final_output}")
            
            return trace
        
        except Exception as e:
            # Handle errors
            error_span = Span(
                id=str(uuid.uuid4()),
                type=SpanType.SYSTEM,
                name="Error",
                start_time=datetime.now(),
                end_time=datetime.now(),
                metadata={"error": str(e)},
            )
            trace.add_span(error_span)
            trace.final_output = f"Error: {str(e)}"
            
            if self.tracing.console:
                console.print(f"[bold red]Error:[/bold red] {str(e)}")
            
            return trace
    
    def exit(self) -> None:
        """Clean up resources used by the agent."""
        pass  # No cleanup needed for OpenAI agent
