import os
import re
import pandas as pd

from utils.plsql import PLSQL
from utils.logger import Logger
from constants.constants import AI_KEYWORDS

logger = Logger("prepare_ai_posts_sample").get_logger()


# ---------- strict AI detector (Python side) ----------

def is_ai_post_strict(text: str) -> bool:
    """
    Stricter AI-post detector in Python.

    - For long keywords (len > 3): use simple substring match.
    - For short keywords (len <= 3, like 'ai', 'ml', 'rag'):
      use word-boundary regex \\b...\\b to avoid matching
      'ai' inside 'paid', 'again', 'brain', etc.
    """
    if not text:
        return False

    t = text.lower()

    short_keywords = [kw for kw in AI_KEYWORDS if len(kw) <= 3]
    long_keywords = [kw for kw in AI_KEYWORDS if len(kw) > 3]

    # First, check long keywords via substring
    for kw in long_keywords:
        if kw in t:
            return True

    # Then, check short keywords using word boundaries
    for kw in short_keywords:
        pattern = r"\b" + re.escape(kw) + r"\b"
        if re.search(pattern, t):
            return True

    return False


# ---------- DB helpers ----------

def gather_from_reddit_comments(database_url: str, subreddits: list[str]):
    """
    Fetch rows from Reddit 'comments' table:
      subreddit, body -> text
    """
    plsql = None
    try:
        logger.info("Gathering Reddit comments...")
        plsql = PLSQL(database_url=database_url)

        all_records = []

        for sub in subreddits:
            query = f"""
            SELECT
                subreddit,
                body AS text
            FROM comments
            WHERE subreddit = '{sub}'
              AND body IS NOT NULL;
            """
            rows = plsql.get_data_from(query)
            logger.info(f"Reddit comments fetched for subreddit '{sub}': {len(rows)}")

            for (subreddit, text) in rows:
                all_records.append(
                    {
                        "platform": "Reddit",
                        "community": subreddit,
                        "source_type": "comment",
                        "text": text,
                    }
                )

        return all_records

    except Exception as e:
        logger.error(f"Error gathering Reddit comments: {e}")
        raise
    finally:
        if plsql is not None:
            plsql.close_connection()
            logger.debug("Reddit comments DB connection closed.")


def gather_from_reddit_posts(database_url: str, subreddits: list[str]):
    """
    Fetch rows from Reddit 'posts' table:
      subreddit, title -> text
    """
    plsql = None
    try:
        logger.info("Gathering Reddit posts...")
        plsql = PLSQL(database_url=database_url)

        all_records = []

        for sub in subreddits:
            query = f"""
            SELECT
                subreddit,
                title AS text
            FROM posts
            WHERE subreddit = '{sub}'
              AND title IS NOT NULL;
            """
            rows = plsql.get_data_from(query)
            logger.info(f"Reddit posts fetched for subreddit '{sub}': {len(rows)}")

            for (subreddit, text) in rows:
                all_records.append(
                    {
                        "platform": "Reddit",
                        "community": subreddit,
                        "source_type": "post",
                        "text": text,
                    }
                )

        return all_records

    except Exception as e:
        logger.error(f"Error gathering Reddit posts: {e}")
        raise
    finally:
        if plsql is not None:
            plsql.close_connection()
            logger.debug("Reddit posts DB connection closed.")


def gather_from_4chan_posts(database_url: str, boards: list[str]):
    """
    Fetch rows from 4chan 'posts' table:
      board_name, subject, comment

    We treat subject and comment as separate text sources:
      - source_type='subject'
      - source_type='comment'
    """
    plsql = None
    try:
        logger.info("Gathering 4chan posts...")
        plsql = PLSQL(database_url=database_url)

        all_records = []

        for board in boards:
            query = f"""
            SELECT
                board_name,
                subject,
                comment
            FROM posts
            WHERE board_name = '{board}';
            """
            rows = plsql.get_data_from(query)
            logger.info(f"4chan posts fetched for board '{board}': {len(rows)}")

            for (board_name, subject, comment) in rows:
                # Subject as one text row (if not null/empty)
                if subject:
                    all_records.append(
                        {
                            "platform": "4chan",
                            "community": board_name,
                            "source_type": "subject",
                            "text": subject,
                        }
                    )
                # Comment as another text row
                if comment:
                    all_records.append(
                        {
                            "platform": "4chan",
                            "community": board_name,
                            "source_type": "comment",
                            "text": comment,
                        }
                    )

        return all_records

    except Exception as e:
        logger.error(f"Error gathering 4chan posts: {e}")
        raise
    finally:
        if plsql is not None:
            plsql.close_connection()
            logger.debug("4chan posts DB connection closed.")


# ---------- main ----------

def main():
    logger.info("=" * 60)
    logger.info("Preparing AI-related post sample (all posts -> filter AI keywords)")
    logger.info("=" * 60)

    CHAN_DATABASE_URL = os.environ.get("CHAN_DATABASE_URL")
    REDDIT_DATABASE_URL = os.environ.get("REDDIT_DATABASE_URL")

    if not CHAN_DATABASE_URL or not REDDIT_DATABASE_URL:
        logger.error("CHAN_DATABASE_URL or REDDIT_DATABASE_URL not set in environment.")
        return

    reddit_subreddits = ["technology", "ArtificialInteligence", "AutoGPT", "geopolitics"]
    chan_boards = ["pol", "g", "int"]

    all_records = []

    # 1) Reddit comments
    reddit_comments = gather_from_reddit_comments(REDDIT_DATABASE_URL, reddit_subreddits)
    all_records.extend(reddit_comments)

    # 2) Reddit posts
    reddit_posts = gather_from_reddit_posts(REDDIT_DATABASE_URL, reddit_subreddits)
    all_records.extend(reddit_posts)

    # 3) 4chan posts (subject + comment)
    chan_posts = gather_from_4chan_posts(CHAN_DATABASE_URL, chan_boards)
    all_records.extend(chan_posts)

    if not all_records:
        logger.warning("No posts collected from any source. Check table names and queries.")
        return

    # ---------- Build DataFrame ----------
    df = pd.DataFrame(all_records, columns=["platform", "community", "source_type", "text"])
    logger.info(f"Total posts collected BEFORE AI filter: {len(df)}")

    # ---------- Apply AI keyword filter (strict) ----------
    df["text"] = df["text"].astype(str)

    before_count = len(df)
    df = df[df["text"].apply(is_ai_post_strict)]
    after_count = len(df)

    logger.info(
        f"Posts AFTER AI keyword filtering: {after_count} "
        f"(removed {before_count - after_count} non-AI posts)"
    )

    # Optional: log per-platform counts
    logger.info(f"Per-platform counts after AI filter:\n{df['platform'].value_counts().to_dict()}")
    logger.info(f"Per-community counts after AI filter:\n{df['community'].value_counts().to_dict()}")

    if df.empty:
        logger.warning("No AI-related posts found after filtering. Check AI_KEYWORDS or data.")
        return

    # ---------- Save final CSV ----------
    os.makedirs("output", exist_ok=True)
    out_path = os.path.join("output", "ai_related_posts_sample.csv")
    df.to_csv(out_path, index=False, encoding="utf-8")
    logger.info(f"Saved AI-only posts sample to {out_path}")

    logger.info("AI-related post sampling completed.")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
