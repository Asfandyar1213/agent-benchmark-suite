"""Visualization tools for benchmark results."""

from pathlib import Path
from typing import Dict, List, Optional, Union

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def plot_accuracy_comparison(df: pd.DataFrame, output_file: Optional[Path] = None) -> plt.Figure:
    """Plot accuracy comparison across frameworks.
    
    Args:
        df: DataFrame with benchmark results
        output_file: Path to save the plot (optional)
        
    Returns:
        Matplotlib figure
    """
    plt.figure(figsize=(12, 8))
    
    # Group by framework and task_type, calculate mean score
    grouped = df.groupby(['framework', 'task_type'])['score'].mean().reset_index()
    
    # Create the grouped bar chart
    ax = sns.barplot(x='framework', y='score', hue='task_type', data=grouped)
    
    plt.title('Accuracy Comparison Across Frameworks by Task Type', fontsize=16)
    plt.xlabel('Framework', fontsize=14)
    plt.ylabel('Average Score', fontsize=14)
    plt.ylim(0, 1.0)
    plt.xticks(rotation=45)
    plt.legend(title='Task Type')
    plt.tight_layout()
    
    if output_file:
        plt.savefig(output_file)
    
    return plt.gcf()


def plot_cost_comparison(df: pd.DataFrame, output_file: Optional[Path] = None) -> plt.Figure:
    """Plot cost comparison across frameworks.
    
    Args:
        df: DataFrame with benchmark results
        output_file: Path to save the plot (optional)
        
    Returns:
        Matplotlib figure
    """
    plt.figure(figsize=(12, 8))
    
    # Group by framework, calculate mean cost
    grouped = df.groupby('framework')['total_cost'].mean().reset_index()
    
    # Create the bar chart
    ax = sns.barplot(x='framework', y='total_cost', data=grouped)
    
    plt.title('Cost Comparison Across Frameworks', fontsize=16)
    plt.xlabel('Framework', fontsize=14)
    plt.ylabel('Average Cost ($)', fontsize=14)
    plt.xticks(rotation=45)
    
    # Add cost values on top of bars
    for i, p in enumerate(ax.patches):
        ax.annotate(f'${p.get_height():.4f}', 
                    (p.get_x() + p.get_width() / 2., p.get_height()),
                    ha='center', va='bottom')
    
    plt.tight_layout()
    
    if output_file:
        plt.savefig(output_file)
    
    return plt.gcf()


def plot_time_comparison(df: pd.DataFrame, output_file: Optional[Path] = None) -> plt.Figure:
    """Plot execution time comparison across frameworks.
    
    Args:
        df: DataFrame with benchmark results
        output_file: Path to save the plot (optional)
        
    Returns:
        Matplotlib figure
    """
    plt.figure(figsize=(12, 8))
    
    # Group by framework and task_type, calculate mean execution time
    grouped = df.groupby(['framework', 'task_type'])['execution_time'].mean().reset_index()
    
    # Create the grouped bar chart
    ax = sns.barplot(x='framework', y='execution_time', hue='task_type', data=grouped)
    
    plt.title('Execution Time Comparison Across Frameworks by Task Type', fontsize=16)
    plt.xlabel('Framework', fontsize=14)
    plt.ylabel('Average Execution Time (s)', fontsize=14)
    plt.xticks(rotation=45)
    plt.legend(title='Task Type')
    plt.tight_layout()
    
    if output_file:
        plt.savefig(output_file)
    
    return plt.gcf()


def plot_tool_usage(df: pd.DataFrame, output_file: Optional[Path] = None) -> plt.Figure:
    """Plot tool usage patterns across frameworks.
    
    Args:
        df: DataFrame with benchmark results
        output_file: Path to save the plot (optional)
        
    Returns:
        Matplotlib figure
    """
    plt.figure(figsize=(12, 8))
    
    # Group by framework, calculate mean tool calls
    grouped = df.groupby('framework')['num_tool_calls'].mean().reset_index()
    
    # Create the bar chart
    ax = sns.barplot(x='framework', y='num_tool_calls', data=grouped)
    
    plt.title('Tool Usage Comparison Across Frameworks', fontsize=16)
    plt.xlabel('Framework', fontsize=14)
    plt.ylabel('Average Number of Tool Calls', fontsize=14)
    plt.xticks(rotation=45)
    
    # Add values on top of bars
    for i, p in enumerate(ax.patches):
        ax.annotate(f'{p.get_height():.1f}', 
                    (p.get_x() + p.get_width() / 2., p.get_height()),
                    ha='center', va='bottom')
    
    plt.tight_layout()
    
    if output_file:
        plt.savefig(output_file)
    
    return plt.gcf()


def generate_report(df: pd.DataFrame, output_dir: Path) -> None:
    """Generate a comprehensive report with all visualizations.
    
    Args:
        df: DataFrame with benchmark results
        output_dir: Directory to save the report and visualizations
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Create visualizations
    plot_accuracy_comparison(df, output_dir / "accuracy_comparison.png")
    plot_cost_comparison(df, output_dir / "cost_comparison.png")
    plot_time_comparison(df, output_dir / "time_comparison.png")
    plot_tool_usage(df, output_dir / "tool_usage.png")
    
    # Generate HTML report
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Agent Framework Benchmark Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            h1 {{ color: #333; }}
            .section {{ margin-bottom: 30px; }}
            .figure {{ margin-bottom: 20px; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
            tr:nth-child(even) {{ background-color: #f9f9f9; }}
        </style>
    </head>
    <body>
        <h1>Agent Framework Benchmark Report</h1>
        
        <div class="section">
            <h2>Accuracy Comparison</h2>
            <div class="figure">
                <img src="accuracy_comparison.png" alt="Accuracy Comparison" style="max-width: 100%;">
            </div>
        </div>
        
        <div class="section">
            <h2>Cost Comparison</h2>
            <div class="figure">
                <img src="cost_comparison.png" alt="Cost Comparison" style="max-width: 100%;">
            </div>
        </div>
        
        <div class="section">
            <h2>Execution Time Comparison</h2>
            <div class="figure">
                <img src="time_comparison.png" alt="Time Comparison" style="max-width: 100%;">
            </div>
        </div>
        
        <div class="section">
            <h2>Tool Usage Comparison</h2>
            <div class="figure">
                <img src="tool_usage.png" alt="Tool Usage" style="max-width: 100%;">
            </div>
        </div>
        
        <div class="section">
            <h2>Summary Statistics</h2>
            <table>
                <tr>
                    <th>Framework</th>
                    <th>Avg Score</th>
                    <th>Avg Cost</th>
                    <th>Avg Time (s)</th>
                    <th>Avg Tool Calls</th>
                </tr>
                {generate_summary_table_rows(df)}
            </table>
        </div>
    </body>
    </html>
    """
    
    with open(output_dir / "report.html", "w") as f:
        f.write(html_content)


def generate_summary_table_rows(df: pd.DataFrame) -> str:
    """Generate HTML table rows for summary statistics.
    
    Args:
        df: DataFrame with benchmark results
        
    Returns:
        HTML string with table rows
    """
    summary = df.groupby('framework').agg({
        'score': 'mean',
        'total_cost': 'mean',
        'execution_time': 'mean',
        'num_tool_calls': 'mean',
    }).reset_index()
    
    rows = ""
    for _, row in summary.iterrows():
        rows += f"""
        <tr>
            <td>{row['framework']}</td>
            <td>{row['score']:.2f}</td>
            <td>${row['total_cost']:.4f}</td>
            <td>{row['execution_time']:.2f}</td>
            <td>{row['num_tool_calls']:.1f}</td>
        </tr>
        """
    
    return rows 