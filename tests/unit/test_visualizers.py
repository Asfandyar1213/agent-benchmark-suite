"""Unit tests for visualization components."""

import os
import tempfile
from pathlib import Path
from unittest import TestCase, mock

import pandas as pd
import pytest

from benchmark_suite.config import BenchmarkConfig, FrameworkConfig
from benchmark_suite.visualizers import (
    plot_accuracy_comparison,
    plot_cost_comparison,
    plot_time_comparison,
    plot_tool_usage,
    generate_report
)
from benchmark_suite.visualizers.html_report import HTMLReportGenerator
from any_agent.frameworks import AgentFramework


class TestVisualizers(TestCase):
    """Test case for visualization tools."""
    
    def setUp(self):
        """Set up test data."""
        # Create a sample DataFrame for testing
        self.df = pd.DataFrame({
            'framework': ['OpenAI', 'LangChain', 'LlamaIndex', 'OpenAI', 'LangChain'],
            'task_type': ['QA', 'QA', 'QA', 'Tool', 'Tool'],
            'score': [0.9, 0.8, 0.75, 0.85, 0.7],
            'total_cost': [0.02, 0.015, 0.01, 0.025, 0.018],
            'execution_time': [2.5, 3.2, 2.8, 3.0, 4.1],
            'num_tool_calls': [2, 3, 1, 4, 5]
        })
        
        # Create a sample config for testing
        self.config = BenchmarkConfig(
            name="Test Benchmark",
            description="Test benchmark for visualization",
            tasks=["qa_capitals", "tool_weather"],
            frameworks=[
                FrameworkConfig(framework=AgentFramework.OPENAI, model_id="gpt-4"),
                FrameworkConfig(framework=AgentFramework.LANGCHAIN, model_id="gpt-4")
            ],
            runs_per_task=2
        )
    
    def test_plot_accuracy_comparison(self):
        """Test accuracy comparison plot generation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = Path(temp_dir) / "accuracy.png"
            fig = plot_accuracy_comparison(self.df, output_file)
            
            # Check that the plot was created
            self.assertTrue(os.path.exists(output_file))
            self.assertIsNotNone(fig)
    
    def test_plot_cost_comparison(self):
        """Test cost comparison plot generation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = Path(temp_dir) / "cost.png"
            fig = plot_cost_comparison(self.df, output_file)
            
            # Check that the plot was created
            self.assertTrue(os.path.exists(output_file))
            self.assertIsNotNone(fig)
    
    def test_plot_time_comparison(self):
        """Test time comparison plot generation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = Path(temp_dir) / "time.png"
            fig = plot_time_comparison(self.df, output_file)
            
            # Check that the plot was created
            self.assertTrue(os.path.exists(output_file))
            self.assertIsNotNone(fig)
    
    def test_plot_tool_usage(self):
        """Test tool usage plot generation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = Path(temp_dir) / "tools.png"
            fig = plot_tool_usage(self.df, output_file)
            
            # Check that the plot was created
            self.assertTrue(os.path.exists(output_file))
            self.assertIsNotNone(fig)
    
    def test_generate_report(self):
        """Test basic report generation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            generate_report(self.df, output_dir)
            
            # Check that the report and its components were created
            self.assertTrue(os.path.exists(output_dir / "report.html"))
            self.assertTrue(os.path.exists(output_dir / "accuracy_comparison.png"))
            self.assertTrue(os.path.exists(output_dir / "cost_comparison.png"))
            self.assertTrue(os.path.exists(output_dir / "time_comparison.png"))
            self.assertTrue(os.path.exists(output_dir / "tool_usage.png"))
    
    @mock.patch('benchmark_suite.visualizers.html_report.plt')
    def test_html_report_generator(self, mock_plt):
        """Test the enhanced HTML report generator."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create the generator
            generator = HTMLReportGenerator(self.df, self.config, temp_dir)
            
            # Generate the report
            report_path = generator.generate()
            
            # Check that the report was created
            self.assertTrue(os.path.exists(report_path))
            
            # Check that the images directory was created
            images_dir = Path(temp_dir) / "images"
            self.assertTrue(os.path.exists(images_dir))
