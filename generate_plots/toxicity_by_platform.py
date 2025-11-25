import os
import pandas as pd
import matplotlib.pyplot as plt

from utils.plsql import PLSQL
from utils.logger import Logger
from utils.fileUtils import save_plot

logger = Logger("mean_toxicity_by_platform").get_logger()

# -------------------------------------------------------------------
# SQL QUERIES: grouped by board/subreddit
# -------------------------------------------------------------------

CHAN_MEAN_TOXICITY_QUERY = """
SELECT
    board_name,
    COUNT(*) AS post_count,
    AVG(toxicity) AS mean_toxicity
FROM toxicity
WHERE toxicity IS NOT NULL
GROUP BY board_name
ORDER BY mean_toxicity DESC;
"""

REDDIT_MEAN_TOXICITY_QUERY = """
SELECT
    subreddit,
    COUNT(*) AS post_count,
    AVG(toxicity) AS mean_toxicity
FROM toxicity
WHERE toxicity IS NOT NULL
GROUP BY subreddit
ORDER BY mean_toxicity DESC;
"""


def gather_data(database_url: str, query: str):
    """
    Run a grouped-mean-toxicity query on the given database and return rows.
    """
    plsql = None
    try:
        logger.info("Gathering grouped toxicity data from database...")
        logger.debug(f"Database URL: {database_url}")
        logger.debug(f"Query:\n{query}")

        plsql = PLSQL(database_url=database_url)
        result = plsql.get_data_from(query)

        logger.info(f"Successfully retrieved {len(result)} grouped records")
        return result
    except Exception as e:
        logger.error(f"Got an exception in gathering data: {e}")
        raise
    finally:
        if plsql is not None:
            plsql.close_connection()
            logger.debug("Database connection closed")


def build_platform_df(data: list, platform_label: str, name_col: str) -> pd.DataFrame:
    """
    Convert raw query result into a DataFrame with columns:
    [name, post_count, mean_toxicity, platform]
    """
    logger.info(f"Building DataFrame for platform: {platform_label}")

    header = [name_col, "post_count", "mean_toxicity"]
    df = pd.DataFrame(data, columns=header)

    # Standardize to 'name'
    df.rename(columns={name_col: "name"}, inplace=True)
    df["platform"] = platform_label

    logger.debug(f"DataFrame for {platform_label} (head):\n{df.head()}")
    return df


def plot_mean_toxicity(combined_df: pd.DataFrame, title: str):
    """
    Plot a bar chart:
      X-axis: Board/Subreddit (with post count below)
      Y-axis: Mean toxicity score
      Color: 4chan vs Reddit
    """
    logger.info("Plotting mean toxicity by board/subreddit")

    # Sort by mean toxicity (highest first)
    df_sorted = combined_df.sort_values("mean_toxicity", ascending=False).reset_index(drop=True)

    # Build display labels and colors
    display_labels = []
    colors = []

    for _, row in df_sorted.iterrows():
        name = row["name"]
        post_count = int(row["post_count"])
        platform = row["platform"]

        # Format names:
        #  - 4chan: /int/, /pol/
        #  - Reddit: r/geopolitics, r/technology
        if platform == "4chan":
            display_name = f"/{name}/"
            colors.append("steelblue")
        else:  # Reddit
            display_name = f"r/{name}"
            colors.append("coral")

        # Two-line label: board name + post count below
        label = f"{display_name}\n({post_count:,} posts)"
        display_labels.append(label)

    x_positions = range(len(df_sorted))
    y_values = df_sorted["mean_toxicity"].tolist()

    plt.figure(figsize=(14, 7))
    bars = plt.bar(x_positions, y_values, color=colors, edgecolor="black", linewidth=0.7)

    plt.xlabel("Board / Subreddit (with total posts collected)", fontsize=13, fontweight="bold")
    plt.ylabel("Average TOXICITY score", fontsize=13, fontweight="bold")
    plt.title(title, fontsize=15, fontweight="bold", pad=20)
    plt.xticks(ticks=x_positions, labels=display_labels, rotation=45, ha="right")
    plt.grid(axis="y", alpha=0.3, linestyle="--", linewidth=0.7)

    # Add value labels on top of bars
    for bar in bars:
        height = bar.get_height()
        plt.text(
            bar.get_x() + bar.get_width() / 2.0,
            height,
            f"{height:.3f}",
            ha="center",
            va="bottom",
            fontsize=8,
        )

    # Custom legend for platforms
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor="steelblue", edgecolor="black", label="4chan"),
        Patch(facecolor="coral", edgecolor="black", label="Reddit"),
    ]
    plt.legend(handles=legend_elements, fontsize=11, loc="upper right")

    plt.tight_layout()
    save_plot(plt, title)
    plt.show()


def main():
    logger.info("=" * 60)
    logger.info("Starting 'Average Toxicity by Platform' analysis")
    logger.info("=" * 60)

    CHAN_DATABASE_URL = os.environ.get("CHAN_DATABASE_URL")
    REDDIT_DATABASE_URL = os.environ.get("REDDIT_DATABASE_URL")

    if not CHAN_DATABASE_URL or not REDDIT_DATABASE_URL:
        logger.error("CHAN_DATABASE_URL or REDDIT_DATABASE_URL not set in environment")
        return

    # 1) 4chan grouped means
    logger.info("Processing 4chan grouped toxicity...")
    chan_data = gather_data(CHAN_DATABASE_URL, CHAN_MEAN_TOXICITY_QUERY)
    chan_df = build_platform_df(chan_data, platform_label="4chan", name_col="board_name")

    # 2) Reddit grouped means
    logger.info("Processing Reddit grouped toxicity...")
    reddit_data = gather_data(REDDIT_DATABASE_URL, REDDIT_MEAN_TOXICITY_QUERY)
    reddit_df = build_platform_df(reddit_data, platform_label="Reddit", name_col="subreddit")

    # 3) Merge
    combined_df = pd.concat([chan_df, reddit_df], ignore_index=True)
    logger.info("Combined 4chan + Reddit toxicity DataFrame created")
    logger.debug(f"Combined DataFrame head:\n{combined_df.head()}")

    # (Optional) if you want only some boards/subreddits, uncomment & edit:
    # boards_of_interest = ["/int/", "/pol/", "geopolitics"]
    # combined_df = combined_df[combined_df["name"].isin(boards_of_interest)]

    # 4) Plot
    plot_mean_toxicity(
        combined_df,
        "Average TOXICITY in each Board/Subreddit (4chan and Reddit)",
    )

    logger.info("Analysis complete!")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
