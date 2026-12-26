from contextlib import contextmanager
from typing import Any, Generator
import snowflake.connector
from snowflake.connector import DictCursor
from app.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class SnowflakeConnector:
    @contextmanager
    def get_connection(self) -> Generator[snowflake.connector.SnowflakeConnection, None, None]:
        conn = snowflake.connector.connect(
            account=settings.SNOWFLAKE_ACCOUNT,
            user=settings.SNOWFLAKE_USER,
            password=settings.SNOWFLAKE_PASSWORD,
            warehouse=settings.SNOWFLAKE_WAREHOUSE,
            database=settings.SNOWFLAKE_DATABASE,
            schema=settings.SNOWFLAKE_SCHEMA,
            role=settings.SNOWFLAKE_ROLE,
        )
        try:
            yield conn
        finally:
            conn.close()

    def fetch_all(self, query: str, params: tuple | None = None) -> list[dict[str, Any]]:
        with self.get_connection() as conn:
            with conn.cursor(DictCursor) as cur:
                cur.execute(query, params)
                return cur.fetchall()

    def fetch_one(self, query: str, params: tuple | None = None) -> dict[str, Any] | None:
        with self.get_connection() as conn:
            with conn.cursor(DictCursor) as cur:
                cur.execute(query, params)
                return cur.fetchone()

    def execute(self, query: str, params: tuple | None = None) -> int:
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, params)
                conn.commit()
                return cur.rowcount or 0


sf = SnowflakeConnector()
