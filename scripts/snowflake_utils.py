import os
import logging
from typing import Optional, Dict, Any
import snowflake.connector
from snowflake.connector import SnowflakeConnection
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class SnowflakeUtils:
    """Utility class for Snowflake database operations."""

    def __init__(self):
        self.connection: Optional[SnowflakeConnection] = None
        self.account = os.getenv('SNOWFLAKE_ACCOUNT')
        self.user = os.getenv('SNOWFLAKE_USER')
        self.password = os.getenv('SNOWFLAKE_PASSWORD')
        self.database = os.getenv('SNOWFLAKE_DATABASE')
        self.schema = os.getenv('SNOWFLAKE_SCHEMA')
        self.warehouse = os.getenv('SNOWFLAKE_WAREHOUSE')

        if not all([self.account, self.user, self.password, self.database, self.schema, self.warehouse]):
            raise ValueError("Missing required Snowflake environment variables")

    def connect(self) -> SnowflakeConnection:
        """Establish connection to Snowflake."""
        try:
            self.connection = snowflake.connector.connect(
                account=self.account,
                user=self.user,
                password=self.password,
                database=self.database,
                schema=self.schema,
                warehouse=self.warehouse
            )
            logger.info("Successfully connected to Snowflake")
            return self.connection
        except Exception as e:
            logger.error(f"Failed to connect to Snowflake: {e}")
            raise

    def disconnect(self):
        """Close Snowflake connection."""
        if self.connection:
            self.connection.close()
            logger.info("Disconnected from Snowflake")

    def execute_query(self, query: str, params: Optional[tuple] = None) -> list:
        """Execute a SELECT query and return results."""
        if not self.connection:
            self.connect()

        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, params or ())
                results = cursor.fetchall()
                logger.debug(f"Executed query: {query}")
                return results
        except Exception as e:
            logger.error(f"Failed to execute query: {e}")
            raise

    def execute_dml(self, query: str, params: Optional[tuple] = None) -> int:
        """Execute an INSERT, UPDATE, or DELETE query and return affected rows."""
        if not self.connection:
            self.connect()

        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, params or ())
                affected_rows = cursor.rowcount
                self.connection.commit()
                logger.debug(f"Executed DML query, affected rows: {affected_rows}")
                return affected_rows
        except Exception as e:
            logger.error(f"Failed to execute DML query: {e}")
            self.connection.rollback()
            raise

    def create_table_if_not_exists(self, table_name: str, schema: str):
        """Create table if it doesn't exist."""
        query = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            {schema}
        )
        """
        self.execute_dml(query)
        logger.info(f"Ensured table {table_name} exists")

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()