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

def line_chart(data, xlabel, ylabel, title, colors=None):
    """
    Create a line chart to visualize trends over time.
    Supports both single series and multiple series.

    Args:
        data: Can be one of:
              - Dictionary with labels as keys and values as data points {label: value}
              - List of tuples [(label, value), ...]
              - Time series dict {date: {series_name: count, ...}} for multiple lines
        xlabel: Label for x-axis
        ylabel: Label for y-axis
        title: Title for the chart
        colors: Optional dict mapping series names to colors (for multi-line)
    """
    if not data:
        print("No data to visualize")
        return
    
    # Detect if this is time-series data with multiple series
    is_multi_series = False
    if isinstance(data, dict):
        first_value = next(iter(data.values()), None)
        if isinstance(first_value, dict):
            is_multi_series = True
    
    if is_multi_series:
        # Handle multi-line chart
        dates = sorted(data.keys())
        all_series = set()
        for date_counts in data.values():
            all_series.update(date_counts.keys())
        
        series_names = sorted(all_series)
        
        # Prepare data for plotting
        data_by_series = {series: [] for series in series_names}
        
        for date in dates:
            date_counts = data[date]
            for series in series_names:
                data_by_series[series].append(date_counts.get(series, 0))
        
        # Create the plot
        fig, ax = plt.subplots(figsize=(16, 8))
        
        # Define default colors if not provided
        if colors is None:
            default_colors = {
                "US (East Coast)": "#FF6B6B",
                "US (West Coast)": "#E74C3C",
                "US": "#C0392B",
                "EU (Central Europe)": "#4ECDC4",
                "China": "#F39C12",
                "India": "#9B59B6",
                "Australia": "#2ECC71",
                "US (West Coast) / EU": "#3498DB",
                "India / Australia": "#1ABC9C",
                "China / Australia": "#E67E22",
                "Other": "#95A5A6",
                "Unknown": "#BDC3C7"
            }
            colors = default_colors
        
        # Plot each series
        for series in series_names:
            ax.plot(
                range(len(dates)),
                data_by_series[series],
                marker='o',
                linewidth=2,
                markersize=4,
                label=series,
                color=colors.get(series, "#34495E"),
                alpha=0.8
            )
        
        # Customize the chart
        ax.set_xlabel(xlabel, fontsize=13, fontweight="bold")
        ax.set_ylabel(ylabel, fontsize=13, fontweight="bold")
        ax.set_title(title, fontsize=15, fontweight="bold", pad=20)
        
        # Format x-axis with dates
        x_ticks = range(0, len(dates), max(1, len(dates) // 15))
        ax.set_xticks(x_ticks)
        ax.set_xticklabels([str(dates[i]) for i in x_ticks], rotation=45, ha='right')
        
        # Add legend
        ax.legend(loc='upper left', fontsize=9, framealpha=0.9, ncol=2)
        
    else:
        # Handle single-line chart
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
    
    # Common customization for both types
    ax.grid(True, alpha=0.3, linestyle="--", linewidth=0.7)
    
    # Adjust layout and save
    plt.tight_layout()
    save_plot(plt, title)

    # Display the plot
    plt.show()

def stacked_area_chart(time_series_data, xlabel, ylabel, title, categories=None):
    """
    Create a stacked area chart to visualize data over time.

    Args:
        time_series_data: Dictionary with dates as keys and item counts as values
                         {date: {item_alias: count, ...}, ...}
        xlabel: Label for x-axis
        ylabel: Label for y-axis
        title: Title for the chart
        categories: Optional dict mapping display names to list of aliases to group
                   {"Display Name": ["alias1", "alias2"], ...}
                   If None, all unique aliases will be displayed separately
    """
    if not time_series_data:
        print("No data to visualize")
        return
    
    # Get all unique dates and sort them
    dates = sorted(time_series_data.keys())
    
    # If no categories provided, use all unique aliases as-is
    if categories is None:
        all_aliases = set()
        for date_counts in time_series_data.values():
            all_aliases.update(date_counts.keys())
        categories = {alias: [alias] for alias in sorted(all_aliases)}
    
    # Create data matrix for stacked area chart grouped by categories
    data_matrix = {category: [] for category in categories.keys()}
    
    for date in dates:
        date_counts = time_series_data[date]
        for category, aliases in categories.items():
            # Sum all aliases in this category for this date
            total = sum(date_counts.get(alias, 0) for alias in aliases)
            data_matrix[category].append(total)
    
    # Filter out categories with no data
    active_categories = [cat for cat in categories.keys() if sum(data_matrix[cat]) > 0]
    
    if not active_categories:
        print("No data found in the time series")
        return
    
    # Create the plot
    fig, ax = plt.subplots(figsize=(16, 8))
    
    # Define colors for different categories
    colors = ['#FF6B6B', '#E74C3C', '#4ECDC4', '#45B7D1', '#FFA07A', '#F7DC6F', 
              '#9B59B6', '#3498DB', '#E67E22', '#1ABC9C', '#34495E', '#16A085']
    
    # Prepare data for stackplot
    x_values = np.arange(len(dates))
    y_values = [data_matrix[cat] for cat in active_categories]
    
    # Create stacked area chart
    ax.stackplot(
        x_values,
        *y_values,
        labels=active_categories,
        colors=colors[:len(active_categories)],
        alpha=0.8,
        edgecolor='white',
        linewidth=0.5
    )
    
    # Customize the chart
    ax.set_xlabel(xlabel, fontsize=13, fontweight="bold")
    ax.set_ylabel(ylabel, fontsize=13, fontweight="bold")
    ax.set_title(title, fontsize=15, fontweight="bold", pad=20)
    
    # Format x-axis with dates
    ax.set_xticks(x_values[::max(1, len(dates)//10)])  # Show ~10 date labels
    date_labels = [str(dates[i]) for i in range(0, len(dates), max(1, len(dates)//10))]
    ax.set_xticklabels(date_labels, rotation=45, ha='right')
    
    # Add legend
    ax.legend(loc='upper left', fontsize=10, framealpha=0.9)
    
    # Add grid
    ax.grid(True, alpha=0.3, linestyle="--", linewidth=0.7, axis='y')
    
    # Adjust layout and save
    plt.tight_layout()
    save_plot(plt, title)
    
    # Display the plot
    plt.show()
