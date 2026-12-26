from contextlib import contextmanager
import snowflake.connector
from snowflake.connector import DictCursor
from app.config import settings


class SnowflakeConnector:
    @contextmanager
    def get_connection(self):
        conn = snowflake.connector.connect(
            account=settings.SNOWFLAKE_ACCOUNT,
            user=settings.SNOWFLAKE_USER,
            password=settings.SNOWFLAKE_PASSWORD,
            warehouse=settings.SNOWFLAKE_WAREHOUSE,
            database=settings.SNOWFLAKE_DATABASE,
            schema=settings.SNOWFLAKE_SCHEMA,
            role=settings.SNOWFLAKE_ROLE,
            session_parameters={"TIMEZONE": "UTC"},
        )
        try:
            yield conn
        finally:
            conn.close()

    def fetch_all(self, query: str, params: tuple | None = None) -> list[dict]:
        with self.get_connection() as conn:
            with conn.cursor(DictCursor) as cur:
                cur.execute(query, params)
                rows = cur.fetchall()
                return [{k.lower(): v for k, v in row.items()} for row in rows]

    def fetch_one(self, query: str, params: tuple | None = None) -> dict | None:
        with self.get_connection() as conn:
            with conn.cursor(DictCursor) as cur:
                cur.execute(query, params)
                row = cur.fetchone()
                return {k.lower(): v for k, v in row.items()} if row else None

    def execute(self, query: str, params: tuple | None = None) -> int:
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, params)
                return cur.rowcount


sf = SnowflakeConnector()
