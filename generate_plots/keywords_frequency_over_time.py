import os
from utils.sql_utils import gather_data
from utils.logger import Logger
from constants.plsql_constants import (
    GET_COMMENTS_FROM_CHAN_CRAWLER,
    GET_COMMENTS_FROM_REDDIT_CRAWLER,
    GET_POSTS_FROM_REDDIT_CRAWLER,
)
from constants.constants import MODELS
from utils.charts import stacked_area_chart
import re
import json
from datetime import datetime, timedelta
from collections import defaultdict

logger = Logger("keywords_frequency").get_logger()

# def extract_tech_keywords(data, tech_counts):
#     for comment in data:
#         cleaned_comment = clean_html(comment)
#         lang = get_lang(cleaned_comment)

#         if lang == "en":
#             # print(board_name, post_no, cleaned_comment, country_name)

#             # Extract URLs → domains
#             urls = re.findall(r'https?://[^\s<>"]+', cleaned_comment)
#             for url in urls:
#                 domain = extract_domain(url)
#                 if domain:
#                     tech_counts[domain] += 1

#             # Remove URLs for NER
#             text_without_urls = re.sub(r'https?://[^\s<>"]+', "", cleaned_comment)

#             doc = nlp(text_without_urls)

#             # Auto-extracted "tech-ish" entities
#             for ent in doc.ents:
#                 if ent.label_ in ["ORG", "PRODUCT"]:
#                     key = ent.text.strip()
#                     tech_counts[key] += 1


def count_model_mentions_over_time(data, time_period='day'):
    """
    Count model mentions over time based on exact matches (case-insensitive).
    Returns a dictionary with timestamps and counts for each model.
    
    Args:
        data: List of tuples [(comment, timestamp), ...]
        time_period: 'day', 'week', or 'month' for grouping
    """
    # Initialize time-series data structure
    time_series = defaultdict(lambda: defaultdict(int))
    
    # Count mentions in each comment with timestamp
    for row in data:
        if row is None or len(row) < 2:
            continue
        
        # Extract comment text and timestamp from tuple
        comment = row[0] if isinstance(row, tuple) else row
        timestamp = row[1] if isinstance(row, tuple) and len(row) > 1 else None
        
        if comment is None or timestamp is None:
            continue
        
        # Normalize timestamp to the specified period
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        
        if time_period == 'day':
            time_key = timestamp.date()
        elif time_period == 'week':
            time_key = timestamp.date() - timedelta(days=timestamp.weekday())
        elif time_period == 'month':
            time_key = timestamp.replace(day=1).date()
        else:
            time_key = timestamp.date()
        
        # Convert to lowercase for case-insensitive matching
        text_lower = comment.lower()
        
        # Count each model alias
        for model_name, aliases in MODELS.items():
            for alias in aliases:
                # Use word boundaries to match exact words
                pattern = r"\b" + re.escape(alias.lower()) + r"\b"
                matches = re.findall(pattern, text_lower)
                if matches:
                    time_series[time_key][alias] += len(matches)
    
    return dict(time_series)


if __name__ == "__main__":
    logger.info("Starting model mention counting over time...")
    
    # Define date range (last 30 days or adjust as needed)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    logger.info(f"Analyzing data from {start_date.date()} to {end_date.date()}")

    # Gather data from 4chan
    CHAN_DATABASE_URL = os.environ.get("CHAN_DATABASE_URL")
    logger.info("Gathering data from 4chan /g/ board...")
    chan_data = gather_data(
        CHAN_DATABASE_URL,
        GET_COMMENTS_FROM_CHAN_CRAWLER,
        ("g", ),
    )

    # Gather data from Reddit (multiple subreddits)
    REDDIT_DATABASE_URL = os.environ.get("REDDIT_DATABASE_URL")
    subreddits = ["technology", "ArtificialInteligence", "AutoGPT"]
    
    reddit_comments_data = []
    reddit_posts_data = []
    
    for subreddit in subreddits:
        logger.info(f"Gathering data from Reddit r/{subreddit}...")
        
        comments = gather_data(
            REDDIT_DATABASE_URL,
            GET_COMMENTS_FROM_REDDIT_CRAWLER,
            (subreddit,),
        )
        reddit_comments_data.extend(comments)
        
        posts = gather_data(
            REDDIT_DATABASE_URL,
            GET_POSTS_FROM_REDDIT_CRAWLER,
            (subreddit,),
        )
        reddit_posts_data.extend(posts)

    # Combine all data
    all_data = chan_data + reddit_posts_data + reddit_comments_data
    # print(all_data)
    logger.info(f"Total comments to analyze: {len(all_data)}")

    # Count model mentions over time
    time_series_data = count_model_mentions_over_time(all_data, time_period='day')
    
    # Aggregate total counts for JSON output
    total_counts = defaultdict(int)
    for date_counts in time_series_data.values():
        for alias, count in date_counts.items():
            total_counts[alias] += count
    
    # Format aggregate results
    results = {
        "Claude 4.5 / Sonnet 4.5": total_counts.get("Claude 4.5", 0)
        + total_counts.get("Sonnet 4.5", 0),
        "Claude/Sonnet": total_counts.get("Claude", 0)
        + total_counts.get("Sonnet", 0),
        "GPT-5.1": total_counts.get("GPT-5.1", 0),
        "GPT": total_counts.get("GPT", 0),
        "Gemini 3 Pro": total_counts.get("Gemini 3 Pro", 0),
        "Gemini": total_counts.get("Gemini", 0),
    }

    # Print aggregate results as JSON
    print("\nAggregate Counts:")
    print(json.dumps(results, indent=2))
    logger.info("Model mention counting completed.")
    
    # Prepare data for stacked area chart
    if time_series_data:
        logger.info("Creating stacked area chart over time...")
        
        # Define categories for grouping
        model_categories = {
            "Claude 4.5 / Sonnet 4.5": ["Claude 4.5", "Sonnet 4.5"],
            "Claude/Sonnet": ["Claude", "Sonnet"],
            "GPT-5.1": ["GPT-5.1"],
            "GPT": ["GPT"],
            "Gemini 3 Pro": ["Gemini 3 Pro"],
            "Gemini": ["Gemini"]
        }
        
        stacked_area_chart(
            time_series_data,
            "Date",
            "Mention Count",
            "AI Model Mentions Over Time in Social Media",
            categories=model_categories
        )
        logger.info("Visualization completed.")
    else:
        logger.warning("No time-series data available for visualization.")
