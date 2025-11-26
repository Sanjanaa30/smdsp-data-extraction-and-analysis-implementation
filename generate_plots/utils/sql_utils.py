from utils.plsql import PLSQL
from utils.logger import Logger

logger = Logger("SQL UTILS").get_logger()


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
