import os
import pandas as pd

from utils.plsql import PLSQL
from utils.logger import Logger
from utils.charts import (
    readability_sentence_length_bar_chart,
    readability_ttr_bar_chart,
    readability_toxicity_bar_chart,
    readability_overall_score_chart,
)

logger = Logger("dataset_readability_summary").get_logger()

# 4chan query: int, g, pol
GET_CHAN_READABILITY_QUERY = """
SELECT
    board_name,
    comment AS text,
    toxicity
FROM toxicity
WHERE board_name IN ('int', 'g', 'pol')
  AND comment IS NOT NULL
  AND toxicity IS NOT NULL;
"""

# Reddit query: autogpt, Ai, technology, geopolitics
GET_REDDIT_READABILITY_QUERY = """
SELECT
    subreddit,
    comment AS text,
    toxicity
FROM toxicity
WHERE subreddit IN ('AutoGPT', 'ArtificialInteligence', 'technology', 'geopolitics')
  AND comment IS NOT NULL
  AND toxicity IS NOT NULL;
"""


def gather_data(database_url, query, params=None, platform_label=""):
    plsql = None
    try:
        logger.info(f"Gathering data for {platform_label}...")
        plsql = PLSQL(database_url=database_url)
        rows = plsql.get_data_from(query, params)
        logger.info(f"Retrieved {len(rows)} rows for {platform_label}")
        return rows
    except Exception as e:
        logger.error(f"Error gathering data for {platform_label}: {e}")
        raise
    finally:
        if plsql is not None:
            plsql.close_connection()
            logger.debug(f"{platform_label} DB connection closed")


def compute_readability_metrics(df: pd.DataFrame, text_col: str, toxicity_col: str):
    """
    Compute:
      - mean sentence length (approx: mean words per post)
      - type-token ratio (unique words / total words)
      - mean toxicity
    """
    df = df.dropna(subset=[text_col, toxicity_col])
    if df.empty:
        return {
            "Mean Sentence Length (words)": 0.0,
            "Type-Token Ratio": 0.0,
            "Mean Toxicity": 0.0,
        }

    # Ensure toxicity is numeric
    df[toxicity_col] = pd.to_numeric(df[toxicity_col], errors="coerce")
    df = df.dropna(subset=[toxicity_col])
    if df.empty:
        return {
            "Mean Sentence Length (words)": 0.0,
            "Type-Token Ratio": 0.0,
            "Mean Toxicity": 0.0,
        }

    # Approximate "sentence length" as words per post
    df["word_count"] = df[text_col].astype(str).str.split().str.len()
    mean_sentence_length = float(df["word_count"].mean())

    # Type-Token Ratio (TTR): unique words / total words
    all_tokens = []
    for text in df[text_col].astype(str):
        all_tokens.extend(text.lower().split())

    total_tokens = len(all_tokens)
    unique_tokens = len(set(all_tokens)) if total_tokens > 0 else 0
    ttr = (unique_tokens / total_tokens) if total_tokens > 0 else 0.0

    # Mean toxicity
    mean_toxicity = float(df[toxicity_col].mean())

    return {
        "Mean Sentence Length (words)": mean_sentence_length,
        "Type-Token Ratio": ttr,
        "Mean Toxicity": mean_toxicity,
    }


def compute_overall_scores(chan_metrics: dict, reddit_metrics: dict):
    """
    Compute overall readability scores for each platform using 3 metrics:

      - Higher mean sentence length (words)  -> +1
      - Higher TTR                          -> +1
      - Lower mean toxicity                 -> +1

    Returns:
        scores dict, explanation string
    """
    scores = {"4chan": 0, "Reddit": 0}

    # 1) Sentence length – higher is better
    if chan_metrics["Mean Sentence Length (words)"] > reddit_metrics["Mean Sentence Length (words)"]:
        scores["4chan"] += 1
    elif reddit_metrics["Mean Sentence Length (words)"] > chan_metrics["Mean Sentence Length (words)"]:
        scores["Reddit"] += 1

    # 2) TTR – higher is better
    if chan_metrics["Type-Token Ratio"] > reddit_metrics["Type-Token Ratio"]:
        scores["4chan"] += 1
    elif reddit_metrics["Type-Token Ratio"] > chan_metrics["Type-Token Ratio"]:
        scores["Reddit"] += 1

    # 3) Mean toxicity – lower is better
    if chan_metrics["Mean Toxicity"] < reddit_metrics["Mean Toxicity"]:
        scores["4chan"] += 1
    elif reddit_metrics["Mean Toxicity"] < chan_metrics["Mean Toxicity"]:
        scores["Reddit"] += 1

    # Decide winner
    if scores["4chan"] > scores["Reddit"]:
        winner = "4chan"
    elif scores["Reddit"] > scores["4chan"]:
        winner = "Reddit"
    else:
        winner = "Tie"

    explanation = (
        f"Overall readability comparison (based on 3 metrics):\n"
        f"  - 4chan score: {scores['4chan']} / 3\n"
        f"  - Reddit score: {scores['Reddit']} / 3\n"
    )

    if winner == "Tie":
        explanation += "Result: Mixed — each platform has advantages on different metrics."
    else:
        explanation += f"Result: {winner} appears better overall for readability and ML readiness."

    return scores, explanation


def main():
    logger.info("=" * 60)
    logger.info("Starting Dataset Readability & Diversity Summary")
    logger.info("=" * 60)

    CHAN_DATABASE_URL = os.environ.get("CHAN_DATABASE_URL")
    REDDIT_DATABASE_URL = os.environ.get("REDDIT_DATABASE_URL")

    if not CHAN_DATABASE_URL or not REDDIT_DATABASE_URL:
        logger.error("CHAN_DATABASE_URL or REDDIT_DATABASE_URL not set in environment.")
        return

    # 1) Fetch data
    chan_rows = gather_data(
        CHAN_DATABASE_URL,
        GET_CHAN_READABILITY_QUERY,
        platform_label="4chan",
    )
    reddit_rows = gather_data(
        REDDIT_DATABASE_URL,
        GET_REDDIT_READABILITY_QUERY,
        platform_label="Reddit",
    )

    if not chan_rows and not reddit_rows:
        logger.warning("No data returned from either platform.")
        return

    chan_df = pd.DataFrame(chan_rows, columns=["board_name", "text", "toxicity"])
    reddit_df = pd.DataFrame(reddit_rows, columns=["subreddit", "text", "toxicity"])

    # 2) Compute metrics per platform
    chan_metrics = compute_readability_metrics(
        chan_df, text_col="text", toxicity_col="toxicity"
    )
    reddit_metrics = compute_readability_metrics(
        reddit_df, text_col="text", toxicity_col="toxicity"
    )

    # 3) Assemble summary table
    summary_records = [
        {"Platform": "4chan", **chan_metrics},
        {"Platform": "Reddit", **reddit_metrics},
    ]
    summary_df = pd.DataFrame(summary_records)

    # 4) Print nicely in console
    logger.info("Dataset Readability & Diversity Summary Table:")
    print("\n" + summary_df.to_string(index=False) + "\n")

    # 5) Save as CSV
    os.makedirs("output", exist_ok=True)
    csv_path = os.path.join("output", "dataset_readability_summary.csv")
    summary_df.to_csv(csv_path, index=False)
    logger.info(f"Saved summary table to {csv_path}")

    # 6) Build metrics dict for charts
    metrics_dict = {
        "4chan": chan_metrics,
        "Reddit": reddit_metrics,
    }

    # 7) Generate three separate bar charts
    readability_sentence_length_bar_chart(metrics_dict)
    readability_ttr_bar_chart(metrics_dict)
    readability_toxicity_bar_chart(metrics_dict)

    # 8) Compute overall scores + explanation
    scores, explanation = compute_overall_scores(chan_metrics, reddit_metrics)

    # 9) Overall winner chart
    readability_overall_score_chart(scores)

    # 10) Print explanation
    print("\n" + explanation + "\n")
    logger.info(explanation)

    logger.info("Dataset Readability & Diversity Summary complete.")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
