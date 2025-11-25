import matplotlib.pyplot as plt
import numpy as np
from .fileUtils import save_plot


def bar_chart(data1: dict, data2: dict, xlabel, ylabel, title):
    """
    Create a grouped bar chart comparing toxicity metrics between 4chan and Reddit.

    Args:
        chan_stats: Dictionary with toxicity metrics for 4chan
        reddit_stats: Dictionary with toxicity metrics for Reddit
    """
    # Extract metrics and values
    metrics = list(data1.keys())
    chan_values = [data1[metric] for metric in metrics]
    reddit_values = [data2[metric] for metric in metrics]

    # Set up the bar positions
    x = np.arange(len(metrics))
    width = 0.35  # Width of bars

    # Create the plot
    fig, ax = plt.subplots(figsize=(14, 7))

    # Create bars
    bars1 = ax.bar(
        x - width / 2,
        chan_values,
        width,
        label="4chan",
        color="steelblue",
        edgecolor="black",
        linewidth=0.7,
    )
    bars2 = ax.bar(
        x + width / 2,
        reddit_values,
        width,
        label="Reddit",
        color="coral",
        edgecolor="black",
        linewidth=0.7,
    )

    # Customize the chart
    ax.set_xlabel(xlabel, fontsize=13, fontweight="bold")
    ax.set_ylabel(ylabel, fontsize=13, fontweight="bold")
    ax.set_title(title, fontsize=15, fontweight="bold", pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, rotation=45, ha="right")
    ax.legend(fontsize=11, loc="upper right")
    ax.grid(axis="y", alpha=0.3, linestyle="--", linewidth=0.7)

    # Add value labels on bars
    def add_value_labels(bars):
        for bar in bars:
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                height,
                f"{height:.3f}",
                ha="center",
                va="bottom",
                fontsize=8,
                rotation=0,
            )

    add_value_labels(bars1)
    add_value_labels(bars2)

    # Adjust layout and save
    plt.tight_layout()
    save_plot(plt, title)

    # Display the plot
    plt.show()

def line_chart(data, xlabel, ylabel, title):
    """
    Create a line chart to visualize trends over time.

    Args:
        data: Dictionary with labels as keys and values as data points,
              or list of tuples [(label, value), ...]
        xlabel: Label for x-axis
        ylabel: Label for y-axis
        title: Title for the chart
    """
    # Extract labels and values
    if isinstance(data, dict):
        labels = list(data.keys())
        values = list(data.values())
    else:
        # Assume it's a list of tuples
        labels = [item[0] for item in data]
        values = [item[1] for item in data]
    
    # Convert datetime objects to strings if needed
    labels = [str(label) if hasattr(label, 'strftime') else label for label in labels]

    # Create the plot
    fig, ax = plt.subplots(figsize=(14, 7))

    # Create line plot
    ax.plot(
        range(len(labels)),
        values,
        marker='o',
        linewidth=2,
        markersize=8,
        color='steelblue',
        markerfacecolor='coral',
        markeredgecolor='black',
        markeredgewidth=1.5
    )

    # Customize the chart
    ax.set_xlabel(xlabel, fontsize=13, fontweight="bold")
    ax.set_ylabel(ylabel, fontsize=13, fontweight="bold")
    ax.set_title(title, fontsize=15, fontweight="bold", pad=20)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=45, ha='right')
    ax.grid(True, alpha=0.3, linestyle="--", linewidth=0.7)

    # Add value labels on points
    for i, value in enumerate(values):
        ax.text(
            i,
            value,
            f"{value:,.0f}",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold"
        )

    # Adjust layout and save
    plt.tight_layout()
    save_plot(plt, title)

    # Display the plot
    plt.show()