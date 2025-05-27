"""Integration tests for framework implementations."""

import os
import unittest
from unittest import mock

import pytest

from any_agent.agent import AgentConfig, MessageRole
from any_agent.frameworks import AgentFramework
from any_agent.implementations.openai import OpenAIAgent
from any_agent.implementations.langchain import LangChainAgent
from any_agent.implementations.llamaindex import LlamaIndexAgent
from any_agent.implementations.autogen import AutoGenAgent
from any_agent.implementations.semantic_kernel import SemanticKernelAgent
from any_agent.implementations.haystack import HaystackAgentWrapper
from any_agent.implementations.anthropic import AnthropicClaudeAgent


@pytest.mark.integration
class TestFrameworkImplementations(unittest.TestCase):
    """Integration tests for framework implementations."""
    
    def setUp(self):
        """Set up test environment."""
        # Mock API keys for testing
        self.api_keys = {
            "openai": "test-openai-key",
            "anthropic": "test-anthropic-key"
        }
        
        # Basic configuration for testing
        self.config = AgentConfig(
            model_id="gpt-4",
            api_key=self.api_keys["openai"],
            tools=[]
        )
        
        self.anthropic_config = AgentConfig(
            model_id="claude-3-opus-20240229",
            api_key=self.api_keys["anthropic"],
            tools=[]
        )
    
    @mock.patch('openai.ChatCompletion.create')
    def test_openai_agent(self, mock_chat_completion):
        """Test OpenAI agent implementation."""
        # Mock the OpenAI API response
        mock_chat_completion.return_value = {
            "choices": [
                {
                    "message": {
                        "role": "assistant",
                        "content": "This is a test response from OpenAI."
                    }
                }
            ]
        }
        
        # Create an OpenAI agent
        agent = OpenAIAgent(self.config)
        
        # Add a test message
        agent.add_message("Hello, world!", MessageRole.USER)
        
        # Process the message
        response = agent.process("What is the capital of France?")
        
        # Check the response
        self.assertIn("response", response)
        self.assertEqual(response["response"], "This is a test response from OpenAI.")
    
    @mock.patch('langchain.chat_models.ChatOpenAI')
    def test_langchain_agent(self, mock_chat_model):
        """Test LangChain agent implementation."""
        # Set up the mock
        mock_chat_instance = mock.MagicMock()
        mock_chat_model.return_value = mock_chat_instance
        mock_chat_instance.predict.return_value = "This is a test response from LangChain."
        
        # Create a LangChain agent
        agent = LangChainAgent(self.config)
        
        # Add a test message
        agent.add_message("Hello, world!", MessageRole.USER)
        
        # Process the message
        response = agent.process("What is the capital of France?")
        
        # Check the response
        self.assertIn("response", response)
        self.assertEqual(response["response"], "This is a test response from LangChain.")
    
    @mock.patch('llama_index.ServiceContext')
    @mock.patch('llama_index.LLMPredictor')
    def test_llamaindex_agent(self, mock_llm_predictor, mock_service_context):
        """Test LlamaIndex agent implementation."""
        # Set up the mocks
        mock_llm_instance = mock.MagicMock()
        mock_llm_predictor.return_value = mock_llm_instance
        mock_service_context_instance = mock.MagicMock()
        mock_service_context.from_defaults.return_value = mock_service_context_instance
        
        # Create a LlamaIndex agent
        agent = LlamaIndexAgent(self.config)
        
        # Mock the query engine's response
        agent.query_engine = mock.MagicMock()
        agent.query_engine.query.return_value.response = "This is a test response from LlamaIndex."
        
        # Add a test message
        agent.add_message("Hello, world!", MessageRole.USER)
        
        # Process the message
        response = agent.process("What is the capital of France?")
        
        # Check the response
        self.assertIn("response", response)
        self.assertEqual(response["response"], "This is a test response from LlamaIndex.")
    
    @mock.patch('autogen.AssistantAgent')
    def test_autogen_agent(self, mock_assistant_agent):
        """Test AutoGen agent implementation."""
        # Set up the mock
        mock_agent_instance = mock.MagicMock()
        mock_assistant_agent.return_value = mock_agent_instance
        
        # Create an AutoGen agent
        agent = AutoGenAgent(self.config)
        
        # Mock the initiate_chat method
        agent._initiate_chat = mock.MagicMock()
        agent._initiate_chat.return_value = "This is a test response from AutoGen."
        
        # Add a test message
        agent.add_message("Hello, world!", MessageRole.USER)
        
        # Process the message
        response = agent.process("What is the capital of France?")
        
        # Check the response
        self.assertIn("response", response)
        self.assertEqual(response["response"], "This is a test response from AutoGen.")
    
    @mock.patch('semantic_kernel.Kernel')
    def test_semantic_kernel_agent(self, mock_kernel):
        """Test Semantic Kernel agent implementation."""
        # Set up the mock
        mock_kernel_instance = mock.MagicMock()
        mock_kernel.return_value = mock_kernel_instance
        
        # Create a Semantic Kernel agent
        agent = SemanticKernelAgent(self.config)
        
        # Mock the invoke_prompt_template_async method
        context = mock.MagicMock()
        mock_kernel_instance.create_new_context.return_value = context
        mock_kernel_instance.invoke_prompt_template_async.return_value.result = "This is a test response from Semantic Kernel."
        
        # Add a test message
        agent.add_message("Hello, world!", MessageRole.USER)
        
        # Process the message
        response = agent.process("What is the capital of France?")
        
        # Check the response
        self.assertIn("response", response)
        self.assertEqual(response["response"], "This is a test response from Semantic Kernel.")
    
    @mock.patch('haystack.agents.Agent')
    @mock.patch('haystack.nodes.PromptNode')
    def test_haystack_agent(self, mock_prompt_node, mock_agent):
        """Test Haystack agent implementation."""
        # Set up the mocks
        mock_prompt_node_instance = mock.MagicMock()
        mock_prompt_node.return_value = mock_prompt_node_instance
        mock_agent_instance = mock.MagicMock()
        mock_agent.return_value = mock_agent_instance
        
        # Create a Haystack agent
        agent = HaystackAgentWrapper(self.config)
        
        # Mock the agent's run method
        mock_agent_instance.run.return_value = {
            "answers": [mock.MagicMock(answer="This is a test response from Haystack.")]
        }
        
        # Add a test message
        agent.add_message("Hello, world!", MessageRole.USER)
        
        # Process the message
        response = agent.process("What is the capital of France?")
        
        # Check the response
        self.assertIn("response", response)
        self.assertEqual(response["response"], "This is a test response from Haystack.")
    
    @mock.patch('anthropic.Anthropic')
    def test_anthropic_agent(self, mock_anthropic):
        """Test Anthropic Claude agent implementation."""
        # Set up the mock
        mock_anthropic_instance = mock.MagicMock()
        mock_anthropic.return_value = mock_anthropic_instance
        
        # Mock the messages.create method
        mock_content = mock.MagicMock()
        mock_content.text = "This is a test response from Anthropic Claude."
        mock_anthropic_instance.messages.create.return_value.content = [mock_content]
        
        # Create an Anthropic Claude agent
        agent = AnthropicClaudeAgent(self.anthropic_config)
        
        # Add a test message
        agent.add_message("Hello, world!", MessageRole.USER)
        
        # Process the message
        response = agent.process("What is the capital of France?")
        
        # Check the response
        self.assertIn("response", response)
        self.assertEqual(response["response"], "This is a test response from Anthropic Claude.")
