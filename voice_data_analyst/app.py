"""
语音数据分析师 - 启动脚本

直接运行此文件即可启动应用：
- 右键点击 -> Run Python
- 或者在终端运行: python app.py
"""

import os
import sys
from pathlib import Path

# 获取当前脚本所在目录（voice_data_analyst/）
script_dir = Path(__file__).parent

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(script_dir))

# 设置工作目录为脚本所在目录
os.chdir(script_dir)

# 设置 Streamlit 配置
os.environ["STREAMLIT_SERVER_FILEWATCHERTYPE"] = "none"


def main():
    """启动 Streamlit 应用"""
    import subprocess

    # 获取 streamlit_app.py 的路径
    app_path = script_dir / "src" / "ui" / "streamlit_app.py"

    print("=" * 50)
    print("语音数据分析师")
    print("=" * 50)
    print()
    print(f"启动文件: {app_path}")
    print()
    print("应用将在浏览器中自动打开...")
    print("按 Ctrl+C 可停止应用")
    print("=" * 50)
    print()

    # 启动 Streamlit
    try:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                str(app_path),
                "--server.headless",
                "true",
            ],
            check=True,
        )
    except KeyboardInterrupt:
        print("\n应用已停止")
    except Exception as e:
        print(f"\n启动失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
