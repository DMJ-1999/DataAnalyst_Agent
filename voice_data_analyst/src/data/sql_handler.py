"""SQLite database handler for executing SQL queries on CSV data."""

import sqlite3
import threading
from pathlib import Path
from typing import Optional

import pandas as pd


class SQLHandler:
    """Handler for SQLite database operations with thread-safe connections."""

    DANGEROUS_KEYWORDS = [
        "DROP",
        "DELETE",
        "UPDATE",
        "INSERT",
        "ALTER",
        "CREATE",
        "TRUNCATE",
        "GRANT",
        "REVOKE",
    ]

    def __init__(self, db_path: str = ":memory:"):
        """Initialize SQL handler.

        Args:
            db_path: Path to SQLite database file. Default is in-memory database.
        """
        self.db_path = db_path
        self._tables: list[str] = []
        self._lock = threading.Lock()
        self._initialized = False

        # 创建一个持久的连接用于内存数据库
        # 这样数据才能在不同查询间保持
        if db_path == ":memory:":
            self._persistent_conn = sqlite3.connect(db_path, check_same_thread=False)
        else:
            self._persistent_conn = None

    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection.

        Returns:
            SQLite connection object
        """
        # 对于内存数据库，使用持久连接以确保数据共享
        if self.db_path == ":memory:" and self._persistent_conn:
            return self._persistent_conn

        # 对于文件数据库，可以创建新连接
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        return conn

    def load_csv_to_table(
        self,
        csv_path: str,
        table_name: str = "sales",
        if_exists: str = "replace",
    ) -> None:
        """Load CSV file into SQLite table.

        Args:
            csv_path: Path to CSV file
            table_name: Name of table to create
            if_exists: What to do if table exists ('replace', 'append', 'fail')
        """
        with self._lock:
            conn = self._get_connection()
            try:
                df = pd.read_csv(csv_path)
                df.to_sql(table_name, conn, if_exists=if_exists, index=False)

                if table_name not in self._tables:
                    self._tables.append(table_name)

                self._initialized = True
            finally:
                # 不要关闭持久连接
                if self.db_path != ":memory:":
                    conn.close()

    def load_multiple_tables(self, table_configs: list[dict]) -> None:
        """Load multiple CSV files into SQLite tables.

        Args:
            table_configs: List of dicts with 'csv_path' and 'table_name' keys
        """
        for config in table_configs:
            self.load_csv_to_table(
                csv_path=config['csv_path'],
                table_name=config['table_name'],
                if_exists=config.get('if_exists', 'replace')
            )

    def validate_query(self, query: str) -> bool:
        """Validate SQL query for safety.

        Args:
            query: SQL query string

        Returns:
            True if query is safe, False otherwise
        """
        query_upper = query.upper()

        for keyword in self.DANGEROUS_KEYWORDS:
            if keyword in query_upper:
                return False

        if not query_upper.strip().startswith("SELECT"):
            return False

        return True

    def execute_query(self, query: str, max_rows: int = 100) -> str:
        """Execute SQL query and return results.

        Args:
            query: SQL query string
            max_rows: Maximum number of rows to return

        Returns:
            Query results as formatted string
        """
        if not self.validate_query(query):
            blocked = [kw for kw in self.DANGEROUS_KEYWORDS if kw in query.upper()]
            return f"Error: Query blocked. Dangerous keywords detected: {blocked}. Only SELECT queries are allowed."

        if not self._initialized:
            return "Error: No database connection. Load data first."

        with self._lock:
            conn = self._get_connection()
            try:
                df = pd.read_sql_query(query, conn)

                if len(df) == 0:
                    return "Query returned 0 rows."

                if len(df) > max_rows:
                    df_display = df.head(max_rows)
                    result = df_display.to_string(index=False)
                    return f"{result}\n\n(Showing {max_rows} of {len(df)} rows)"

                return f"Query returned {len(df)} rows:\n\n{df.to_string(index=False)}"

            except Exception as e:
                return f"Error executing query: {str(e)}"
            finally:
                # 不要关闭内存数据库的持久连接
                if self.db_path != ":memory:":
                    conn.close()

    def get_schema(self) -> str:
        """Get schema information for all tables.

        Returns:
            Formatted string with table schemas
        """
        if not self._initialized:
            return "No database connection. Load data first."

        with self._lock:
            conn = self._get_connection()
            try:
                cursor = conn.cursor()

                schema_info = "Database Tables:\n\n"

                for table in self._tables:
                    cursor.execute(f"PRAGMA table_info({table})")
                    columns = cursor.fetchall()

                    schema_info += f"Table: {table}\n"
                    for col in columns:
                        col_name, col_type = col[1], col[2]
                        schema_info += f"  - {col_name} ({col_type})\n"

                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    row_count = cursor.fetchone()[0]
                    schema_info += f"  Rows: {row_count}\n\n"

                return schema_info
            finally:
                # 不要关闭内存数据库的持久连接
                if self.db_path != ":memory:":
                    conn.close()

    def list_tables(self) -> list[str]:
        """List all tables in the database.

        Returns:
            List of table names
        """
        return self._tables


def create_sql_handler(db_path: str = ":memory:") -> SQLHandler:
    """Convenience function to create SQL handler.

    Args:
        db_path: Path to SQLite database file

    Returns:
        SQLHandler instance
    """
    return SQLHandler(db_path)
