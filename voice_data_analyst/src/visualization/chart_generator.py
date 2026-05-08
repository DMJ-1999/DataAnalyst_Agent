"""Chart generator using matplotlib for data visualization."""

from datetime import datetime
from pathlib import Path
from typing import Optional

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
import pandas as pd

# 配置中文字体支持
def _setup_chinese_font():
    """Configure matplotlib to support Chinese characters."""
    try:
        # Windows: Microsoft YaHei
        from matplotlib.font_manager import FontProperties
        font = FontProperties(fname=r"C:\Windows\Fonts\msyh.ttc")
        return font
    except Exception:
        pass
    try:
        # Try SimHei
        from matplotlib.font_manager import FontProperties
        font = FontProperties(fname=r"C:\Windows\Fonts\simhei.ttf")
        return font
    except Exception:
        pass
    return None

_CN_FONT = _setup_chinese_font()
if _CN_FONT:
    plt.rcParams["font.family"] = _CN_FONT.get_name()
elif plt.rcParams["font.family"] == ["sans-serif"]:
    # Fallback: try common Chinese fonts
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False  # Fix minus sign display


class ChartGenerator:
    """Generate charts from pandas DataFrames."""

    SUPPORTED_CHARTS = ["bar", "line", "pie", "scatter"]

    def __init__(self, output_dir: str = "./charts"):
        """Initialize chart generator.

        Args:
            output_dir: Directory to save chart images
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def create_chart(
        self,
        df: pd.DataFrame,
        chart_type: str,
        x_column: str,
        y_column: Optional[str] = None,
        title: Optional[str] = None,
        aggregation: Optional[str] = None,
    ) -> str:
        """Create a chart from DataFrame.

        Args:
            df: Input DataFrame
            chart_type: Type of chart (bar, line, pie, scatter)
            x_column: Column for x-axis (or categories for pie chart)
            y_column: Column for y-axis (or values for pie chart)
            title: Chart title
            aggregation: Aggregation method for grouped data ('sum', 'mean', 'count')

        Returns:
            Path to saved chart image

        Raises:
            ValueError: If chart type is not supported or columns are invalid
        """
        if chart_type not in self.SUPPORTED_CHARTS:
            raise ValueError(
                f"Unsupported chart type: {chart_type}. Supported: {self.SUPPORTED_CHARTS}"
            )

        if x_column not in df.columns:
            raise ValueError(f"Column '{x_column}' not found in DataFrame")

        if y_column and y_column not in df.columns:
            raise ValueError(f"Column '{y_column}' not found in DataFrame")

        if aggregation and y_column:
            df_agg = df.groupby(x_column)[y_column].agg(aggregation).reset_index()
        else:
            df_agg = df.copy()

        plt.figure(figsize=(10, 6))

        if chart_type == "bar":
            self._create_bar_chart(df_agg, x_column, y_column)
        elif chart_type == "line":
            self._create_line_chart(df_agg, x_column, y_column)
        elif chart_type == "pie":
            self._create_pie_chart(df_agg, x_column, y_column)
        elif chart_type == "scatter":
            self._create_scatter_chart(df_agg, x_column, y_column)

        if title:
            plt.title(title, fontsize=14, fontweight="bold")

        plt.tight_layout()

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"chart_{chart_type}_{timestamp}.png"
        filepath = self.output_dir / filename

        plt.savefig(filepath, dpi=100, bbox_inches="tight")
        plt.close()

        return str(filepath)

    def _create_bar_chart(
        self, df: pd.DataFrame, x_column: str, y_column: Optional[str]
    ) -> None:
        """Create bar chart."""
        if y_column:
            plt.bar(df[x_column], df[y_column], color="steelblue", alpha=0.8)
            plt.xlabel(x_column, fontsize=12)
            plt.ylabel(y_column, fontsize=12)
            plt.xticks(rotation=45, ha="right")
        else:
            counts = df[x_column].value_counts()
            plt.bar(counts.index, counts.values, color="steelblue", alpha=0.8)
            plt.xlabel(x_column, fontsize=12)
            plt.ylabel("Count", fontsize=12)
            plt.xticks(rotation=45, ha="right")

    def _create_line_chart(
        self, df: pd.DataFrame, x_column: str, y_column: Optional[str]
    ) -> None:
        """Create line chart."""
        if y_column:
            plt.plot(df[x_column], df[y_column], marker="o", linewidth=2)
            plt.xlabel(x_column, fontsize=12)
            plt.ylabel(y_column, fontsize=12)
            plt.xticks(rotation=45, ha="right")
        else:
            counts = df[x_column].value_counts().sort_index()
            plt.plot(counts.index, counts.values, marker="o", linewidth=2)
            plt.xlabel(x_column, fontsize=12)
            plt.ylabel("Count", fontsize=12)
            plt.xticks(rotation=45, ha="right")

    def _create_pie_chart(
        self, df: pd.DataFrame, x_column: str, y_column: Optional[str]
    ) -> None:
        """Create pie chart."""
        if y_column:
            plt.pie(
                df[y_column],
                labels=df[x_column],
                autopct="%1.1f%%",
                startangle=90,
            )
        else:
            counts = df[x_column].value_counts()
            plt.pie(
                counts.values,
                labels=counts.index,
                autopct="%1.1f%%",
                startangle=90,
            )

    def _create_scatter_chart(
        self, df: pd.DataFrame, x_column: str, y_column: Optional[str]
    ) -> None:
        """Create scatter plot."""
        if y_column:
            plt.scatter(df[x_column], df[y_column], alpha=0.6, s=50)
            plt.xlabel(x_column, fontsize=12)
            plt.ylabel(y_column, fontsize=12)
        else:
            raise ValueError("Scatter chart requires both x and y columns")


def create_chart(
    df: pd.DataFrame,
    chart_type: str,
    x_column: str,
    y_column: Optional[str] = None,
    title: Optional[str] = None,
    output_dir: str = "./charts",
) -> str:
    """Convenience function to create a chart.

    Args:
        df: Input DataFrame
        chart_type: Type of chart
        x_column: X-axis column
        y_column: Y-axis column
        title: Chart title
        output_dir: Output directory

    Returns:
        Path to saved chart
    """
    generator = ChartGenerator(output_dir=output_dir)
    return generator.create_chart(
        df=df,
        chart_type=chart_type,
        x_column=x_column,
        y_column=y_column,
        title=title,
    )
