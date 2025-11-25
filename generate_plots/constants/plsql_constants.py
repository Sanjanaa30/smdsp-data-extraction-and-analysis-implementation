GET_CHAN_TOXICITY_QUERY = "SELECT board_name, titleorcomment, post_no, toxicity, severe_toxicity, identity_attack, insult, threat, profanity, sexually_explicit, flirtation, obscene, spam, unsubstantial FROM toxicity limit 100"

GET_REDDIT_TOXICITY_QUERY = "SELECT subreddit, titleorcomment, unique_name, toxicity, severe_toxicity, identity_attack, insult, threat, profanity, sexually_explicit, flirtation, obscene, spam, unsubstantial FROM toxicity limit 100"


# Activity Snapshot
GET_BOARD_ACITVITY_SNAPSHOT_BY_DAY = "SELECT DATE(created_at) AS day, COUNT(*) AS post_count FROM posts WHERE board_name = %s AND created_at >= %s AND created_at <  %s GROUP BY day ORDER BY day"

GET_BOARD_ACITVITY_SNAPSHOT_BY_HOUR = "SELECT DATE(created_at) AS day, EXTRACT(HOUR FROM created_at) AS hour, COUNT(*) AS post_count FROM posts WHERE board_name = %s AND created_at >= %s AND created_at <  %s GROUP BY day, hour ORDER BY day, hour"

