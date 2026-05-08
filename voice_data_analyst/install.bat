@echo off
echo ========================================
echo 安装语音数据分析师所需依赖
echo ========================================
echo.

echo [1/2] 安装核心依赖...
pip install langchain langchain-community langchain-core
pip install openai zhipuai
pip install pandas matplotlib pillow
pip install streamlit streamlit-audiorecorder
pip install python-dotenv SpeechRecognition pyaudio

echo.
echo [2/2] 验证安装...
python -c "import langchain; print('LangChain version:', langchain.__version__)"
python -c "from langchain_community.chat_models import ChatOpenAI; print('ChatOpenAI imported successfully')"

echo.
echo ========================================
echo 安装完成！
echo ========================================
echo.
echo 现在可以运行应用了：
echo   右键点击 app.py -^> Run Python
echo.
pause
