# 故障排除指南

## 问题：ModuleNotFoundError: No module named 'langchain_openai'

### 解决方案 1：安装缺失的依赖（推荐）

在项目根目录下，双击运行：
- **Windows**: `install.bat`
- 或者在终端执行：

```bash
pip install langchain langchain-community langchain-core
pip install langchain-openai
```

### 解决方案 2：使用兼容的导入

项目代码已经更新为兼容版本，支持从以下包导入：
- `langchain_openai` (优先)
- `langchain_community` (备选)

### 完整安装命令

```bash
# 核心依赖
pip install langchain langchain-community langchain-core langchain-openai

# 模型相关
pip install openai zhipuai

# 数据处理
pip install pandas matplotlib pillow

# Web界面
pip install streamlit streamlit-audiorecorder python-dotenv

# 语音识别
pip install SpeechRecognition pyaudio
```

## 问题：ImportError: cannot import name 'create_tool_calling_agent'

**已修复**：我已经重写了智能体代码，不再依赖特定版本的 API。

新的实现使用基础的 LangChain 类，兼容所有版本。

## 验证安装

运行以下命令验证安装是否成功：

```bash
python -c "import langchain; print('LangChain:', langchain.__version__)"
python -c "from langchain_community.chat_models import ChatOpenAI; print('OK')"
python -c "import streamlit; print('Streamlit:', streamlit.__version__)"
```

## 其他常见问题

### 1. PyAudio 安装失败

**Windows**:
```bash
pip install pipwin
pipwin install pyaudio
```

**Mac**:
```bash
brew install portaudio
pip install pyaudio
```

**Linux**:
```bash
sudo apt-get install python3-pyaudio
pip install pyaudio
```

### 2. Streamlit 端口被占用

Streamlit 会自动尝试其他端口（8502, 8503...）

或手动指定端口：
```bash
streamlit run src/ui/streamlit_app.py --server.port 8502
```

### 3. 找不到 .env 文件

确保：
1. `.env` 文件在项目根目录 `voice_data_analyst/` 下
2. 文件名是 `.env` 而不是 `.env.example`
3. 文件中包含 `ZHIPU_API_KEY`

---

## 快速修复清单

- [ ] 运行 `install.bat` 安装依赖
- [ ] 创建 `.env` 文件（复制 `.env.example`）
- [ ] 右键运行 `app.py`
- [ ] 在浏览器中访问 `http://localhost:8501`

如果还有问题，请提供完整的错误信息。
