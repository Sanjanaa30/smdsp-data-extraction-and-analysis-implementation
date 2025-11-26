import os
import pandas as pd
import matplotlib.pyplot as plt

from utils.plsql import PLSQL
from utils.logger import Logger
from utils.fileUtils import save_plot

logger = Logger("combined_post_length_vs_toxicity").get_logger()

# SQL queries
GET_CHAN_LENGTH_TOXICITY_QUERY = """
SELECT
    board_name,
    comment AS text,
    toxicity
FROM toxicity
WHERE board_name IN ('int', 'g', 'pol')
  AND comment IS NOT NULL
  AND toxicity IS NOT NULL;
"""

GET_REDDIT_LENGTH_TOXICITY_QUERY = """
SELECT
    subreddit,
    comment AS text,
    toxicity
FROM toxicity
WHERE subreddit IN ('AutoGPT', 'ArtificialInteligence', 'technology', 'geopolitics')
  AND comment IS NOT NULL
  AND toxicity IS NOT NULL;
"""


def gather_data(database_url, query, platform_name, params=None):
    plsql = None
    try:
        logger.info(f"Gathering {platform_name} data for length vs toxicity plot...")
        plsql = PLSQL(database_url=database_url)
        rows = plsql.get_data_from(query, params)
        logger.info(f"Successfully retrieved {len(rows)} rows from {platform_name} database")
        return rows
    except Exception as e:
        logger.error(f"Error while gathering {platform_name} data: {e}")
        raise
    finally:
        if plsql is not None:
            plsql.close_connection()
            logger.debug(f"{platform_name} DB connection closed")


def compute_length_toxicity_stats(data: list, platform_name: str):
    """
    data: list of tuples (board_name/subreddit, text, toxicity)
    returns: dict {length_bin_label: mean_toxicity}
    """
    logger.info(f"Computing post length vs mean toxicity for {platform_name}...")

    df = pd.DataFrame(data, columns=["source", "text", "toxicity"])
    logger.debug(f"Initial DataFrame shape for {platform_name}: {df.shape}")

    # Ensure toxicity is numeric
    df["toxicity"] = pd.to_numeric(df["toxicity"], errors="coerce")
    df = df.dropna(subset=["toxicity", "text"])
    logger.debug(f"DataFrame after dropping nulls for {platform_name}: {df.shape}")

    # Compute text length in characters
    df["length"] = df["text"].astype(str).str.len()

    # Log some statistics
    logger.info(f"{platform_name} - Total posts: {len(df)}")
    logger.info(f"{platform_name} - Mean length: {df['length'].mean():.2f} chars")
    logger.info(f"{platform_name} - Median length: {df['length'].median():.2f} chars")
    logger.info(f"{platform_name} - Mean toxicity: {df['toxicity'].mean():.4f}")

    # Define length bins (in characters)
    bins = [0, 50, 100, 200, 400, 800, 2000]
    labels = ["0–50", "51–100", "101–200", "201–400", "401–800", "800+"]

    df["length_bin"] = pd.cut(df["length"], bins=bins, labels=labels, right=True)

    # Group by length_bin and compute mean toxicity
    grouped = df.groupby("length_bin")["toxicity"].mean()

    # Convert to plain dict
    stats = {str(idx): float(val) for idx, val in grouped.items() if pd.notna(val)}

    logger.info(f"{platform_name} length vs toxicity statistics computed")
    logger.debug(f"Length vs toxicity stats ({platform_name}): {stats}")
    
    # Also get counts per bin
    counts = df.groupby("length_bin").size()
    logger.info(f"{platform_name} posts per bin: {counts.to_dict()}")
    
    return stats


def plot_combined_comparison(chan_stats: dict, reddit_stats: dict):
    """
    Create a side-by-side comparison plot of both platforms.
    """
    logger.info("Creating combined comparison plot...")
    
    # Get all unique bins
    all_bins = sorted(set(list(chan_stats.keys()) + list(reddit_stats.keys())))
    
    # Prepare data
    chan_values = [chan_stats.get(bin_label, 0) for bin_label in all_bins]
    reddit_values = [reddit_stats.get(bin_label, 0) for bin_label in all_bins]
    
    # Create figure with two subplots
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 7))
    
    # Plot 4chan
    ax1.plot(
        range(len(all_bins)),
        chan_values,
        marker='o',
        linewidth=2,
        markersize=8,
        color='steelblue',
        markerfacecolor='coral',
        markeredgecolor='black',
        markeredgewidth=1.5
    )
    ax1.set_xlabel("Post Length (characters, binned)", fontsize=12, fontweight="bold")
    ax1.set_ylabel("Mean Toxicity Score", fontsize=12, fontweight="bold")
    ax1.set_title("4chan Post Length vs Mean Toxicity", fontsize=14, fontweight="bold")
    ax1.set_xticks(range(len(all_bins)))
    ax1.set_xticklabels(all_bins, rotation=45, ha='right')
    ax1.grid(True, alpha=0.3, linestyle='--', linewidth=0.7)
    
    # Add value labels
    for i, val in enumerate(chan_values):
        if val > 0:
            ax1.text(i, val, f'{val:.3f}', ha='center', va='bottom', fontsize=9)
    
    # Plot Reddit
    ax2.plot(
        range(len(all_bins)),
        reddit_values,
        marker='s',
        linewidth=2,
        markersize=8,
        color='forestgreen',
        markerfacecolor='gold',
        markeredgecolor='black',
        markeredgewidth=1.5
    )
    ax2.set_xlabel("Post Length (characters, binned)", fontsize=12, fontweight="bold")
    ax2.set_ylabel("Mean Toxicity Score", fontsize=12, fontweight="bold")
    ax2.set_title("Reddit Post Length vs Mean Toxicity", fontsize=14, fontweight="bold")
    ax2.set_xticks(range(len(all_bins)))
    ax2.set_xticklabels(all_bins, rotation=45, ha='right')
    ax2.grid(True, alpha=0.3, linestyle='--', linewidth=0.7)
    
    # Add value labels
    for i, val in enumerate(reddit_values):
        if val > 0:
            ax2.text(i, val, f'{val:.3f}', ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    save_plot(plt, "Post Length vs Toxicity - 4chan vs Reddit Comparison")
    plt.show()


def main():
    logger.info("=" * 60)
    logger.info("Starting Combined Post Length vs Toxicity Analysis")
    logger.info("=" * 60)

    CHAN_DATABASE_URL = os.environ.get("CHAN_DATABASE_URL")
    REDDIT_DATABASE_URL = os.environ.get("REDDIT_DATABASE_URL")
    
    if not CHAN_DATABASE_URL:
        logger.error("CHAN_DATABASE_URL is not set in environment variables.")
        return
    
    if not REDDIT_DATABASE_URL:
        logger.error("REDDIT_DATABASE_URL is not set in environment variables.")
        return
    
    logger.info(f"4chan DB: {CHAN_DATABASE_URL[:30]}...")
    logger.info(f"Reddit DB: {REDDIT_DATABASE_URL[:30]}...")

    # Fetch 4chan data
    chan_data = gather_data(CHAN_DATABASE_URL, GET_CHAN_LENGTH_TOXICITY_QUERY, "4chan")
    if not chan_data:
        logger.warning("No data returned from 4chan toxicity table.")
        return
    
    # Fetch Reddit data
    reddit_data = gather_data(REDDIT_DATABASE_URL, GET_REDDIT_LENGTH_TOXICITY_QUERY, "Reddit")
    if not reddit_data:
        logger.warning("No data returned from Reddit toxicity table.")
        return

    # Compute stats for both platforms
    chan_stats = compute_length_toxicity_stats(chan_data, "4chan")
    reddit_stats = compute_length_toxicity_stats(reddit_data, "Reddit")

    if not chan_stats:
        logger.warning("No statistics computed for 4chan.")
        return
    
    if not reddit_stats:
        logger.warning("No statistics computed for Reddit.")
        return

    # Create combined comparison plot
    plot_combined_comparison(chan_stats, reddit_stats)

    logger.info("Combined Post Length vs Toxicity analysis complete.")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
