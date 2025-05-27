"""Streamlit dashboard for visualizing benchmark results in real-time."""

import os
import glob
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.figure import Figure

from benchmark_suite.config import BenchmarkConfig
from benchmark_suite.visualizers.html_report import HTMLReportGenerator


def load_results(results_dir: str = "data/results") -> List[str]:
    """Load available result files.
    
    Args:
        results_dir: Directory containing result files
        
    Returns:
        List of result file paths
    """
    result_files = glob.glob(os.path.join(results_dir, "*.csv"))
    return sorted(result_files, key=os.path.getmtime, reverse=True)


def load_results_data(file_path: str) -> pd.DataFrame:
    """Load results data from a CSV file.
    
    Args:
        file_path: Path to CSV file
        
    Returns:
        DataFrame containing results data
    """
    return pd.read_csv(file_path)


def plot_accuracy_by_framework(df: pd.DataFrame) -> Figure:
    """Plot accuracy by framework.
    
    Args:
        df: DataFrame containing results data
        
    Returns:
        Matplotlib figure
    """
    plt.figure(figsize=(10, 6))
    sns.barplot(x="framework", y="accuracy", data=df)
    plt.title("Accuracy by Framework")
    plt.xlabel("Framework")
    plt.ylabel("Accuracy (%)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    return plt.gcf()


def plot_execution_time_by_framework(df: pd.DataFrame) -> Figure:
    """Plot execution time by framework.
    
    Args:
        df: DataFrame containing results data
        
    Returns:
        Matplotlib figure
    """
    plt.figure(figsize=(10, 6))
    sns.barplot(x="framework", y="execution_time", data=df)
    plt.title("Execution Time by Framework")
    plt.xlabel("Framework")
    plt.ylabel("Time (seconds)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    return plt.gcf()


def plot_cost_by_framework(df: pd.DataFrame) -> Figure:
    """Plot cost by framework.
    
    Args:
        df: DataFrame containing results data
        
    Returns:
        Matplotlib figure
    """
    plt.figure(figsize=(10, 6))
    sns.barplot(x="framework", y="cost", data=df)
    plt.title("Cost by Framework")
    plt.xlabel("Framework")
    plt.ylabel("Cost (USD)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    return plt.gcf()


def plot_task_performance(df: pd.DataFrame) -> Figure:
    """Plot task performance by framework.
    
    Args:
        df: DataFrame containing results data
        
    Returns:
        Matplotlib figure
    """
    plt.figure(figsize=(12, 8))
    sns.barplot(x="task", y="accuracy", hue="framework", data=df)
    plt.title("Task Performance by Framework")
    plt.xlabel("Task")
    plt.ylabel("Accuracy (%)")
    plt.xticks(rotation=45)
    plt.legend(title="Framework", bbox_to_anchor=(1.05, 1), loc="upper left")
    plt.tight_layout()
    return plt.gcf()


def main():
    """Main dashboard application."""
    st.set_page_config(
        page_title="Agent Benchmark Dashboard",
        page_icon="📊",
        layout="wide",
    )
    
    st.title("Agent Framework Benchmark Dashboard")
    st.markdown(
        """
        This dashboard visualizes the results of benchmarking various agent frameworks
        across different tasks. Select a results file to view the analysis.
        """
    )
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", ["Dashboard", "Compare Frameworks", "Task Analysis", "Generate Report"])
    
    # Load available result files
    result_files = load_results()
    if not result_files:
        st.warning("No result files found. Run benchmarks first.")
        return
    
    selected_file = st.sidebar.selectbox(
        "Select Results File",
        result_files,
        format_func=lambda x: os.path.basename(x),
    )
    
    # Load data
    df = load_results_data(selected_file)
    
    # Dashboard
    if page == "Dashboard":
        st.header("Benchmark Overview")
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Frameworks", df["framework"].nunique())
        
        with col2:
            st.metric("Total Tasks", df["task"].nunique())
        
        with col3:
            st.metric("Best Framework (Accuracy)", df.groupby("framework")["accuracy"].mean().idxmax())
        
        with col4:
            st.metric("Most Cost-Effective", df.groupby("framework")["cost"].mean().idxmin())
        
        # Overall charts
        st.subheader("Accuracy by Framework")
        st.pyplot(plot_accuracy_by_framework(df))
        
        st.subheader("Execution Time by Framework")
        st.pyplot(plot_execution_time_by_framework(df))
        
        st.subheader("Cost by Framework")
        st.pyplot(plot_cost_by_framework(df))
    
    # Compare Frameworks
    elif page == "Compare Frameworks":
        st.header("Framework Comparison")
        
        # Select frameworks to compare
        frameworks = sorted(df["framework"].unique())
        selected_frameworks = st.multiselect(
            "Select Frameworks to Compare",
            frameworks,
            default=frameworks[:2] if len(frameworks) > 1 else frameworks,
        )
        
        if not selected_frameworks:
            st.warning("Please select at least one framework.")
            return
        
        # Filter data
        filtered_df = df[df["framework"].isin(selected_frameworks)]
        
        # Comparison metrics
        st.subheader("Comparison Metrics")
        
        comparison_df = filtered_df.groupby("framework").agg({
            "accuracy": "mean",
            "execution_time": "mean",
            "cost": "mean",
        }).reset_index()
        
        st.dataframe(comparison_df.style.format({
            "accuracy": "{:.2f}%",
            "execution_time": "{:.2f} sec",
            "cost": "${:.4f}",
        }))
        
        # Comparison charts
        st.subheader("Performance Comparison")
        
        fig, axes = plt.subplots(1, 3, figsize=(18, 6))
        
        # Accuracy
        sns.barplot(x="framework", y="accuracy", data=comparison_df, ax=axes[0])
        axes[0].set_title("Accuracy")
        axes[0].set_xlabel("Framework")
        axes[0].set_ylabel("Accuracy (%)")
        axes[0].tick_params(axis="x", rotation=45)
        
        # Execution Time
        sns.barplot(x="framework", y="execution_time", data=comparison_df, ax=axes[1])
        axes[1].set_title("Execution Time")
        axes[1].set_xlabel("Framework")
        axes[1].set_ylabel("Time (seconds)")
        axes[1].tick_params(axis="x", rotation=45)
        
        # Cost
        sns.barplot(x="framework", y="cost", data=comparison_df, ax=axes[2])
        axes[2].set_title("Cost")
        axes[2].set_xlabel("Framework")
        axes[2].set_ylabel("Cost (USD)")
        axes[2].tick_params(axis="x", rotation=45)
        
        plt.tight_layout()
        st.pyplot(fig)
    
    # Task Analysis
    elif page == "Task Analysis":
        st.header("Task Analysis")
        
        # Select task
        tasks = sorted(df["task"].unique())
        selected_task = st.selectbox("Select Task", tasks)
        
        # Filter data
        task_df = df[df["task"] == selected_task]
        
        # Task performance
        st.subheader(f"Performance on '{selected_task}'")
        
        task_metrics = task_df.groupby("framework").agg({
            "accuracy": "mean",
            "execution_time": "mean",
            "cost": "mean",
        }).reset_index()
        
        st.dataframe(task_metrics.style.format({
            "accuracy": "{:.2f}%",
            "execution_time": "{:.2f} sec",
            "cost": "${:.4f}",
        }))
        
        # Task performance chart
        st.subheader("Framework Performance on Task")
        
        fig, ax = plt.subplots(figsize=(10, 6))
        task_metrics = task_metrics.sort_values("accuracy", ascending=False)
        sns.barplot(x="framework", y="accuracy", data=task_metrics, ax=ax)
        ax.set_title(f"Accuracy on '{selected_task}'")
        ax.set_xlabel("Framework")
        ax.set_ylabel("Accuracy (%)")
        ax.tick_params(axis="x", rotation=45)
        plt.tight_layout()
        
        st.pyplot(fig)
    
    # Generate Report
    elif page == "Generate Report":
        st.header("Generate HTML Report")
        
        # Input for report configuration
        report_title = st.text_input("Report Title", "Agent Framework Benchmark Report")
        report_description = st.text_area("Report Description", "Benchmark results for agent frameworks.")
        output_dir = st.text_input("Output Directory", "data/results/report")
        
        if st.button("Generate Report"):
            try:
                # Create a minimal config for the report generator
                config = BenchmarkConfig(
                    name=report_title,
                    description=report_description,
                    tasks=df["task"].unique().tolist(),
                    frameworks=[],  # Will be populated from the data
                    runs_per_task=1,
                )
                
                # Create output directory
                os.makedirs(output_dir, exist_ok=True)
                
                # Generate report
                report_generator = HTMLReportGenerator(df, config, output_dir)
                report_path = report_generator.generate()
                
                st.success(f"Report generated successfully at: {report_path}")
                
                # Display download link
                with open(report_path, "r") as f:
                    report_html = f.read()
                
                st.download_button(
                    label="Download HTML Report",
                    data=report_html,
                    file_name="benchmark_report.html",
                    mime="text/html",
                )
            except Exception as e:
                st.error(f"Error generating report: {str(e)}")


if __name__ == "__main__":
    main()
