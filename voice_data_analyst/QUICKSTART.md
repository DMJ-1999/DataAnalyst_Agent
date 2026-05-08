# 快速启动指南

## 方式一：右键运行（推荐）

### 步骤 1: 配置环境变量

**重要：** 需要先创建 `.env` 文件

在项目根目录下，复制 `.env.example` 并重命名为 `.env`：

```bash
# Windows (命令行)
copy .env.example .env

# Windows (PowerShell)
Copy-Item .env.example .env

# Mac/Linux
cp .env.example .env
```

您的 `.env` 文件应该包含：
```bash
ZHIPU_API_KEY=sk-4133f2b907304a9386b68800f8677b5c
MODEL_NAME=glm-5
```

### 步骤 2: 右键运行

1. 在 VSCode 中打开 `app.py` 文件
2. 右键点击代码编辑器
3. 选择 **"Run Python"** 或 **"在终端中运行 Python 文件"**
4. 应用将自动启动并在浏览器中打开

### 步骤 3: 使用应用

浏览器会自动打开 `http://localhost:8501`

- **文本模式**：直接输入问题，点击"提交"
- **语音模式**：点击麦克风录音，然后点击"处理语音"

## 方式二：命令行运行

### Windows:

双击运行 `run.bat` 文件，或在终端执行：

```bash
uv sync
uv run streamlit run src/ui/streamlit_app.py
```

### Mac/Linux:

```bash
chmod +x run.sh
./run.sh
```

## 常见问题

### Q: 提示 "未找到 ZHIPU_API_KEY"

**解决方案：**
1. 确认项目根目录下有 `.env` 文件（不是 `.env.example`）
2. 确认文件中有 `ZHIPU_API_KEY=your-key`
3. 重启应用

### Q: 右键运行报错 "Module not found"

**解决方案：**
1. 确保已安装依赖：
   ```bash
   uv sync
   ```
2. 使用 `app.py` 作为启动文件（推荐）
3. 或者在 VSCode 中选择正确的 Python 解释器

### Q: 端口被占用

**解决方案：**
Streamlit 会自动尝试其他端口（8502, 8503...）

### Q: 浏览器没有自动打开

**解决方案：**
手动访问终端中显示的 URL，通常是：
- `http://localhost:8501`

## 项目文件说明

```
voice_data_analyst/
├── app.py                    # 🌟 右键运行此文件
├── run.bat                   # Windows 快速启动脚本
├── run.sh                    # Mac/Linux 快速启动脚本
├── .env.example              # 环境变量模板
├── .env                      # 环境变量（需创建）
├── src/
│   ├── ui/
│   │   └── streamlit_app.py  # Streamlit 应用主文件
│   ├── agent/                # 智能体模块
│   ├── asr/                  # 语音识别模块
│   └── data/                 # 数据处理模块
└── data/
    └── sales_data.csv        # 示例数据
```

## 测试示例查询

启动应用后，可以尝试以下查询：

- "按产品显示总销售额"
- "哪个产品的销售额最高？"
- "创建各地区销售额的柱状图"
- "显示销售额随时间的变化趋势"

---

**提示：** 首次运行时，安装依赖可能需要几分钟时间。
