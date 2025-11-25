import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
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


# ========= NEW KDE FUNCTIONS BELOW =========

def kde_plot_all(polarity_series, title):
    """
    KDE plot for overall sentiment distribution.

    polarity_series: Pandas Series of polarity scores (float)
    """
    plt.figure(figsize=(10, 5))

    sns.kdeplot(polarity_series.dropna(), fill=True, bw_adjust=0.7)

    plt.title(title, fontsize=15)
    plt.xlabel("Sentiment Polarity (Negative → Positive)", fontsize=13)
    plt.ylabel("Density (Post Frequency)", fontsize=13)
    plt.grid(alpha=0.3, linestyle="--")
    plt.tight_layout()

    save_plot(plt, title)
    plt.show()


def kde_plot_by_platform(ai_df, title):
    """
    KDE plot comparing sentiment distribution between platforms.

    ai_df must have:
      - 'platform' column (e.g., '4chan', 'Reddit')
      - 'polarity' column (float)
    """
    plt.figure(figsize=(10, 5))

    platform_colors = {
        "4chan": "steelblue",
        "Reddit": "coral",
    }

    has_any = False

    for platform, color in platform_colors.items():
        subset = ai_df[ai_df["platform"] == platform]["polarity"].dropna()
        if subset.empty:
            continue

        has_any = True
        sns.kdeplot(
            subset,
            fill=False,
            bw_adjust=0.7,
            label=platform,
            color=color,
            linewidth=2,
        )

    if not has_any:
        return

    plt.title(title, fontsize=15)
    plt.xlabel("Sentiment Polarity (Negative → Positive)", fontsize=13)
    plt.ylabel("Density (Post Frequency)", fontsize=13)
    plt.legend()
    plt.grid(alpha=0.3, linestyle="--")
    plt.tight_layout()

    save_plot(plt, title)
    plt.show()