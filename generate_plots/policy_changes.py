import os
from utils.logger import Logger
from utils.plsql import PLSQL
from constants.constants import POLICY_KEYWORDS
from datetime import datetime, timedelta
from collections import defaultdict
import re

logger = Logger("POLICY_CHANGES").get_logger()


def build_keyword_pattern(keywords):
    """
    Build a regex pattern to match any of the keywords (case-insensitive).
    
    Args:
        keywords: List of keywords to search for
    
    Returns:
        str: Regex pattern
    """
    # Escape special regex characters and join with OR
    escaped = [re.escape(kw.lower()) for kw in keywords]
    return r'\b(' + '|'.join(escaped) + r')\b'


def count_policy_mentions_by_date(data_source, data_type="4chan"):
    """
    Count policy keyword mentions by date and platform.
    
    Args:
        data_source: List of tuples from database
        data_type: "4chan" or "reddit"
    
    Returns:
        dict: {date: count}
    """
    daily_counts = defaultdict(int)
    pattern = build_keyword_pattern(POLICY_KEYWORDS)
    
    for row in data_source:
        if not row or len(row) < 2:
            continue
        
        # row format: (text_content, timestamp)
        text_content = row[0]
        timestamp = row[1]
        
        if not text_content:
            continue
        
        # Check if any policy keyword is mentioned
        if re.search(pattern, text_content.lower()):
            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            elif isinstance(timestamp, int):
                # Unix timestamp
                timestamp = datetime.utcfromtimestamp(timestamp)
            
            date = timestamp.date()
            daily_counts[date] += 1
    
    return dict(daily_counts)


def query_policy_data(db_url, boards_or_subreddits, start_date, end_date, data_type="4chan"):
    """
    Query database for posts/comments containing policy keywords.
    
    Args:
        db_url: Database connection URL
        boards_or_subreddits: List of boards (4chan) or subreddits (reddit)
        start_date: Start date for query
        end_date: End date for query
        data_type: "4chan" or "reddit"
    
    Returns:
        list: Query results
    """
    plsql = PLSQL(database_url=db_url)
    
    try:
        if data_type == "4chan":
            # Query 4chan posts
            query = """
            SELECT COALESCE(comment, '') || ' ' AS text_content,
                   created_at
            FROM posts
            WHERE board_name = ANY(%s)
              AND created_at >= %s
              AND created_at < %s
            ORDER BY created_at
            """
            params = (boards_or_subreddits, start_date, end_date)
            
        else:  # reddit
            # Query Reddit posts and comments
            query_posts = """
            SELECT COALESCE(title, '') || ' ' || 
                   COALESCE(post_details->>'selftext', '') AS text_content,
                   created_timestamp
            FROM posts
            WHERE subreddit = ANY(%s)
              AND created_timestamp >= %s
              AND created_timestamp < %s
            """
            
            query_comments = """
            SELECT body AS text_content,
                   created_timestamp
            FROM comments
            WHERE subreddit = ANY(%s)
              AND created_timestamp >= %s
              AND created_timestamp < %s
            """
            
            # Execute both queries and combine results
            posts_results = plsql.get_data_from(query_posts, (boards_or_subreddits, start_date, end_date))
            comments_results = plsql.get_data_from(query_comments, (boards_or_subreddits, start_date, end_date))
            
            plsql.close_connection()
            return posts_results + comments_results
        
        results = plsql.get_data_from(query, params)
        logger.info(f"Total Result for {boards_or_subreddits} is {len(results)}")
        plsql.close_connection()
        return results
        
    except Exception as e:
        logger.error(f"Error querying database: {e}")
        plsql.close_connection()
        raise


def visualize_policy_timeline(combined_data, announcement_date, title="Policy Discussion Timeline"):
    """
    Visualize policy-related discussions around an announcement date.
    
    Args:
        combined_data: Dictionary with dates and platform counts {date: {platform: count}}
        announcement_date: Date of the policy announcement
        title: Chart title
    """
    import matplotlib.pyplot as plt
    from utils.fileUtils import save_plot
    
    if not combined_data:
        logger.warning("No data to visualize")
        return
    
    # Get all dates and platforms
    dates = sorted(combined_data.keys())
    all_platforms = set()
    for date_counts in combined_data.values():
        all_platforms.update(date_counts.keys())
    
    platforms = sorted(all_platforms)
    
    # Prepare data for plotting
    data_by_platform = {platform: [] for platform in platforms}
    
    for date in dates:
        date_counts = combined_data[date]
        for platform in platforms:
            data_by_platform[platform].append(date_counts.get(platform, 0))
    
    # Create the plot
    fig, ax = plt.subplots(figsize=(14, 7))
    # Define colors for platforms
    colors = {
        '4chan': '#FF6B6B',
        'reddit': '#4ECDC4',
        'pol': '#E74C3C',
        'int': '#F39C12',
        'geopolitics': '#3498DB',
        'technology': '#2ECC71',
        'artificialintelligence': '#9B59B6',
    }
    
    # Plot each platform
    for platform in platforms:
        ax.plot(
            range(len(dates)),
            data_by_platform[platform],
            marker='o',
            linewidth=2,
            markersize=5,
            label=platform,
            color=colors.get(platform, '#34495E'),
            alpha=0.8
        )
    
    # Add vertical line for announcement date
    if announcement_date:
        announcement_idx = None
        for i, date in enumerate(dates):
            if date >= announcement_date.date():
                announcement_idx = i
                break
        
        if announcement_idx is not None:
            ax.axvline(
                x=announcement_idx,
                color='gray',
                linestyle='--',
                linewidth=2,
                label=f'Announcement ({announcement_date.date()})',
                alpha=0.7
            )
    
    # Customize the chart
    ax.set_xlabel('Date', fontsize=13, fontweight='bold')
    ax.set_ylabel('Number of Policy-Related Posts/Comments in Hundreds', fontsize=13, fontweight='bold')
    ax.set_title(title, fontsize=15, fontweight='bold', pad=20)
    
    # Format x-axis with dates
    x_ticks = range(0, len(dates), max(1, len(dates) // 15))
    ax.set_xticks(x_ticks)
    ax.set_xticklabels([str(dates[i]) for i in x_ticks], rotation=45, ha='right')
    
    # Add legend
    ax.legend(loc='upper left', fontsize=10, framealpha=0.9)
    
    # Add grid
    ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.7)
    
    # Adjust layout and save
    plt.tight_layout()
    save_plot(plt, title)
    
    # Display the plot
    plt.show()


if __name__ == "__main__":
    logger.info("Starting policy changes analysis...")
    
    # Define event date and window
    announcement_date = datetime(2025, 11, 9)  # Change to your event date
    window_days = 30
    start_date = datetime(2025, 11, 1)
    end_date = announcement_date + timedelta(days=window_days)
    
    logger.info(f"Event date: {announcement_date.date()}")
    logger.info(f"Analysis window: {start_date.date()} to {end_date.date()}")
    logger.info(f"Policy keywords: {', '.join(POLICY_KEYWORDS[:5])}... ({len(POLICY_KEYWORDS)} total)")
    
    # Get database URLs
    CHAN_DATABASE_URL = os.environ.get("CHAN_DATABASE_URL")
    REDDIT_DATABASE_URL = os.environ.get("REDDIT_DATABASE_URL")
    
    # Define boards and subreddits to analyze
    chan_boards = ['pol', 'int']  # Politics and International boards
    reddit_subreddits = ['geopolitics']
    
    # Query 4chan data
    logger.info(f"Querying 4chan boards: {', '.join(chan_boards)}...")
    chan_data = query_policy_data(
        CHAN_DATABASE_URL,
        chan_boards,
        start_date,
        end_date,
        data_type="4chan"
    )
    logger.info(f"Retrieved {len(chan_data)} 4chan posts")
    
    # Query Reddit data
    logger.info(f"Querying Reddit subreddits: {', '.join(reddit_subreddits)}...")
    reddit_data = query_policy_data(
        REDDIT_DATABASE_URL,
        reddit_subreddits,
        start_date,
        end_date,
        data_type="reddit"
    )
    logger.info(f"Retrieved {len(reddit_data)} Reddit posts/comments")
    
    # Count mentions by date and platform
    logger.info("Analyzing policy keyword mentions...")
    chan_counts = count_policy_mentions_by_date(chan_data, "4chan")
    reddit_counts = count_policy_mentions_by_date(reddit_data, "reddit")
    
    # Combine into single structure
    combined_data = defaultdict(lambda: defaultdict(int))
    
    for date, count in chan_counts.items():
        combined_data[date]['4chan'] = count
    
    for date, count in reddit_counts.items():
        combined_data[date]['reddit'] = count
    
    combined_data = dict(combined_data)
    
    # Calculate statistics
    total_mentions = sum(chan_counts.values()) + sum(reddit_counts.values())
    logger.info(f"Total policy-related mentions found: {total_mentions}")
    logger.info(f"  4chan: {sum(chan_counts.values())}")
    logger.info(f"  Reddit: {sum(reddit_counts.values())}")
    
    # Visualize
    logger.info("Creating visualization...")
    visualize_policy_timeline(
        combined_data,
        announcement_date,
        f"U.S. 100% Additional Tariff on Chinese Port Equipment (Effective {announcement_date.date()})"
    )
    
    logger.info("Analysis completed.")
