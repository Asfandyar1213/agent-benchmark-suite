"""HTML report generator for benchmark results."""

import os
from datetime import datetime
from pathlib import Path
from typing import Dict

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from jinja2 import Environment, FileSystemLoader

from benchmark_suite.config import BenchmarkConfig


class HTMLReportGenerator:
    """Generates HTML reports from benchmark results."""

    def __init__(
        self, results_df: pd.DataFrame, config: BenchmarkConfig, output_dir: str
    ):
        """Initialize the HTML report generator.

        Args:
            results_df: DataFrame containing benchmark results
            config: Benchmark configuration
            output_dir: Directory to save the report
        """
        self.results_df = results_df
        self.config = config
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Create images directory
        self.images_dir = self.output_dir / "images"
        self.images_dir.mkdir(exist_ok=True)

        # Load Jinja2 template
        self.env = Environment(
            loader=FileSystemLoader(
                os.path.join(os.path.dirname(__file__), "templates")
            )
        )

    def generate(self) -> str:
        """Generate the HTML report.

        Returns:
            Path to the generated HTML report
        """
        # Generate all charts
        charts = self._generate_charts()

        # Compute summary statistics
        summary = self._compute_summary()

        # Render the template
        template = self.env.get_template("report.html")
        report_html = template.render(
            title=f"Benchmark Report: {self.config.name}",
            description=self.config.description,
            date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            charts=charts,
            summary=summary,
            frameworks=[fc.framework.display_name for fc in self.config.frameworks],
            tasks=self.config.tasks,
        )

        # Write the HTML file
        report_path = self.output_dir / "report.html"
        with open(report_path, "w") as f:
            f.write(report_html)

        return str(report_path)

    def _generate_charts(self) -> Dict[str, str]:
        """Generate all charts for the report.

        Returns:
            Dictionary mapping chart names to their image paths
        """
        charts = {}

        # Set seaborn style
        sns.set(style="whitegrid")

        # 1. Accuracy comparison
        charts["accuracy"] = self._generate_accuracy_chart()

        # 2. Cost comparison
        charts["cost"] = self._generate_cost_chart()

        # 3. Execution time
        charts["execution_time"] = self._generate_execution_time_chart()

        # 4. Tool usage patterns
        charts["tool_usage"] = self._generate_tool_usage_chart()

        # 5. Framework comparison radar chart
        charts["radar"] = self._generate_radar_chart()

        return charts

    def _generate_accuracy_chart(self) -> str:
        """Generate accuracy comparison chart.

        Returns:
            Path to the generated chart image
        """
        plt.figure(figsize=(10, 6))

        # Group by framework and task, calculate mean accuracy
        accuracy_df = (
            self.results_df.groupby(["framework", "task"])["accuracy"]
            .mean()
            .reset_index()
        )

        # Create the grouped bar chart
        sns.barplot(x="task", y="accuracy", hue="framework", data=accuracy_df)

        plt.title("Accuracy Comparison by Task Type")
        plt.xlabel("Task")
        plt.ylabel("Accuracy (%)")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.legend(title="Framework")

        # Save the chart
        chart_path = "images/accuracy_comparison.png"
        plt.savefig(self.output_dir / chart_path)
        plt.close()

        return chart_path

    def _generate_cost_chart(self) -> str:
        """Generate cost comparison chart.

        Returns:
            Path to the generated chart image
        """
        plt.figure(figsize=(10, 6))

        # Group by framework, calculate mean cost
        cost_df = self.results_df.groupby("framework")["cost"].mean().reset_index()

        # Create the bar chart
        sns.barplot(x="framework", y="cost", data=cost_df)

        plt.title("Average Cost Comparison by Framework")
        plt.xlabel("Framework")
        plt.ylabel("Average Cost (USD)")
        plt.tight_layout()

        # Save the chart
        chart_path = "images/cost_comparison.png"
        plt.savefig(self.output_dir / chart_path)
        plt.close()

        return chart_path

    def _generate_execution_time_chart(self) -> str:
        """Generate execution time chart.

        Returns:
            Path to the generated chart image
        """
        plt.figure(figsize=(10, 6))

        # Group by framework, calculate mean execution time
        time_df = (
            self.results_df.groupby("framework")["execution_time"].mean().reset_index()
        )

        # Create the bar chart
        sns.barplot(x="framework", y="execution_time", data=time_df)

        plt.title("Average Execution Time by Framework")
        plt.xlabel("Framework")
        plt.ylabel("Execution Time (seconds)")
        plt.tight_layout()

        # Save the chart
        chart_path = "images/execution_time.png"
        plt.savefig(self.output_dir / chart_path)
        plt.close()

        return chart_path

    def _generate_tool_usage_chart(self) -> str:
        """Generate tool usage patterns chart.

        Returns:
            Path to the generated chart image
        """
        plt.figure(figsize=(12, 6))

        # Assuming there's a tool_calls column in the results DataFrame
        # If not, this would need to be modified based on the actual data structure
        if "tool_calls" in self.results_df.columns:
            # Create a new DataFrame for tool usage
            tool_data = []

            for _, row in self.results_df.iterrows():
                framework = row["framework"]
                task = row["task"]
                tool_calls = (
                    row["tool_calls"] if isinstance(row["tool_calls"], list) else []
                )

                # Count tool usage
                for tool in set(tool_calls):
                    tool_data.append(
                        {
                            "framework": framework,
                            "task": task,
                            "tool": tool,
                            "count": tool_calls.count(tool),
                        }
                    )

            if tool_data:
                tool_df = pd.DataFrame(tool_data)

                # Create the grouped bar chart
                sns.barplot(x="tool", y="count", hue="framework", data=tool_df)

                plt.title("Tool Usage Patterns by Framework")
                plt.xlabel("Tool")
                plt.ylabel("Number of Calls")
                plt.xticks(rotation=45)
                plt.tight_layout()
                plt.legend(title="Framework")
            else:
                plt.text(
                    0.5,
                    0.5,
                    "No tool usage data available",
                    horizontalalignment="center",
                    verticalalignment="center",
                )
        else:
            plt.text(
                0.5,
                0.5,
                "No tool usage data available",
                horizontalalignment="center",
                verticalalignment="center",
            )

        # Save the chart
        chart_path = "images/tool_usage.png"
        plt.savefig(self.output_dir / chart_path)
        plt.close()

        return chart_path

    def _generate_radar_chart(self) -> str:
        """Generate framework comparison radar chart.

        Returns:
            Path to the generated chart image
        """
        # Metrics to include in the radar chart
        metrics = ["accuracy", "execution_time", "cost"]

        # Group by framework, calculate mean for each metric
        radar_df = self.results_df.groupby("framework")[metrics].mean().reset_index()

        # Normalize each metric to a 0-1 scale for the radar chart
        for metric in metrics:
            if metric in ["execution_time", "cost"]:
                # Lower is better for these metrics, so invert the normalization
                max_val = radar_df[metric].max()
                min_val = radar_df[metric].min()
                if max_val > min_val:
                    radar_df[f"{metric}_norm"] = 1 - (
                        (radar_df[metric] - min_val) / (max_val - min_val)
                    )
                else:
                    radar_df[f"{metric}_norm"] = 1.0
            else:
                # Higher is better for these metrics
                max_val = radar_df[metric].max()
                min_val = radar_df[metric].min()
                if max_val > min_val:
                    radar_df[f"{metric}_norm"] = (radar_df[metric] - min_val) / (
                        max_val - min_val
                    )
                else:
                    radar_df[f"{metric}_norm"] = 1.0

        # Create radar chart
        plt.figure(figsize=(10, 8))

        # Number of metrics
        N = len(metrics)

        # Create angles for each metric
        angles = [n / float(N) * 2 * 3.14159 for n in range(N)]
        angles += angles[:1]  # Close the loop

        # Create the plot
        ax = plt.subplot(111, polar=True)

        # Draw one axis per metric and add labels
        plt.xticks(
            angles[:-1],
            [metric.replace("_", " ").title() for metric in metrics],
            size=12,
        )

        # Draw ylabels (0-1 scale)
        ax.set_rlabel_position(0)
        plt.yticks([0.25, 0.5, 0.75], ["0.25", "0.5", "0.75"], color="grey", size=10)
        plt.ylim(0, 1)

        # Plot each framework
        for i, framework in enumerate(radar_df["framework"].unique()):
            values = (
                radar_df[radar_df["framework"] == framework][
                    [f"{metric}_norm" for metric in metrics]
                ]
                .values.flatten()
                .tolist()
            )
            values += values[:1]  # Close the loop

            # Plot values
            ax.plot(angles, values, linewidth=2, linestyle="solid", label=framework)
            ax.fill(angles, values, alpha=0.1)

        # Add legend
        plt.legend(loc="upper right", bbox_to_anchor=(0.1, 0.1))
        plt.title("Framework Comparison (Normalized Metrics)", size=15)

        # Save the chart
        chart_path = "images/radar_comparison.png"
        plt.savefig(self.output_dir / chart_path)
        plt.close()

        return chart_path

    def _compute_summary(self) -> Dict[str, Dict[str, float]]:
        """Compute summary statistics for the report.

        Returns:
            Dictionary containing summary statistics
        """
        summary = {}

        # Overall metrics by framework
        framework_summary = {}
        for framework in self.results_df["framework"].unique():
            framework_data = self.results_df[self.results_df["framework"] == framework]

            framework_summary[framework] = {
                "accuracy": framework_data["accuracy"].mean(),
                "execution_time": framework_data["execution_time"].mean(),
                "cost": framework_data["cost"].mean(),
                "num_tasks": len(framework_data),
            }

        summary["frameworks"] = framework_summary

        # Overall metrics by task
        task_summary = {}
        for task in self.results_df["task"].unique():
            task_data = self.results_df[self.results_df["task"] == task]

            task_summary[task] = {
                "accuracy": task_data["accuracy"].mean(),
                "execution_time": task_data["execution_time"].mean(),
                "cost": task_data["cost"].mean(),
                "num_frameworks": len(task_data["framework"].unique()),
            }

        summary["tasks"] = task_summary

        # Overall best performers
        best_accuracy = self.results_df.groupby("framework")["accuracy"].mean().idxmax()
        best_time = (
            self.results_df.groupby("framework")["execution_time"].mean().idxmin()
        )
        best_cost = self.results_df.groupby("framework")["cost"].mean().idxmin()

        summary["best_performers"] = {
            "accuracy": best_accuracy,
            "execution_time": best_time,
            "cost": best_cost,
        }

        return summary
