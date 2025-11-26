import os
import pandas as pd

from utils.plsql import PLSQL
from utils.logger import Logger
from utils.charts import line_chart

logger = Logger("reddit_post_length_vs_toxicity").get_logger()

# SQL to fetch Reddit data
GET_REDDIT_LENGTH_TOXICITY_QUERY = """
SELECT
    subreddit,
    comment AS text,
    toxicity
FROM toxicity
WHERE subreddit IN ('autogpt', 'Ai', 'technology', 'geopolitics')
  AND comment IS NOT NULL
  AND toxicity IS NOT NULL;
"""


def gather_data(database_url, query, params=None):
    plsql = None
    try:
        logger.info("Gathering Reddit data for length vs toxicity plot...")
        plsql = PLSQL(database_url=database_url)
        rows = plsql.get_data_from(query, params)
        logger.info(f"Successfully retrieved {len(rows)} rows from Reddit database")
        return rows
    except Exception as e:
        logger.error(f"Error while gathering Reddit data: {e}")
        raise
    finally:
        if plsql is not None:
            plsql.close_connection()
            logger.debug("Reddit DB connection closed")


def compute_length_toxicity_stats(data: list):
    """
    data: list of tuples (subreddit, text, toxicity)
    returns: dict {length_bin_label: mean_toxicity}
    """
    logger.info("Computing post length vs mean toxicity for Reddit...")

    df = pd.DataFrame(data, columns=["subreddit", "text", "toxicity"])
    logger.debug(f"Initial DataFrame shape: {df.shape}")

    # Ensure toxicity is numeric
    df["toxicity"] = pd.to_numeric(df["toxicity"], errors="coerce")
    df = df.dropna(subset=["toxicity", "text"])
    logger.debug(f"DataFrame after dropping nulls: {df.shape}")

    # Compute text length in characters
    df["length"] = df["text"].astype(str).str.len()

    # Define length bins (same as 4chan for comparability)
    bins = [0, 50, 100, 200, 400, 800, 2000]
    labels = ["0–50", "51–100", "101–200", "201–400", "401–800", "800+"]

    df["length_bin"] = pd.cut(df["length"], bins=bins, labels=labels, right=True)

    # Group by length_bin and compute mean toxicity
    grouped = df.groupby("length_bin")["toxicity"].mean()

    # Convert to plain dict for line_chart
    stats = {str(idx): float(val) for idx, val in grouped.items() if pd.notna(val)}

    logger.info("Reddit length vs toxicity statistics computed")
    logger.debug(f"Length vs toxicity stats (Reddit): {stats}")
    return stats


def main():
    logger.info("=" * 60)
    logger.info("Starting Reddit Post Length vs Toxicity analysis")
    logger.info("=" * 60)

    REDDIT_DATABASE_URL = os.environ.get("REDDIT_DATABASE_URL")
    if not REDDIT_DATABASE_URL:
        logger.error("REDDIT_DATABASE_URL is not set in environment variables.")
        return

    # 1) Fetch data
    data = gather_data(REDDIT_DATABASE_URL, GET_REDDIT_LENGTH_TOXICITY_QUERY)

    if not data:
        logger.warning("No data returned from Reddit toxicity table.")
        return

    # 2) Compute length vs mean toxicity
    stats = compute_length_toxicity_stats(data)

    if not stats:
        logger.warning("No statistics computed for Reddit length vs toxicity.")
        return

    # 3) Plot using existing line_chart helper
    line_chart(
        stats,
        xlabel="Post Length (characters, binned)",
        ylabel="Mean Toxicity Score",
        title="Reddit Post Length vs Mean Toxicity",
    )

    logger.info("Reddit Post Length vs Toxicity analysis complete.")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
