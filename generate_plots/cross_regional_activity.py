import os
from utils.sql_utils import gather_data
from utils.logger import Logger
from utils.charts import line_chart
from constants.plsql_constants import (
    GET_CHAN_POSTS_WITH_REGION,
    GET_REDDIT_POSTS_WITH_TIMESTAMP,
    GET_REDDIT_COMMENTS_WITH_TIMESTAMP,
)
from datetime import datetime, timedelta
from collections import defaultdict
import numpy as np

logger = Logger("cross_regional_activity").get_logger()


def infer_region_from_utc_hour(utc_hour):
    """
    Infer the region based on UTC hour of posting.

    Args:
        utc_hour: Hour in UTC (0-23)

    Returns:
        str: Region name
    """
    if 12 <= utc_hour < 18:
        return "US (East Coast)"
    elif 18 <= utc_hour < 24:
        # Could be either US West Coast or EU Central Europe
        # We'll split this or use additional logic if needed
        return "US (West Coast) / EU"
    elif 0 <= utc_hour < 6:
        # Could be India or Australia (overlapping times)
        return "India / Australia"
    elif 6 <= utc_hour < 12:
        return "China / Australia"
    else:
        return "Unknown"


def infer_region_precise(utc_hour):
    """
    More precise region inference with overlapping times handled.

    Args:
        utc_hour: Hour in UTC (0-23)

    Returns:
        list: Possible regions for this hour
    """
    regions = []

    # US East Coast: 12:00–18:00 UTC
    if 12 <= utc_hour < 18:
        regions.append("US (East Coast)")

    # US West Coast: 18:00–23:00 UTC
    if 18 <= utc_hour < 24:
        regions.append("US (West Coast)")

    # EU Central Europe: 18:00–23:00 UTC
    if 18 <= utc_hour < 24:
        regions.append("EU (Central Europe)")

    # India: 00:00–06:00 UTC
    if 0 <= utc_hour < 6:
        regions.append("India")

    # China: 06:00–12:00 UTC
    if 6 <= utc_hour < 12:
        regions.append("China")

    # Australia: 02:00–08:00 UTC
    if 2 <= utc_hour < 8:
        regions.append("Australia")

    return regions if regions else ["Unknown"]


def map_country_to_region(country_name):
    """
    Map 4chan country_name to region.

    Args:
        country_name: Country name from 4chan

    Returns:
        str: Region name
    """
    if not country_name:
        return "Unknown"

    country_name = country_name.lower()

    # Define country to region mapping
    us_countries = ["united states", "usa", "us", "america"]
    eu_countries = [
        "germany",
        "france",
        "uk",
        "united kingdom",
        "italy",
        "spain",
        "netherlands",
        "belgium",
        "poland",
        "sweden",
        "norway",
        "denmark",
        "finland",
        "austria",
        "portugal",
        "greece",
        "czech republic",
        "switzerland",
        "ireland",
        "romania",
        "hungary",
    ]
    china_countries = ["china", "hong kong", "macau"]
    india_countries = ["india"]
    australia_countries = ["australia", "new zealand"]

    for country in us_countries:
        if country in country_name:
            return "US"

    for country in eu_countries:
        if country in country_name:
            return "EU (Central Europe)"

    for country in china_countries:
        if country in country_name:
            return "China"

    for country in india_countries:
        if country in country_name:
            return "India"

    for country in australia_countries:
        if country in country_name:
            return "Australia"

    return "Other"


def aggregate_posts_by_region_and_date(data_source, data_type="reddit"):
    """
    Aggregate post volume by region and date.

    Args:
        data_source: List of tuples from database
        data_type: "reddit" or "4chan"

    Returns:
        dict: {date: {region: count}}
    """
    daily_regional_counts = defaultdict(lambda: defaultdict(int))

    for row in data_source:
        if not row:
            continue

        if data_type == "4chan":
            # (post_no, country_name, post_time, created_at)
            if len(row) < 4:
                continue
                
            country_name = row[1]
            post_time = row[2]  # Unix timestamp
            timestamp = row[3]

            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))

            # If country_name is unknown/null, use post_time to infer region
            if not country_name or country_name.lower() in ['unknown', 'none', '']:
                # Convert Unix timestamp to datetime and get UTC hour
                if post_time:
                    post_datetime = datetime.utcfromtimestamp(post_time)
                    utc_hour = post_datetime.hour
                    
                    # Get all possible regions for this hour
                    possible_regions = infer_region_precise(utc_hour)
                    
                    # Distribute the count among possible regions
                    date = timestamp.date()
                    weight = 1.0 / len(possible_regions)
                    for region in possible_regions:
                        daily_regional_counts[date][region] += weight
                else:
                    # If no post_time either, mark as Unknown
                    date = timestamp.date()
                    daily_regional_counts[date]["Unknown"] += 1
            else:
                # Use country_name to map to region
                region = map_country_to_region(country_name)
                date = timestamp.date()
                daily_regional_counts[date][region] += 1

        elif data_type == "reddit":
            # (unique_name/comment_id, created_at_unix, created_timestamp)
            if len(row) < 3:
                continue
                
            timestamp = row[2]

            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))

            utc_hour = timestamp.hour

            # Get all possible regions for this hour (handles overlaps)
            possible_regions = infer_region_precise(utc_hour)

            # Distribute the count evenly among possible regions
            date = timestamp.date()
            weight = 1.0 / len(possible_regions)
            for region in possible_regions:
                daily_regional_counts[date][region] += weight

    return dict(daily_regional_counts)


def visualize_regional_activity(
    regional_data, title="Cross-Regional Post Activity Over Time"
):
    """
    Create a line chart showing post volume by region over time.

    Args:
        regional_data: {date: {region: count}}
        title: Chart title
    """
    if not regional_data:
        logger.warning("No data to visualize")
        return

    # Use the reusable line_chart function
    line_chart(regional_data, "Date", "Post Volume", title)


def analyze_cross_regional_effects(regional_data, lag_days=1):
    """
    Analyze if spikes in one region precede spikes in another region.

    Args:
        regional_data: {date: {region: count}}
        lag_days: Number of days to check for lagged effects

    Returns:
        dict: Correlation results
    """
    dates = sorted(regional_data.keys())
    all_regions = set()
    for date_counts in regional_data.values():
        all_regions.update(date_counts.keys())

    regions = sorted(all_regions)

    # Prepare time series for each region
    region_series = {region: [] for region in regions}
    for date in dates:
        date_counts = regional_data[date]
        for region in regions:
            region_series[region].append(date_counts.get(region, 0))

    logger.info("\\nCross-Regional Effect Analysis:")
    logger.info(f"Analyzing {lag_days}-day lag effects\\n")

    # Calculate lagged correlations
    correlations = {}

    for region1 in regions:
        for region2 in regions:
            if region1 == region2:
                continue

            series1 = np.array(region_series[region1])
            series2 = np.array(region_series[region2])

            # Check if region1 spike precedes region2 spike
            if len(series1) > lag_days and len(series2) > lag_days:
                series1_lagged = series1[:-lag_days]
                series2_future = series2[lag_days:]

                # Calculate correlation
                if len(series1_lagged) > 0 and len(series2_future) > 0:
                    correlation = np.corrcoef(series1_lagged, series2_future)[0, 1]

                    if not np.isnan(correlation) and abs(correlation) > 0.3:
                        correlations[f"{region1} -> {region2}"] = correlation
                        logger.info(
                            f"{region1} -> {region2} ({lag_days}d lag): {correlation:.3f}"
                        )

    return correlations


if __name__ == "__main__":
    logger.info("Starting cross-regional activity analysis...")

    # Define date range
    end_date = datetime.now()
    start_date = datetime(2025, 11, 14)

    logger.info(f"Analyzing data from {start_date.date()} to {end_date.date()}")

    # Gather data from 4chan
    CHAN_DATABASE_URL = os.environ.get("CHAN_DATABASE_URL")
    logger.info("Gathering data from 4chan /g/ board...")
    chan_data = gather_data(
        CHAN_DATABASE_URL,
        GET_CHAN_POSTS_WITH_REGION,
        (start_date, end_date),
    )

    # Gather data from Reddit
    REDDIT_DATABASE_URL = os.environ.get("REDDIT_DATABASE_URL")

    reddit_posts_data = []
    reddit_comments_data = []

    logger.info("Gathering posts from Reddit...")
    posts = gather_data(
        REDDIT_DATABASE_URL,
        GET_REDDIT_POSTS_WITH_TIMESTAMP,
        (start_date, end_date),
    )
    reddit_posts_data.extend(posts)

    logger.info("Gathering comments from Reddit...")
    comments = gather_data(
        REDDIT_DATABASE_URL,
        GET_REDDIT_COMMENTS_WITH_TIMESTAMP,
        (start_date, end_date),
    )
    reddit_comments_data.extend(comments)

    logger.info(f"Total 4chan posts: {len(chan_data)}")
    logger.info(f"Total Reddit posts: {len(reddit_posts_data)}")
    logger.info(f"Total Reddit comments: {len(reddit_comments_data)}")

    # Aggregate by region and date
    logger.info("Aggregating data by region and date...")
    chan_regional_data = aggregate_posts_by_region_and_date(chan_data, "4chan")
    reddit_posts_regional_data = aggregate_posts_by_region_and_date(
        reddit_posts_data, "reddit"
    )
    reddit_comments_regional_data = aggregate_posts_by_region_and_date(
        reddit_comments_data, "reddit"
    )

    # Combine all regional data
    combined_regional_data = defaultdict(lambda: defaultdict(float))

    for date, regions in chan_regional_data.items():
        for region, count in regions.items():
            combined_regional_data[date][region] += count

    for date, regions in reddit_posts_regional_data.items():
        for region, count in regions.items():
            combined_regional_data[date][region] += count

    for date, regions in reddit_comments_regional_data.items():
        for region, count in regions.items():
            combined_regional_data[date][region] += count

    combined_regional_data = dict(combined_regional_data)

    logger.info("Creating visualization...")
    visualize_regional_activity(combined_regional_data)

    logger.info("Analyzing cross-regional effects...")
    correlations = analyze_cross_regional_effects(combined_regional_data, lag_days=1)

    if correlations:
        logger.info("\\nSignificant cross-regional correlations found:")
        for pair, corr in sorted(
            correlations.items(), key=lambda x: abs(x[1]), reverse=True
        ):
            logger.info(f"  {pair}: {corr:.3f}")
    else:
        logger.info("No significant cross-regional correlations found")

    logger.info("Analysis completed.")
