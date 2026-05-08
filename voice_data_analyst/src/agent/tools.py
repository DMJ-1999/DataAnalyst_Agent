"""Custom LangChain tools for data analysis operations."""

import os
from pathlib import Path
from typing import Optional

import pandas as pd
from langchain.tools import tool

from ..data.csv_handler import CSVHandler
from ..data.sql_handler import SQLHandler
from ..visualization.chart_generator import ChartGenerator

# Global state for data handlers
_csv_handler: Optional[CSVHandler] = None
_sql_handler: Optional[SQLHandler] = None
_chart_generator: Optional[ChartGenerator] = None


def initialize_handlers(
    csv_path: str = "./data/sales_data.csv", charts_dir: str = "./charts"
) -> None:
    """Initialize data handlers.

    Args:
        csv_path: Path to CSV data file
        charts_dir: Directory to save charts
    """
    global _csv_handler, _sql_handler, _chart_generator

    print("\n" + "="*60)
    print("初始化数据处理器...")
    print("="*60)

    _csv_handler = CSVHandler(csv_path)
    _sql_handler = SQLHandler(db_path=":memory:")

    # 加载两个数据表
    import os
    from pathlib import Path

    data_dir = Path(csv_path).parent
    print(f"📂 数据目录: {data_dir.absolute()}")

    # 加载销售数据表
    sales_file = data_dir / "sales_data.csv"
    print(f"📄 销售数据文件: {sales_file.absolute()}")
    print(f"📄 文件存在: {sales_file.exists()}")

    if sales_file.exists():
        sales_table_name = "sales_data"
        _sql_handler.load_csv_to_table(
            csv_path=str(sales_file),
            table_name=sales_table_name
        )
        print(f"✅ 已加载表: {sales_table_name}")
    else:
        print(f"❌ 错误: 文件不存在 {sales_file}")

    # 加载产品信息表
    products_path = data_dir / "products.csv"
    print(f"📄 产品数据文件: {products_path.absolute()}")
    print(f"📄 文件存在: {products_path.exists()}")

    if products_path.exists():
        _sql_handler.load_csv_to_table(
            csv_path=str(products_path),
            table_name="products"
        )
        print(f"✅ 已加载表: products")
    else:
        print(f"⚠️ 警告: 文件不存在 {products_path}")

    tables = _sql_handler.list_tables()
    print(f"\n📋 数据库中的表: {tables}")
    print(f"📋 表数量: {len(tables)}")

    if len(tables) == 0:
        print("\n❌ 错误: 没有加载任何表！请检查数据文件路径。")

    print("="*60 + "\n")

    _chart_generator = ChartGenerator(output_dir=charts_dir)


@tool
def get_data_schema(data_type: str = "csv") -> str:
    """获取可用数据的结构信息。

    Args:
        data_type: 数据源类型（'csv' 或 'sql'）

    Returns:
        结构信息，包括列名、类型和示例数据
    """
    if _csv_handler is None:
        return "错误：数据处理器未初始化。请先调用 initialize_handlers()。"

    if data_type == "csv":
        return _csv_handler.get_schema()
    elif data_type == "sql":
        if _sql_handler is None:
            return "错误：SQL 处理器未初始化。"
        return _sql_handler.get_schema()
    else:
        return f"错误：未知的数据类型 '{data_type}'。请使用 'csv' 或 'sql'。"


@tool
def execute_sql_query(query: str) -> str:
    """在销售数据上执行 SQL SELECT 查询。

    Args:
        query: 要执行的 SQL SELECT 查询语句

    Returns:
        查询结果的格式化字符串
    """
    if _sql_handler is None:
        return "错误：SQL 处理器未初始化。请先调用 initialize_handlers()。"

    return _sql_handler.execute_query(query)


@tool
def execute_pandas_query(expression: str) -> str:
    """在销售 DataFrame 上执行 pandas 表达式。

    Args:
        expression: Pandas 表达式（例如：'df.groupby("product")["amount"].sum()'）

    Returns:
        表达式结果的字符串表示
    """
    if _csv_handler is None:
        return "错误：数据处理器未初始化。请先调用 initialize_handlers()。"

    try:
        df = _csv_handler.df

        # Create restricted namespace for safe execution
        namespace = {
            "df": df,
            "pd": pd,
        }

        result = eval(expression, {"__builtins__": {}}, namespace)

        if isinstance(result, pd.DataFrame):
            return f"结果（{len(result)} 行）：\n{result.to_string()}"
        elif isinstance(result, pd.Series):
            return f"结果：\n{result.to_string()}"
        else:
            return f"结果：{result}"

    except Exception as e:
        return f"执行 pandas 表达式时出错：{str(e)}"


@tool
def create_chart(
    chart_type: str,
    x_column: str,
    y_column: Optional[str] = None,
    title: Optional[str] = None,
    aggregation: Optional[str] = None,
) -> str:
    """从销售数据生成可视化图表。

    Args:
        chart_type: 图表类型（'bar' 柱状图、'line' 折线图、'pie' 饼图、或 'scatter' 散点图）
        x_column: X 轴列名（饼图时为分类列）
        y_column: Y 轴列名（某些图表类型可选）
        title: 图表标题（可选）
        aggregation: 分组数据的聚合方法（'sum' 求和、'mean' 平均值、'count' 计数）

    Returns:
        保存的图表图像路径
    """
    if _csv_handler is None or _chart_generator is None:
        return "错误：数据处理器未初始化。请先调用 initialize_handlers()。"

    try:
        df = _csv_handler.df

        filepath = _chart_generator.create_chart(
            df=df,
            chart_type=chart_type,
            x_column=x_column,
            y_column=y_column,
            title=title,
            aggregation=aggregation,
        )

        return f"图表已保存到：{filepath}"

    except Exception as e:
        return f"创建图表时出错：{str(e)}"


@tool
def list_columns() -> str:
    """列出销售数据中所有可用的列。

    Returns:
        列名及其数据类型的列表
    """
    if _csv_handler is None:
        return "错误：数据处理器未初始化。请先调用 initialize_handlers()。"

    columns = _csv_handler.get_columns()
    df = _csv_handler.df

    result = "可用的列：\n\n"
    for col in columns:
        dtype = df[col].dtype
        result += f"  - {col} ({dtype})\n"

    return result


@tool
def get_data_summary() -> str:
    """获取销售数据的统计摘要。

    Returns:
        统计摘要，包括数值列的计数、平均值、标准差、最小值、最大值
    """
    if _csv_handler is None:
        return "错误：数据处理器未初始化。请先调用 initialize_handlers()。"

    summary_df = _csv_handler.get_summary()
    return f"统计摘要：\n\n{summary_df.to_string()}"
