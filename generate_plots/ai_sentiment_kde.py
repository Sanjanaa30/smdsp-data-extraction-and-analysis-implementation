# ai_sentiment_kde.py

import os
import pandas as pd
from tqdm.auto import tqdm

from utils.plsql import PLSQL
from utils.logger import Logger
from utils.ai_keywords import is_ai_post
from utils.text_cleaner import clean_text
from utils.sentiment_model import load_sentiment_model, compute_batch_polarity
from utils.charts import kde_plot_all, kde_plot_by_platform
from dotenv import dotenv_values

logger = Logger("ai_sentiment_kde").get_logger()

# Boards / subreddits of interest
CHAN_BOARDS = ("int", "g", "pol")
REDDIT_SUBS = ("technology", "geopolitics", "ArtificialInteligence", "AutoGPT")

BATCH_SIZE = 128
OUTPUT_DIR = "output"

# ----------------------------------------------------
# Read DB URLs from generate_plots/.env
# ----------------------------------------------------

CURRENT_DIR = os.path.dirname(__file__)
env_path = os.path.join(CURRENT_DIR, ".env")

env_values = dotenv_values(env_path)

CHAN_DATABASE_URL = (
    env_values.get("CHAN_DATABASE_URL")
    or os.environ.get("CHAN_DATABASE_URL")
)

REDDIT_DATABASE_URL = (
    env_values.get("REDDIT_DATABASE_URL")
    or os.environ.get("REDDIT_DATABASE_URL")
)

if not CHAN_DATABASE_URL or not REDDIT_DATABASE_URL:
    logger.error(
        f"Could not find DB URLs in {env_path} or environment.\n"
        f"CHAN_DATABASE_URL={CHAN_DATABASE_URL}, REDDIT_DATABASE_URL={REDDIT_DATABASE_URL}"
    )


def gather_posts(database_url, query, params, platform_label, name_col):
    """
    Fetch posts from a DB and return a DataFrame with:
      columns: [name, post_id, text, platform]
    """
    plsql = None
    try:
        logger.info(f"Gathering posts for {platform_label}...")
        plsql = PLSQL(database_url)
        rows = plsql.get_data_from(query, params)
        logger.info(f"Fetched {len(rows)} rows for {platform_label}")

        df = pd.DataFrame(rows, columns=[name_col, "post_id", "text"])
        df.rename(columns={name_col: "name"}, inplace=True)
        df["platform"] = platform_label
        return df
    except Exception as e:
        logger.error(f"Error gathering posts for {platform_label}: {e}")
        raise
    finally:
        if plsql is not None:
            plsql.close_connection()
            logger.debug("Database connection closed")


def main():
    logger.info("=" * 60)
    logger.info("Starting AI Sentiment KDE Analysis")
    logger.info("=" * 60)

    # Ensure DB URLs are available
    if not CHAN_DATABASE_URL or not REDDIT_DATABASE_URL:
        logger.error("Database URLs not configured correctly. Exiting.")
        return

    # -------------------------
    # 1) Fetch posts
    # -------------------------
    # Adjust column names here if your schema differs
    chan_query = f"""
        SELECT board_name, post_no, comment AS text
        FROM toxicity
        WHERE board_name IN ({", ".join(["%s"] * len(CHAN_BOARDS))})
          AND comment IS NOT NULL;
    """

    reddit_query = f"""
        SELECT subreddit, post_id, titleorcomment AS text
        FROM toxicity
        WHERE subreddit IN ({", ".join(["%s"] * len(REDDIT_SUBS))})
          AND titleorcomment IS NOT NULL;
    """

    chan_df = gather_posts(
        CHAN_DATABASE_URL,
        chan_query,
        CHAN_BOARDS,
        platform_label="4chan",
        name_col="board_name",
    )
    reddit_df = gather_posts(
        REDDIT_DATABASE_URL,
        reddit_query,
        REDDIT_SUBS,
        platform_label="Reddit",
        name_col="subreddit",
    )

    all_posts = pd.concat([chan_df, reddit_df], ignore_index=True)
    logger.info(f"Total posts collected (before AI filter): {len(all_posts)}")

    # -------------------------
    # 2) Filter AI-related posts
    # -------------------------
    all_posts["is_ai"] = all_posts["text"].astype(str).apply(is_ai_post)
    ai_df = all_posts[all_posts["is_ai"]].copy()
    logger.info(f"AI-related posts: {len(ai_df)}")

    if ai_df.empty:
        logger.warning("No AI-related posts found. Exiting.")
        return

    # -------------------------
    # 3) Clean text
    # -------------------------
    ai_df["clean_text"] = ai_df["text"].astype(str).apply(clean_text)

    # -------------------------
    # 4) Sentiment (HuggingFace)
    # -------------------------
    tokenizer, model, device = load_sentiment_model()

    texts = ai_df["clean_text"].tolist()
    polarities = []
    labels = []

    logger.info("Running batched sentiment inference...")
    for i in tqdm(range(0, len(texts), BATCH_SIZE), desc="Sentiment batches"):
        batch = texts[i : i + BATCH_SIZE]
        batch_pols, batch_labels = compute_batch_polarity(
            batch, tokenizer, model, device
        )
        polarities.extend(batch_pols)
        labels.extend(batch_labels)

    ai_df["polarity"] = polarities
    ai_df["sentiment_label"] = labels

    # -------------------------
    # 5) Save results as CSV
    # -------------------------
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_path = os.path.join(OUTPUT_DIR, "ai_sentiment.csv")
    ai_df.to_csv(output_path, index=False)
    logger.info(f"Saved AI sentiment results to {output_path}")

    # -------------------------
    # 6) KDE plots (using charts.py helpers)
    # -------------------------
    kde_plot_all(
        ai_df["polarity"],
        "Sentiment Distribution for AI Discussions (All Platforms)",
    )

    kde_plot_by_platform(
        ai_df,
        "Sentiment Distribution for AI Discussions (4chan vs Reddit)",
    )

    logger.info("AI Sentiment KDE Analysis complete.")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
