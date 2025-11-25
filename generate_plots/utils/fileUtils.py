import os


def save_plot(plt, title, output_dir="output"):
    """
    Save a matplotlib plot to a file.

    Args:
        plt: Matplotlib pyplot object
        title: Title of the chart (used to generate filename)
        output_dir: Directory to save the plot (default: "output")
    
    Returns:
        str: The filepath where the plot was saved
    """
    os.makedirs(output_dir, exist_ok=True)
    # Sanitize filename by removing/replacing invalid characters
    filename = title.replace(":", "").replace(" ", "_").replace("/", "_").replace("\\", "_").replace("–", "-").replace("—", "-")
    filename = filename + ".png"
    filepath = os.path.join(output_dir, filename)
    plt.savefig(filepath, dpi=300, bbox_inches="tight")
    print(f"\nChart saved as '{filepath}'")
    return filepath
