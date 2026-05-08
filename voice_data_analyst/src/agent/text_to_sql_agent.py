"""Intelligent Agent with Natural Language to SQL conversion and multi-task support."""

import os
import sys
import json
import re
from typing import Optional, List

try:
    from langchain_openai import ChatOpenAI
except ImportError:
    from langchain_community.chat_models import ChatOpenAI

from .tools import initialize_handlers
from ..data.sql_handler import SQLHandler
from ..visualization.chart_generator import ChartGenerator


# System prompt for task splitting
TASK_SPLIT_PROMPT = """你是一个任务分析专家。请分析用户的问题，判断是否包含多个独立的查询请求。

用户问题：{question}

请分析：
1. 这个问题是否包含多个独立的查询请求？
2. 如果有多个，请将它们拆分为独立的子任务。

回复格式（JSON）：
{{
    "is_multi_task": true/false,
    "tasks": [
        {{"id": 1, "description": "任务描述1", "needs_chart": true/false}},
        {{"id": 2, "description": "任务描述2", "needs_chart": true/false}}
    ]
}}

如果只有一个任务，回复：
{{
    "is_multi_task": false,
    "tasks": [
        {{"id": 1, "description": "原问题描述", "needs_chart": false}}
    ]
}}

只返回JSON，不要其他文字。"""


# System prompt for SQL generation
SQL_GENERATION_PROMPT = """你是一个SQL专家，负责将用户的自然语言问题转换为准确的SQL查询语句。

⚠️ 重要规则：
1. **一次只生成一条SQL语句**
2. **不能使用分号分隔多条SQL**
3. **如果用户问题涉及多个查询，只处理当前指定的任务**

数据库表结构：

## sales_data 表（销售记录）
字段：sale_id, date, product_id, product_name, region, quantity, amount, customer_segment

## products 表（产品信息）
字段：product_id, product_name, category, unit_price, stock_quantity, supplier

当前任务：{task}

请只返回一条SQL语句，不要包含任何解释。SQL语句："""


class IntelligentDataAnalystAgent:
    """智能数据分析Agent，支持自然语言转SQL和多任务处理"""

    def __init__(self, llm, sql_handler: SQLHandler, chart_generator: Optional[ChartGenerator] = None, verbose: bool = True):
        self.llm = llm
        self.sql_handler = sql_handler
        self.chart_generator = chart_generator
        self.verbose = verbose

    def _split_tasks(self, question: str) -> List[dict]:
        """将用户问题拆分为多个独立任务"""
        prompt = TASK_SPLIT_PROMPT.format(question=question)

        try:
            response = self.llm.invoke(prompt)
            content = response.content.strip()

            # 提取JSON
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                result = json.loads(json_match.group())

                if self.verbose:
                    print(f"📋 任务拆分结果: {result}")

                return result.get("tasks", [{"id": 1, "description": question, "needs_chart": False}])
        except Exception as e:
            if self.verbose:
                print(f"任务拆分失败，作为单任务处理: {e}")

        return [{"id": 1, "description": question, "needs_chart": False}]

    def _generate_sql(self, task: str) -> str:
        """使用LLM生成SQL查询语句"""
        prompt = SQL_GENERATION_PROMPT.format(task=task)

        try:
            response = self.llm.invoke(prompt)
            sql = response.content.strip()

            # 清理SQL语句
            sql = re.sub(r'```sql\s*', '', sql)
            sql = re.sub(r'```\s*', '', sql)
            sql = sql.strip()

            # 移除可能的分号和后续内容（防止多语句）
            if ';' in sql:
                sql = sql.split(';')[0].strip()

            # 自动修正表名
            sql = re.sub(r'\bFROM\s+sales\b(?!_data)', 'FROM sales_data', sql, flags=re.IGNORECASE)
            sql = re.sub(r'\bJOIN\s+sales\b(?!_data)', 'JOIN sales_data', sql, flags=re.IGNORECASE)

            if self.verbose:
                print(f"🔍 生成的SQL: {sql}")

            return sql
        except Exception as e:
            if self.verbose:
                print(f"SQL生成错误: {e}")
            return ""

    def _should_use_sql(self, question: str) -> bool:
        """判断是否需要使用SQL查询"""
        sql_keywords = [
            '销售', '商品', '产品', '查询', '统计', '数量', '金额', '显示',
            '哪个', '多少', '最高', '最低', '前', '排名', '地区', '日期',
            '客户', '库存', '类别', '价格', '趋势', '对比', '分析', '提取',
            '记录', '数据', '列出'
        ]
        return any(keyword in question for keyword in sql_keywords)

    def _execute_task(self, task: dict, original_question: str) -> dict:
        """执行单个任务"""
        task_desc = task.get("description", "")
        needs_chart = task.get("needs_chart", False) or self._detect_chart_request(task_desc)

        if self.verbose:
            print(f"\n--- 处理任务: {task_desc} ---")

        # 判断是否需要SQL
        if not self._should_use_sql(task_desc):
            response = self.llm.invoke(f"你是一个数据分析助手。请简洁回答：{task_desc}")
            return {"output": response.content, "task": task_desc}

        # 生成SQL
        sql = self._generate_sql(task_desc)
        if not sql:
            return {"output": f"无法为任务生成查询：{task_desc}", "task": task_desc}

        # 执行查询
        result = self.sql_handler.execute_query(sql)

        if result.startswith("Error"):
            if self.verbose:
                print(f"❌ SQL执行失败: {result}")
            return {"output": f"查询失败：{result}", "task": task_desc}

        if self.verbose:
            print(f"✅ 查询结果: {result[:200]}...")

        # 生成图表
        chart_path = None
        if needs_chart:
            chart_result = self._create_chart_from_query(sql, task_desc)
            if chart_result and "Chart saved to:" in chart_result:
                chart_path = chart_result.split("Chart saved to:")[-1].strip()
                if self.verbose:
                    print(f"📊 图表已生成: {chart_path}")

        # 生成分析
        analysis_prompt = f"""任务：{task_desc}

SQL查询：{sql}

查询结果：
{result}

请基于查询结果回答。要求：
1. 直接回答，总结关键数据
2. 列举具体数字
3. 简洁专业"""

        response = self.llm.invoke(analysis_prompt)

        task_result = {"output": response.content, "task": task_desc}
        if chart_path:
            task_result["chart_path"] = chart_path

        return task_result

    def invoke(self, inputs: dict) -> dict:
        """执行智能分析，支持多任务"""
        question = inputs.get("input", "")

        if self.verbose:
            print(f"\n{'='*60}")
            print(f"用户问题: {question}")
            print(f"{'='*60}")

        # 判断是否需要SQL
        if not self._should_use_sql(question):
            response = self.llm.invoke(f"你是一个数据分析助手。请简洁回答：{question}")
            return {"output": response.content}

        # 拆分任务
        tasks = self._split_tasks(question)

        if len(tasks) > 1:
            if self.verbose:
                print(f"\n🔄 检测到 {len(tasks)} 个独立任务，将分别处理...\n")

            results = []
            chart_paths = []

            for task in tasks:
                result = self._execute_task(task, question)
                results.append(result)
                if "chart_path" in result:
                    chart_paths.append(result["chart_path"])

            # 合并结果
            combined_output = self._combine_results(results, question)

            output = {"output": combined_output}
            if chart_paths:
                output["chart_paths"] = chart_paths
                output["chart_path"] = chart_paths[0]  # 兼容旧接口

            return output
        else:
            # 单任务处理
            return self._execute_task(tasks[0], question)

    def _combine_results(self, results: List[dict], original_question: str) -> str:
        """合并多个任务的结果"""
        combined = []

        for i, result in enumerate(results, 1):
            task_desc = result.get("task", f"任务{i}")
            output = result.get("output", "")

            combined.append(f"【任务{i}】{task_desc}\n{output}")

        return "\n\n".join(combined)

    def _detect_chart_request(self, question: str) -> bool:
        """检测用户是否需要生成图表"""
        chart_keywords = [
            '图表', '柱状图', '折线图', '饼图', '散点图',
            '趋势图', '走势图', '变化图', '对比图', '分布图',
            '可视化', '画图', '生成图', '展示图', '绘制', '图形', '作图',
            'chart', 'plot', 'graph', 'bar chart', 'line chart', 'pie chart'
        ]
        return any(keyword in question.lower() for keyword in chart_keywords)

    def _create_chart_from_query(self, sql: str, question: str) -> Optional[str]:
        """根据SQL查询和问题生成图表"""
        import pandas as pd

        try:
            if not self.chart_generator:
                print("❌ 图表生成器未初始化", file=sys.stderr)
                return None

            # 确定图表类型
            chart_type = "bar"
            if "饼图" in question or "pie" in question.lower():
                chart_type = "pie"
            elif "折线图" in question or "line" in question.lower() or "趋势" in question:
                chart_type = "line"
            elif "散点图" in question or "scatter" in question.lower():
                chart_type = "scatter"

            # 执行查询获取数据
            conn = self.sql_handler._get_connection()
            df = pd.read_sql_query(sql, conn)

            if df.empty or len(df.columns) < 2:
                print(f"❌ 无法生成图表：数据为空或列数不足", file=sys.stderr)
                return None

            x_col = df.columns[0]
            y_col = df.columns[1]

            if self.verbose:
                print(f"📊 生成{chart_type}图表: x={x_col}, y={y_col}")

            title = question[:50] + "..." if len(question) > 50 else question

            chart_path = self.chart_generator.create_chart(
                df=df, chart_type=chart_type, x_column=x_col, y_column=y_col, title=title
            )
            return f"Chart saved to: {chart_path}"

        except Exception as e:
            print(f"❌ 图表生成失败: {e}", file=sys.stderr)
            return None


def create_intelligent_agent(
    model_name: str = "qwen-plus",
    temperature: float = 0,
    csv_path: str = "./data/sales_data.csv",
    charts_dir: str = "./charts",
    api_key: Optional[str] = None,
) -> IntelligentDataAnalystAgent:
    """创建智能数据分析Agent"""
    initialize_handlers(csv_path=csv_path, charts_dir=charts_dir)

    if api_key is None:
        api_key = os.getenv("DASHSCOPE_API_KEY")
        if not api_key:
            raise ValueError("DASHSCOPE_API_KEY not found. Please set it in your .env file.")

    llm = ChatOpenAI(
        model=model_name,
        temperature=temperature,
        api_key=api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    from .tools import _sql_handler, _chart_generator

    return IntelligentDataAnalystAgent(
        llm=llm,
        sql_handler=_sql_handler,
        chart_generator=_chart_generator,
        verbose=True
    )


def query_agent(agent: IntelligentDataAnalystAgent, question: str) -> str:
    """查询Agent"""
    result = agent.invoke({"input": question})
    return result.get("output", "未生成响应。")
