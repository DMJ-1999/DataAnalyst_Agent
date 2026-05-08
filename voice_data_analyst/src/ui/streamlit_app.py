"""Streamlit web UI for Voice Data Analyst."""

import os
import sys
from pathlib import Path

# 支持直接运行此文件
if __name__ == "__main__" or not __package__:
    # 添加项目根目录到路径
    project_root = Path(__file__).parent.parent.parent
    sys.path.insert(0, str(project_root))
    from src.agent.data_analyst_agent import create_data_analyst_agent, query_agent
    from src.asr.whisper_client import transcribe_audio
else:
    # 作为模块导入时使用相对导入
    from ..agent.data_analyst_agent import create_data_analyst_agent, query_agent
    from ..asr.whisper_client import transcribe_audio

import streamlit as st
from dotenv import load_dotenv
from PIL import Image

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Voice Data Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown(
    """
<style>
    .stButton>button {
        width: 100%;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .user-message {
        background-color: #e6f3ff;
    }
    .assistant-message {
        background-color: #f0f0f0;
    }
</style>
""",
    unsafe_allow_html=True,
)


def initialize_session_state():
    """Initialize Streamlit session state."""
    if "agent" not in st.session_state:
        with st.spinner("正在初始化智能体..."):
            api_key = os.getenv("DASHSCOPE_API_KEY")
            if not api_key:
                st.error(
                    "未找到 DASHSCOPE_API_KEY。请在 .env 文件中设置。"
                )
                st.info("获取 API Key: https://dashscope.console.aliyun.com/apiKey")
                st.stop()

            try:
                st.session_state.agent = create_data_analyst_agent(
                    model_name=os.getenv("MODEL_NAME", "qwen-plus"),
                    csv_path=os.getenv("DATA_PATH", "./data/sales_data.csv"),
                    charts_dir=os.getenv("CHARTS_PATH", "./charts"),
                    api_key=api_key,
                )
            except Exception as e:
                st.error(f"初始化智能体失败：{str(e)}")
                st.stop()

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []


def process_text_input(query: str):
    """Process text query through the agent.

    Args:
        query: User's text query

    Returns:
        Agent's response (dict or str)
    """
    try:
        result = st.session_state.agent.invoke({"input": query})
        return result  # 返回完整的result，可能包含chart_path
    except Exception as e:
        return {"output": f"Error processing query: {str(e)}"}


def process_voice_input(audio_bytes: bytes) -> str:
    """Process voice input through ASR and agent.

    Args:
        audio_bytes: Raw audio bytes

    Returns:
        Transcribed text
    """
    try:
        # Auto-select ASR backend
        # Priority: Tongyi Tingwu (Alibaba Cloud, best for Chinese) -> OpenAI Whisper -> Google Speech
        dashscope_key = os.getenv("DASHSCOPE_API_KEY")
        openai_key = os.getenv("OPENAI_API_KEY")

        if dashscope_key:
            backend = "tingwu"
            api_key = dashscope_key
        elif openai_key:
            backend = "whisper"
            api_key = openai_key
        else:
            backend = "google"
            api_key = None

        transcribed = transcribe_audio(
            audio_bytes,
            api_key=api_key,
            backend=backend
        )
        return transcribed
    except Exception as e:
        return f"语音识别错误：{str(e)}"


def display_chart(chart_path: str) -> None:
    """Display a chart image in the UI.

    Args:
        chart_path: Path to chart image file
    """
    try:
        path = Path(chart_path)
        if path.exists():
            image = Image.open(path)
            st.image(image, use_container_width=True)
        else:
            st.warning(f"Chart file not found: {chart_path}")
    except Exception as e:
        st.error(f"Error displaying chart: {str(e)}")


def extract_and_display_charts(response: str) -> None:
    """Extract chart paths from response and display them.

    Args:
        response: Agent's response text
    """
    # Support both English and Chinese responses
    if "Chart saved to:" in response or "图表已保存到：" in response:
        lines = response.split("\n")
        for line in lines:
            if "Chart saved to:" in line or "图表已保存到：" in line:
                # Handle both formats
                if "Chart saved to:" in line:
                    chart_path = line.split("Chart saved to:")[-1].strip()
                else:
                    chart_path = line.split("图表已保存到：")[-1].strip()
                display_chart(chart_path)


def main():
    """Main application."""
    # Initialize
    initialize_session_state()

    # Title
    st.title("📊 语音数据分析师")
    st.markdown(
        "使用自然语言查询销售数据。"
        "智能体将分析数据并生成可视化图表。"
    )

    # Sidebar
    with st.sidebar:
        st.header("⚙️ 设置")
        input_mode = st.radio("输入模式", ["文本", "语音"], horizontal=True)

        st.divider()

        st.header("💡 示例查询")
        examples = [
            "按产品显示总销售额",
            "销售额随时间的变化趋势",
            "哪个产品的销售额最高？",
            "创建各地区销售额的柱状图",
            "比较不同客户细分的销售情况",
        ]

        for example in examples:
            if st.button(example, key=example):
                st.session_state["query"] = example

        st.divider()

        if st.button("清空对话历史"):
            st.session_state.chat_history = []
            st.rerun()

    # Main input area
    col1, col2 = st.columns([2, 1])

    with col1:
        if input_mode == "文本":
            query = st.text_area(
                "输入您的问题：",
                value=st.session_state.get("query", ""),
                height=100,
                placeholder="例如：显示销售额前5名的产品",
            )

            submit = st.button("提交", type="primary")

            if submit and query:
                with st.spinner("分析中..."):
                    result = process_text_input(query)

                # 提取响应文本
                if isinstance(result, dict):
                    response = result.get("output", "未生成响应")
                else:
                    response = str(result)

                # Add to chat history
                st.session_state.chat_history.append(
                    {"role": "user", "content": query}
                )

                # 检查是否有图表路径（支持单个和多个）
                chart_paths = []
                if isinstance(result, dict):
                    if "chart_paths" in result:
                        chart_paths = result["chart_paths"]
                    elif "chart_path" in result:
                        chart_paths = [result["chart_path"]]

                if chart_paths:
                    st.session_state.chat_history.append(
                        {"role": "assistant", "content": response, "chart_paths": chart_paths}
                    )

                    # Display response
                    st.markdown("**回复：**")
                    st.markdown(response)

                    # Display all charts
                    for i, chart_path in enumerate(chart_paths):
                        if len(chart_paths) > 1:
                            st.markdown(f"**图表 {i+1}：**")
                        display_chart(chart_path)
                else:
                    st.session_state.chat_history.append(
                        {"role": "assistant", "content": response}
                    )

                    # Display response
                    st.markdown("**回复：**")
                    st.markdown(response)

                    # Display any charts (for backward compatibility)
                    extract_and_display_charts(response)

        else:  # Voice mode
            st.markdown("### 语音输入")
            st.markdown("点击麦克风按钮录制您的问题：")

            try:
                from audio_recorder_streamlit import audio_recorder

                audio_bytes = audio_recorder(
                    text="点击录音",
                    recording_color="#e74c3c",
                    neutral_color="#3498db",
                    icon_name="microphone",
                    icon_size="2x",
                )

                if audio_bytes:
                    st.audio(audio_bytes, format="audio/wav")

                    if st.button("处理语音", type="primary"):
                        # Transcribe
                        with st.spinner("识别中..."):
                            transcribed = process_voice_input(audio_bytes)

                        if transcribed and not transcribed.startswith("错误") and not transcribed.startswith("语音识别错误"):
                            st.markdown(f"**识别结果：** {transcribed}")

                            # Process through agent
                            with st.spinner("分析中..."):
                                result = process_text_input(transcribed)

                            # Extract response text
                            if isinstance(result, dict):
                                response = result.get("output", "未生成响应")
                            else:
                                response = str(result)

                            # Add to chat history
                            st.session_state.chat_history.append(
                                {"role": "user", "content": transcribed}
                            )

                            # Check for chart paths (support single and multiple)
                            chart_paths = []
                            if isinstance(result, dict):
                                if "chart_paths" in result:
                                    chart_paths = result["chart_paths"]
                                elif "chart_path" in result:
                                    chart_paths = [result["chart_path"]]

                            if chart_paths:
                                st.session_state.chat_history.append(
                                    {"role": "assistant", "content": response, "chart_paths": chart_paths}
                                )

                                # Display response
                                st.markdown("**回复：**")
                                st.markdown(response)

                                # Display all charts
                                for i, chart_path in enumerate(chart_paths):
                                    if len(chart_paths) > 1:
                                        st.markdown(f"**图表 {i+1}：**")
                                    display_chart(chart_path)
                            else:
                                st.session_state.chat_history.append(
                                    {"role": "assistant", "content": response}
                                )

                                # Display response
                                st.markdown("**回复：**")
                                st.markdown(response)

                                # Display any charts (for backward compatibility)
                                extract_and_display_charts(response)
                        else:
                            st.error(transcribed)

            except ImportError:
                st.error(
                    "语音输入需要安装 `audio-recorder-streamlit` 包。"
                    "运行命令：`pip install audio-recorder-streamlit`"
                )
                st.info("或者使用文本模式进行输入。")

    # Display chat history
    with col2:
        st.markdown("### 对话历史")
        if st.session_state.chat_history:
            for msg in st.session_state.chat_history:
                role = msg["role"]
                content = msg["content"]
                css_class = (
                    "user-message" if role == "user" else "assistant-message"
                )
                role_name = "用户" if role == "user" else "助手"
                st.markdown(
                    f'<div class="chat-message {css_class}"><strong>{role_name}:</strong><br>{content}</div>',
                    unsafe_allow_html=True,
                )
                # 如果有图表，显示图表缩略图（支持多个）
                chart_paths = msg.get("chart_paths") or ([msg.get("chart_path")] if "chart_path" in msg else [])
                for chart_path in chart_paths:
                    if chart_path and Path(chart_path).exists():
                        image = Image.open(chart_path)
                        st.image(image, use_container_width=True)
        else:
            st.info("还没有消息。开始提问吧！")


if __name__ == "__main__":
    main()
