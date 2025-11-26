import os
import pandas as pd

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from utils.logger import Logger
from utils.charts import kde_plot_by_platform

logger = Logger("ai_sentiment_vader_kde").get_logger()


def compute_vader_polarity(df: pd.DataFrame, text_col: str = "text") -> pd.DataFrame:
    """
    Add a 'polarity' column to df using VADER compound sentiment score.
    """
    analyzer = SentimentIntensityAnalyzer()

    def get_compound(text: str) -> float:
        if not isinstance(text, str) or not text.strip():
            return 0.0
        scores = analyzer.polarity_scores(text)
        return scores["compound"]

    logger.info("Computing VADER sentiment (compound score) for each post...")
    df["polarity"] = df[text_col].apply(get_compound)
    logger.info("Finished computing VADER polarity.")
    return df


def main():
    logger.info("=" * 60)
    logger.info("AI Sentiment KDE using VADER (4chan vs Reddit)")
    logger.info("=" * 60)

    # 1) Load the English AI-related posts sample
    input_path = os.path.join("output", "EN_ai_related_posts_sample.csv")
    if not os.path.exists(input_path):
        logger.error(f"Input file not found: {input_path}")
        return

    logger.info(f"Loading data from {input_path} ...")
    df = pd.read_csv(input_path)

    # Expect columns like: platform, community, source_type, text
    required_cols = {"platform", "text"}
    missing = required_cols - set(df.columns)
    if missing:
        logger.error(f"Missing required columns in CSV: {missing}")
        return

    logger.info(f"Total rows loaded: {len(df)}")

    # 2) Compute VADER polarity
    df = compute_vader_polarity(df, text_col="text")

    # 3) Save sentiment-annotated CSV
    os.makedirs("output", exist_ok=True)
    output_path = os.path.join("output", "EN_ai_sentiment_vader.csv")
    df.to_csv(output_path, index=False, encoding="utf-8")
    logger.info(f"Saved sentiment-annotated data to {output_path}")

    # 4) Plot KDE by platform (4chan vs Reddit)
    #    Assumes 'platform' column contains values like "4chan" and "Reddit"
    logger.info("Generating KDE plot by platform...")
    kde_plot_by_platform(
        df,
        title="Sentiment Distribution for AI Discussions (VADER, 4chan vs Reddit)",
    )

    logger.info("VADER sentiment KDE analysis complete.")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
