"""Intelligent Agent with Natural Language to SQL conversion."""

import os
import sys
import json
import re
from typing import Optional

try:
    from langchain_openai import ChatOpenAI
except ImportError:
    from langchain_community.chat_models import ChatOpenAI

from .tools import initialize_handlers
from ..data.sql_handler import SQLHandler
from ..visualization.chart_generator import ChartGenerator


# System prompt for SQL generation
SQL_GENERATION_PROMPT = """你是一个SQL专家，负责将用户的自然语言问题转换为准确的SQL查询语句。

⚠️ 重要：数据库中有两个表，表名必须准确使用：

## 1. sales_data 表（销售记录） - 表名是 "sales_data"
字段：
- sale_id: 销售记录ID（整数）
- date: 交易日期（格式：YYYY-MM-DD）
- product_id: 产品ID（字符串）
- product_name: 产品名称（字符串）
- region: 销售区域（北方、南方、东方、西方）
- quantity: 销售数量（整数）
- amount: 销售金额（浮点数，单位：元）
- customer_segment: 客户类型（企业客户、中小企业、个人消费者）

## 2. products 表（产品信息） - 表名是 "products"
字段：
- product_id: 产品ID（字符串）
- product_name: 产品名称（字符串）
- category: 产品类别（电子产品、家居用品、办公设备）
- unit_price: 单价（浮点数）
- stock_quantity: 库存数量（整数）
- supplier: 供应商（字符串）

## ⚠️ 表名使用规则（非常重要）：

1. **查询销售数据时，表名必须是 `sales_data`**
   - ❌ 错误：FROM sales
   - ✅ 正确：FROM sales_data

2. **查询产品信息时，表名必须是 `products`**
   - ❌ 错误：FROM product
   - ✅ 正确：FROM products

3. **关联查询时，使用 JOIN**
   - ❌ 错误：FROM sales s JOIN products p
   - ✅ 正确：FROM sales_data s JOIN products p

## SQL生成规则：

1. **表名必须准确**：
   - 查询销售数据使用 `sales_data` 表
   - 查询产品信息使用 `products` 表
   - 关联查询使用 `JOIN`，关联字段是 `product_id`

2. **日期格式**：
   - 使用 YYYY-MM-DD 格式
   - 示例：'2024-01-01'

3. **常用聚合函数**：
   - 求和：SUM(amount)
   - 计数：COUNT(*)
   - 平均值：AVG(amount)
   - 最大值/最小值：MAX(amount) / MIN(amount)

4. **排序规则**：
   - 降序：ORDER BY 字段 DESC
   - 升序：ORDER BY 字段 ASC

5. **分组统计**：
   - 使用 GROUP BY 进行分组
   - 配合 SUM、COUNT、AVG 等聚合函数

## 示例转换：

用户问题："显示销售额的前五名商品"
SQL：SELECT product_name, SUM(amount) AS total_sales FROM sales_data GROUP BY product_name ORDER BY total_sales DESC LIMIT 5

用户问题："2024年1月1日卖出了什么商品"
SQL：SELECT DISTINCT product_name FROM sales_data WHERE date = '2024-01-01'

用户问题："哪个产品的库存最少"
SQL：SELECT product_name, stock_quantity FROM products ORDER BY stock_quantity ASC LIMIT 1

用户问题："各地区的销售情况"
SQL：SELECT region, COUNT(*) AS count, SUM(amount) AS total FROM sales_data GROUP BY region

用户问题："电子产品的销售情况"
SQL：SELECT s.product_name, SUM(s.amount) AS total_sales FROM sales_data s JOIN products p ON s.product_id = p.product_id WHERE p.category = '电子产品' GROUP BY s.product_name

## 现在请将以下用户问题转换为SQL查询：

用户问题：{question}

请只返回SQL语句，不要包含任何解释或其他文字。SQL语句："""


class IntelligentDataAnalystAgent:
    """智能数据分析Agent，支持自然语言转SQL"""

    def __init__(self, llm, sql_handler: SQLHandler, chart_generator: Optional[ChartGenerator] = None, verbose: bool = True):
        self.llm = llm
        self.sql_handler = sql_handler
        self.chart_generator = chart_generator
        self.verbose = verbose

    def _generate_sql(self, question: str) -> str:
        """使用LLM生成SQL查询语句"""
        prompt = SQL_GENERATION_PROMPT.format(question=question)

        try:
            response = self.llm.invoke(prompt)
            sql = response.content.strip()

            # 清理SQL语句
            # 移除可能的markdown代码块标记
            sql = re.sub(r'```sql\s*', '', sql)
            sql = re.sub(r'```\s*', '', sql)
            sql = sql.strip()

            if self.verbose:
                print(f"🔍 LLM生成的SQL: {sql}")

                # 自动修正表名（不区分大小写）
                # 如果包含 FROM sales 但不是 FROM sales_data，则修正
                import re as regex
                original_sql = sql
                # 使用正则表达式，匹配 FROM sales (但不是 FROM sales_data)
                sql = regex.sub(r'\bFROM\s+sales\b(?!_data)', 'FROM sales_data', sql, flags=regex.IGNORECASE)
                sql = regex.sub(r'\bJOIN\s+sales\b(?!_data)', 'JOIN sales_data', sql, flags=regex.IGNORECASE)

                if sql != original_sql:
                    print("⚠️ 检测到错误的表名，已自动修正")
                    print(f"✅ 修正后的SQL: {sql}")

            return sql
        except Exception as e:
            if self.verbose:
                print(f"SQL生成错误: {e}")
            return ""

    def _should_use_sql(self, question: str) -> bool:
        """判断是否需要使用SQL查询"""
        # 包含这些关键词通常需要SQL查询
        sql_keywords = [
            '销售', '商品', '产品', '查询', '统计', '数量', '金额', '显示',
            '哪个', '多少', '最高', '最低', '前', '排名', '地区', '日期',
            '客户', '库存', '类别', '价格', '趋势', '对比', '分析'
        ]

        question_lower = question.lower()
        return any(keyword in question_lower for keyword in sql_keywords)

    def invoke(self, inputs: dict) -> dict:
        """执行智能分析"""
        question = inputs.get("input", "")

        if self.verbose:
            print(f"\n{'='*60}")
            print(f"用户问题: {question}")
            print(f"{'='*60}\n")

        # 判断是否需要SQL查询
        if not self._should_use_sql(question):
            # 直接回答
            response = self.llm.invoke(
                f"你是一个数据分析助手。请简洁地回答以下问题：\n\n{question}"
            )
            return {"output": response.content}

        # 生成SQL查询
        if self.verbose:
            print("正在生成SQL查询...")

        sql = self._generate_sql(question)

        if not sql:
            return {"output": "抱歉，无法生成SQL查询。请尝试换一种方式提问。"}

        if self.verbose:
            print(f"生成的SQL:\n{sql}\n")

        # 执行SQL查询
        if self.verbose:
            print("正在执行SQL查询...")

        result = self.sql_handler.execute_query(sql)

        if result.startswith("Error"):
            # SQL执行失败，不要盲目修复，而是返回错误信息
            if self.verbose:
                print(f"SQL执行失败: {result}")
                print(f"数据库中的表: {self.sql_handler.list_tables()}")

            # 检查是否是表名错误
            tables = self.sql_handler.list_tables()
            if 'sales_data' in tables and 'sales' in sql.lower() and 'sales_data' not in sql.lower():
                # 尝试自动修正表名
                if self.verbose:
                    print("⚠️ 检测到可能的表名错误，尝试修正...")

                corrected_sql = re.sub(r'\bFROM\s+sales\b(?!_data)', 'FROM sales_data', sql, flags=re.IGNORECASE)
                corrected_sql = re.sub(r'\bJOIN\s+sales\b(?!_data)', 'JOIN sales_data', corrected_sql, flags=re.IGNORECASE)

                if corrected_sql != sql:
                    if self.verbose:
                        print(f"修正后的SQL: {corrected_sql}")
                    result = self.sql_handler.execute_query(corrected_sql)
                    if not result.startswith("Error"):
                        sql = corrected_sql  # 使用修正后的SQL继续

            if result.startswith("Error"):
                # 最终还是失败，返回错误
                return {"output": f"查询执行失败：{result}\n\n数据库中的表：{tables}\n\n请检查您的查询或联系管理员。"}

        if self.verbose:
            print(f"查询结果:\n{result}\n")
            print("正在分析结果...\n")

        # 检查用户是否需要图表
        needs_chart = self._detect_chart_request(question)
        chart_path = None

        if needs_chart:
            if self.verbose:
                print("检测到图表需求，正在生成图表...\n")

            chart_result = self._create_chart_from_query(sql, question)

            if chart_result and "Chart saved to:" in chart_result:
                chart_path = chart_result.split("Chart saved to:")[-1].strip()
                if self.verbose:
                    print(f"✅ 图表已生成: {chart_path}\n")
            else:
                print("⚠️ 图表生成失败，将仅返回文字分析\n", file=sys.stderr)

        # 生成分析响应
        if chart_path:
            analysis_prompt = f"""用户问题：{question}

SQL查询：{sql}

查询结果：
{result}

图表已生成并保存。

请基于查询结果，用自然语言回答用户的问题。要求：
1. 直接回答问题，总结关键数据
2. 如果有数据，请列举具体数字
3. 提供简短的业务洞察或建议
4. 回答要简洁、专业
5. 最后提及"已为您生成可视化图表，请在下方查看" """
        elif needs_chart:
            # 用户想要图表但生成失败
            analysis_prompt = f"""用户问题：{question}

SQL查询：{sql}

查询结果：
{result}

请基于查询结果，用自然语言回答用户的问题。要求：
1. 直接回答问题，总结关键数据
2. 如果有数据，请列举具体数字
3. 提供简短的业务洞察或建议
4. 回答要简洁、专业
5. 不要提及图表、图片或可视化相关内容"""
        else:
            analysis_prompt = f"""用户问题：{question}

SQL查询：{sql}

查询结果：
{result}

请基于查询结果，用自然语言回答用户的问题。要求：
1. 直接回答问题，不要重复SQL语句
2. 如果有数据，请列举具体数字
3. 如果需要，可以提供一些洞察或建议
4. 回答要简洁、专业"""

        response = self.llm.invoke(analysis_prompt)

        result_dict = {"output": response.content}
        if chart_path:
            result_dict["chart_path"] = chart_path

        return result_dict

    def _detect_chart_request(self, question: str) -> bool:
        """检测用户是否需要生成图表"""
        chart_keywords = [
            # 基础图表类型
            '图表', '柱状图', '折线图', '饼图', '散点图',
            # 趋势相关
            '趋势图', '走势图', '变化图', '对比图', '分布图',
            # 可视化相关
            '可视化', '画图', '生成图', '展示图', '绘制', '图形', '作图',
            # 英文
            'chart', 'plot', 'graph', 'bar chart', 'line chart', 'pie chart',
            'scatter', 'visualization'
        ]
        return any(keyword in question.lower() for keyword in chart_keywords)

    def _create_chart_from_query(self, sql: str, question: str) -> Optional[str]:
        """根据SQL查询和问题生成图表"""
        import pandas as pd

        try:
            if not self.chart_generator:
                print("❌ 图表生成器未初始化", file=sys.stderr)
                return None

            sql_lower = sql.lower()

            # 确定图表类型（默认柱状图）
            chart_type = "bar"
            if "饼图" in question or "pie" in question.lower():
                chart_type = "pie"
            elif "折线图" in question or "line" in question.lower() or "趋势" in question:
                chart_type = "line"
            elif "散点图" in question or "scatter" in question.lower():
                chart_type = "scatter"

            # 提取分组列（GROUP BY后面的列）
            group_match = re.search(r'GROUP BY\s+(\w+)', sql_lower)
            x_column = group_match.group(1) if group_match else None

            # 提取聚合列（SUM/AVG/COUNT等）
            agg_match = re.search(r'(?:SUM|AVG|COUNT|MAX|MIN)\s*\(\s*(\w+)\s*\)', sql_lower)
            y_column = agg_match.group(1) if agg_match else None

            if not x_column and not y_column:
                # 如果没有GROUP BY和聚合函数，尝试用查询结果的列
                pass

            # 执行查询获取数据
            conn = self.sql_handler._get_connection()
            df = pd.read_sql_query(sql, conn)

            if df.empty:
                print("❌ 查询结果为空，无法生成图表", file=sys.stderr)
                return None

            if len(df.columns) < 2:
                print(f"❌ 查询结果只有 {len(df.columns)} 列，需要至少2列", file=sys.stderr)
                return None

            # 使用第一列作为X轴，第二列作为Y轴
            x_col = df.columns[0]
            y_col = df.columns[1]

            if self.verbose:
                print(f"📊 生成{chart_type}图表: x={x_col}, y={y_col}")

            # 提取问题的简短描述作为标题
            title = question[:50] + "..." if len(question) > 50 else question

            chart_path = self.chart_generator.create_chart(
                df=df,
                chart_type=chart_type,
                x_column=x_col,
                y_column=y_col,
                title=title
            )
            print(f"✅ 图表已保存: {chart_path}", file=sys.stderr)
            return f"Chart saved to: {chart_path}"

        except Exception as e:
            print(f"❌ 图表生成失败: {e}", file=sys.stderr)
            import traceback
            traceback.print_exc(file=sys.stderr)
            return None


def create_intelligent_agent(
    model_name: str = "qwen-plus",
    temperature: float = 0,
    csv_path: str = "./data/sales_data.csv",
    charts_dir: str = "./charts",
    api_key: Optional[str] = None,
) -> IntelligentDataAnalystAgent:
    """创建智能数据分析Agent

    Args:
        model_name: 模型名称（qwen-turbo, qwen-plus, qwen-max）
        temperature: 模型温度
        csv_path: CSV数据文件路径
        charts_dir: 图表保存目录
        api_key: DashScope API密钥

    Returns:
        IntelligentDataAnalystAgent实例
    """
    # 初始化数据处理器
    initialize_handlers(csv_path=csv_path, charts_dir=charts_dir)

    # 获取API密钥
    if api_key is None:
        api_key = os.getenv("DASHSCOPE_API_KEY")
        if not api_key:
            raise ValueError(
                "DASHSCOPE_API_KEY not found. Please set it in your .env file."
            )

    # 创建LLM
    llm = ChatOpenAI(
        model=model_name,
        temperature=temperature,
        api_key=api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    # 创建SQL处理器
    from .tools import _sql_handler, _chart_generator

    # 创建Agent
    agent = IntelligentDataAnalystAgent(
        llm=llm,
        sql_handler=_sql_handler,
        chart_generator=_chart_generator,
        verbose=True
    )

    return agent


def query_agent(agent: IntelligentDataAnalystAgent, question: str) -> str:
    """查询Agent

    Args:
        agent: Agent实例
        question: 用户问题

    Returns:
        Agent的回复
    """
    result = agent.invoke({"input": question})
    return result.get("output", "未生成响应。")
