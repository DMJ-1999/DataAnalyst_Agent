"""CSV file handler for loading and inspecting CSV data."""

from pathlib import Path
from typing import Optional

import pandas as pd


class CSVHandler:
    """Handler for CSV file operations."""

    def __init__(self, file_path: str):
        """Initialize CSV handler.

        Args:
            file_path: Path to CSV file
        """
        self.file_path = Path(file_path)
        self._df: Optional[pd.DataFrame] = None

    @property
    def df(self) -> pd.DataFrame:
        """Load and cache DataFrame.

        Returns:
            Loaded DataFrame
        """
        if self._df is None:
            self._df = pd.read_csv(self.file_path)
        return self._df

    def get_schema(self) -> str:
        """Get schema information about the CSV file.

        Returns:
            Formatted string with column names, types, and sample data
        """
        df = self.df

        schema_info = f"File: {self.file_path.name}\n"
        schema_info += f"Rows: {len(df)}\n\n"
        schema_info += "Columns:\n"

        for col in df.columns:
            dtype = df[col].dtype
            sample = df[col].dropna().head(3).tolist()
            schema_info += f"  - {col} ({dtype}): {sample}\n"

        return schema_info

    def get_columns(self) -> list[str]:
        """Get list of column names.

        Returns:
            List of column names
        """
        return list(self.df.columns)

    def get_shape(self) -> tuple[int, int]:
        """Get DataFrame dimensions.

        Returns:
            Tuple of (rows, columns)
        """
        return self.df.shape

    def get_head(self, n: int = 5) -> pd.DataFrame:
        """Get first n rows.

        Args:
            n: Number of rows to return

        Returns:
            First n rows as DataFrame
        """
        return self.df.head(n)

    def get_summary(self) -> pd.DataFrame:
        """Get statistical summary of numeric columns.

        Returns:
            Summary statistics DataFrame
        """
        return self.df.describe()


def load_csv(file_path: str) -> CSVHandler:
    """Convenience function to load CSV file.

    Args:
        file_path: Path to CSV file

    Returns:
        CSVHandler instance
    """
    return CSVHandler(file_path)
