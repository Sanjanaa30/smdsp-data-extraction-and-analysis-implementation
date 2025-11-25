from utils.logger import Logger
from utils.plsql import PLSQL
import os
from constants.plsql_constants import (
    GET_BOARD_ACITVITY_SNAPSHOT_BY_DAY,
    GET_BOARD_ACITVITY_SNAPSHOT_BY_HOUR,
)
from utils.charts import line_chart

logger = Logger("activity_snapshot").get_logger()


def gather_data(database_url, query, params=None):
    try:
        logger.info(f"Gathering data from database with query limit: {params}")
        plsql = PLSQL(database_url=database_url)
        result = plsql.get_data_from(query, params)
        logger.info(f"Successfully retrieved {len(result)} records from database")
        return result
    except Exception as e:
        logger.error(f"Got an exception in gathering data: {e}")
        raise
    finally:
        plsql.close_connection()
        logger.debug("Database connection closed")


board_name = input("Enter the board Name ")
start_date = input("Enter Start Data -> Provide date in this (yyyy-MM-dd) format")
end_date = input("Enter End Data -> Provide date in this (yyyy-MM-dd) format")
CHAN_DATABASE_URL = os.environ.get("CHAN_DATABASE_URL")
if board_name == "":
    board_name = "pol"
if start_date == "":
    start_date = "2025-11-01"
if end_date == "":
    end_date = "2025-11-15"
data = gather_data(
    CHAN_DATABASE_URL,
    GET_BOARD_ACITVITY_SNAPSHOT_BY_DAY,
    (board_name, start_date, end_date),
)
print(data)
line_chart(
    data, "Date", "Number of Posts", "Daily Post Counts on /pol/ (Nov 1-14, 2025)"
)

data = gather_data(
    CHAN_DATABASE_URL,
    GET_BOARD_ACITVITY_SNAPSHOT_BY_HOUR,
    (board_name, "2025-11-20", "2025-11-21"),
)

# Convert hourly data to a format suitable for line chart
# Each tuple is (day, hour, post_count)
# Combine day and hour into a single label
formatted_data = []
for day, hour, count in data:
    label = f"{day} {int(hour):02d}:00"
    formatted_data.append((label, count))

line_chart(
    formatted_data,
    "Date & Hour",
    "Number of Posts",
    "Hourly Post Counts on /pol/ (Nov 20, 2025)",
)
