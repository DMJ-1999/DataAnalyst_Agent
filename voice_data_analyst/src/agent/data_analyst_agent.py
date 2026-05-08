"""Data Analyst Agent using LangChain with intelligent SQL generation."""

import os
from typing import Optional

# 导入新的智能Agent
from .text_to_sql_agent import create_intelligent_agent, query_agent as intelligent_query_agent

# 保留向后兼容
from .text_to_sql_agent import IntelligentDataAnalystAgent


def create_data_analyst_agent(
    model_name: str = "qwen-plus",
    temperature: float = 0,
    csv_path: str = "./data/sales_data.csv",
    charts_dir: str = "./charts",
    api_key: Optional[str] = None,
) -> IntelligentDataAnalystAgent:
    """创建数据分析Agent（智能SQL版本）

    Args:
        model_name: Qwen模型名称
        temperature: 模型温度
        csv_path: CSV数据文件路径
        charts_dir: 图表保存目录
        api_key: DashScope API密钥

    Returns:
        IntelligentDataAnalystAgent实例
    """
    return create_intelligent_agent(
        model_name=model_name,
        temperature=temperature,
        csv_path=csv_path,
        charts_dir=charts_dir,
        api_key=api_key,
    )


def query_agent(agent: IntelligentDataAnalystAgent, question: str) -> str:
    """查询Agent

    Args:
        agent: Agent实例
        question: 用户问题

    Returns:
        Agent的回复
    """
    return intelligent_query_agent(agent, question)
