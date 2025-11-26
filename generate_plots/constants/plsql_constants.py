GET_CHAN_TOXICITY_QUERY = "SELECT board_name, titleorcomment, post_no, toxicity, severe_toxicity, identity_attack, insult, threat, profanity, sexually_explicit, flirtation, obscene, spam, unsubstantial FROM toxicity limit 100"

GET_REDDIT_TOXICITY_QUERY = "SELECT subreddit, titleorcomment, unique_name, toxicity, severe_toxicity, identity_attack, insult, threat, profanity, sexually_explicit, flirtation, obscene, spam, unsubstantial FROM toxicity limit 100"


# Activity Snapshot
GET_BOARD_ACITVITY_SNAPSHOT_BY_DAY = "SELECT DATE(created_at) AS day, COUNT(*) AS post_count FROM posts WHERE board_name = %s AND created_at >= %s AND created_at <  %s GROUP BY day ORDER BY day"

GET_BOARD_ACITVITY_SNAPSHOT_BY_HOUR = "SELECT DATE(created_at) AS day, EXTRACT(HOUR FROM created_at) AS hour, COUNT(*) AS post_count FROM posts WHERE board_name = %s AND created_at >= %s AND created_at <  %s GROUP BY day, hour ORDER BY day, hour"

# AI Modals Keywords Frequency Over Time
GET_COMMENTS_FROM_CHAN_CRAWLER = (
    "SELECT comment, created_at FROM posts WHERE board_name = %s ORDER BY created_at"
)

GET_POSTS_FROM_REDDIT_CRAWLER = "SELECT title, created_timestamp FROM posts WHERE subreddit = %s ORDER BY created_timestamp"

GET_COMMENTS_FROM_REDDIT_CRAWLER = "SELECT body, created_timestamp FROM comments WHERE subreddit = %s ORDER BY created_timestamp"

# Cross-Regional Activity Analysis
GET_CHAN_POSTS_WITH_REGION = "SELECT post_no, country_name, post_time, created_at FROM posts WHERE created_at >= %s AND created_at < %s ORDER BY created_at"

GET_REDDIT_POSTS_WITH_TIMESTAMP = "SELECT unique_name, created_at, created_timestamp FROM posts WHERE created_timestamp >= %s AND created_timestamp < %s ORDER BY created_timestamp"

GET_REDDIT_COMMENTS_WITH_TIMESTAMP = "SELECT comment_id, created_utc, created_timestamp FROM comments WHERE created_timestamp >= %s AND created_timestamp < %s ORDER BY created_timestamp"

# Policy Changes
CHAN_DATA_POLICY_KEYWORDS = (
    "SELECT board_name AS platform, to_timestamp(post_time)::date AS post_date FROM posts WHERE board_name IN ('pol','int') AND (LOWER(comment) ~ ANY (ARRAY[{','.join(["
    '%"+kw+"%'
    " for kw in %s])}]) OR LOWER(subject) ~ ANY (ARRAY[{','.join(["
    '%"+kw+"%'
    " for kw in %s])}])) AND to_timestamp(post_time) BETWEEN :start AND :end"
)

REDDIT_DATA_POLICY_KEYWORDS = "SELECT subreddit AS platform, to_timestamp(created_at)::date AS post_date FROM posts WHERE subreddit = 'geopolitics' AND (LOWER(title) ~ ANY (  ARRAY[{','.join(["'%"+kw+"%'" for kw in %s])}] ) OR LOWER(post_details->>'selftext') ~ ANY (  ARRAY[{','.join(["'%"+kw+"%'" for kw in %s])}] )) AND to_timestamp(created_at) BETWEEN :start AND :end  UNION ALL  SELECT subreddit AS platform, to_timestamp(created_utc)::date AS post_date FROM comments WHERE subreddit = 'geopolitics' AND LOWER(body) ~ ANY (  ARRAY[{','.join(["'%"+kw+"%'" for kw in %s])}] ) AND to_timestamp(created_utc) BETWEEN :start AND :end"
