@echo off
echo ========================================
echo 语音数据分析师 - 快速启动
echo ========================================
echo.

REM 检查 .env 文件是否存在
if not exist .env (
    echo [1/3] 正在创建 .env 文件...
    copy .env.example .env
    echo .env 文件已创建！
) else (
    echo [1/3] .env 文件已存在
)
echo.

REM 安装依赖
echo [2/3] 正在安装依赖...
uv sync
echo.

REM 启动应用
echo [3/3] 正在启动 Streamlit 应用...
echo.
echo ========================================
echo 应用将在浏览器中自动打开
echo 按 Ctrl+C 可停止应用
echo ========================================
echo.

uv run streamlit run src/ui/streamlit_app.py
