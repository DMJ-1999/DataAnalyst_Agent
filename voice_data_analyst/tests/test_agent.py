"""Unit tests for agent tools."""

import os
from pathlib import Path
from unittest.mock import Mock, patch

import pandas as pd
import pytest

# Import tools module
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from agent.tools import (
    create_chart,
    execute_pandas_query,
    execute_sql_query,
    get_data_schema,
    get_data_summary,
    initialize_handlers,
    list_columns,
)


@pytest.fixture(autouse=True)
def setup_handlers():
    """Initialize handlers before each test."""
    # Use test data path
    test_data_path = Path(__file__).parent.parent / "data" / "sales_data.csv"
    test_charts_path = Path(__file__).parent.parent / "charts"

    initialize_handlers(
        csv_path=str(test_data_path),
        charts_dir=str(test_charts_path)
    )


class TestDataTools:
    """Test data-related tools."""

    def test_get_data_schema_csv(self):
        """Test getting CSV schema."""
        result = get_data_schema.invoke({"data_type": "csv"})

        assert "File:" in result
        assert "Rows:" in result
        assert "Columns:" in result
        assert "date" in result
        assert "product" in result
        assert "region" in result

    def test_get_data_schema_sql(self):
        """Test getting SQL schema."""
        result = get_data_schema.invoke({"data_type": "sql"})

        assert "Table:" in result
        assert "sales" in result
        assert "Rows:" in result

    def test_list_columns(self):
        """Test listing columns."""
        result = list_columns.invoke({})

        assert "Available columns:" in result
        assert "date" in result
        assert "product" in result
        assert "region" in result
        assert "quantity" in result
        assert "amount" in result
        assert "customer_segment" in result

    def test_get_data_summary(self):
        """Test getting data summary."""
        result = get_data_summary.invoke({})

        assert "Statistical summary:" in result
        assert "count" in result
        assert "mean" in result
        assert "std" in result


class TestSQLTool:
    """Test SQL query tool."""

    def test_sql_select_all(self):
        """Test SELECT * query."""
        result = execute_sql_query.invoke({"query": "SELECT * FROM sales LIMIT 5"})

        assert "rows:" in result
        assert "Widget" in result  # Product names

    def test_sql_select_specific_columns(self):
        """Test SELECT with specific columns."""
        result = execute_sql_query.invoke({
            "query": "SELECT product, amount FROM sales LIMIT 3"
        })

        assert "rows:" in result
        assert "Widget" in result

    def test_sql_aggregation(self):
        """Test aggregation query."""
        result = execute_sql_query.invoke({
            "query": "SELECT product, SUM(amount) as total FROM sales GROUP BY product"
        })

        assert "rows:" in result
        assert "Widget" in result

    def test_sql_injection_blocked(self):
        """Test that dangerous SQL is blocked."""
        # DROP statement
        result = execute_sql_query.invoke({"query": "DROP TABLE sales"})
        assert "Error" in result
        assert "blocked" in result.lower()

        # DELETE statement
        result = execute_sql_query.invoke({"query": "DELETE FROM sales"})
        assert "Error" in result
        assert "blocked" in result.lower()

        # UPDATE statement
        result = execute_sql_query.invoke({
            "query": "UPDATE sales SET amount = 0"
        })
        assert "Error" in result
        assert "blocked" in result.lower()

    def test_sql_non_select_blocked(self):
        """Test that non-SELECT statements are blocked."""
        result = execute_sql_query.invoke({
            "query": "INSERT INTO sales VALUES ('2024-01-01', 'Widget X', 'North', 10, 500, 'Enterprise')"
        })

        assert "Error" in result
        assert "blocked" in result.lower() or "SELECT" in result


class TestPandasTool:
    """Test pandas query tool."""

    def test_pandas_simple_expression(self):
        """Test simple pandas expression."""
        result = execute_pandas_query.invoke({
            "expression": "df.head(5)"
        })

        assert "Result:" in result
        assert "rows" in result

    def test_pandas_filter(self):
        """Test pandas filtering."""
        result = execute_pandas_query.invoke({
            "expression": 'df[df["product"] == "Widget A"]'
        })

        assert "Result:" in result
        assert "Widget A" in result or "rows" in result

    def test_pandas_aggregation(self):
        """Test pandas aggregation."""
        result = execute_pandas_query.invoke({
            "expression": 'df.groupby("region")["amount"].sum()'
        })

        assert "Result:" in result
        assert any(region in result for region in ["North", "South", "East", "West"])

    def test_pandas_invalid_expression(self):
        """Test pandas with invalid expression."""
        result = execute_pandas_query.invoke({
            "expression": "invalid_expression"
        })

        assert "Error" in result


class TestChartTool:
    """Test chart generation tool."""

    def test_create_bar_chart(self):
        """Test creating bar chart."""
        result = create_chart.invoke({
            "chart_type": "bar",
            "x_column": "product",
            "y_column": "amount",
            "aggregation": "sum",
            "title": "Sales by Product"
        })

        assert "Chart saved to:" in result
        # Verify file was created
        chart_path = result.split("Chart saved to:")[-1].strip()
        assert Path(chart_path).exists()

    def test_create_line_chart(self):
        """Test creating line chart."""
        result = create_chart.invoke({
            "chart_type": "line",
            "x_column": "date",
            "y_column": "amount",
            "title": "Sales Trend"
        })

        assert "Chart saved to:" in result
        chart_path = result.split("Chart saved to:")[-1].strip()
        assert Path(chart_path).exists()

    def test_create_pie_chart(self):
        """Test creating pie chart."""
        result = create_chart.invoke({
            "chart_type": "pie",
            "x_column": "region",
            "y_column": "amount",
            "aggregation": "sum",
            "title": "Sales by Region"
        })

        assert "Chart saved to:" in result
        chart_path = result.split("Chart saved to:")[-1].strip()
        assert Path(chart_path).exists()

    def test_create_scatter_chart(self):
        """Test creating scatter plot."""
        result = create_chart.invoke({
            "chart_type": "scatter",
            "x_column": "quantity",
            "y_column": "amount",
            "title": "Quantity vs Amount"
        })

        assert "Chart saved to:" in result
        chart_path = result.split("Chart saved to:")[-1].strip()
        assert Path(chart_path).exists()

    def test_invalid_chart_type(self):
        """Test with invalid chart type."""
        result = create_chart.invoke({
            "chart_type": "invalid_type",
            "x_column": "product",
            "y_column": "amount"
        })

        assert "Error" in result

    def test_invalid_column(self):
        """Test with invalid column name."""
        result = create_chart.invoke({
            "chart_type": "bar",
            "x_column": "nonexistent_column",
            "y_column": "amount"
        })

        assert "Error" in result


class TestIntegration:
    """Integration tests for tool workflows."""

    def test_schema_to_query_workflow(self):
        """Test workflow: get schema → query data."""
        # Get schema
        schema_result = get_data_schema.invoke({"data_type": "sql"})
        assert "sales" in schema_result

        # Query data
        query_result = execute_sql_query.invoke({
            "query": "SELECT product, COUNT(*) as count FROM sales GROUP BY product"
        })
        assert "rows:" in query_result

    def test_query_to_chart_workflow(self):
        """Test workflow: query data → create chart."""
        # Query data
        query_result = execute_sql_query.invoke({
            "query": "SELECT region, SUM(amount) as total FROM sales GROUP BY region"
        })
        assert "rows:" in query_result

        # Create chart
        chart_result = create_chart.invoke({
            "chart_type": "bar",
            "x_column": "region",
            "y_column": "amount",
            "aggregation": "sum",
            "title": "Total Sales by Region"
        })
        assert "Chart saved to:" in chart_result

    def test_full_analysis_workflow(self):
        """Test complete analysis workflow."""
        # 1. List columns
        columns_result = list_columns.invoke({})
        assert "Available columns:" in columns_result

        # 2. Get schema
        schema_result = get_data_schema.invoke({"data_type": "csv"})
        assert "File:" in schema_result

        # 3. Get summary
        summary_result = get_data_summary.invoke({})
        assert "Statistical summary:" in summary_result

        # 4. Execute query
        query_result = execute_pandas_query.invoke({
            "expression": 'df.groupby("product")["amount"].sum().sort_values(ascending=False)'
        })
        assert "Result:" in query_result

        # 5. Create visualization
        chart_result = create_chart.invoke({
            "chart_type": "bar",
            "x_column": "product",
            "y_column": "amount",
            "aggregation": "sum",
            "title": "Top Products by Sales"
        })
        assert "Chart saved to:" in chart_result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
