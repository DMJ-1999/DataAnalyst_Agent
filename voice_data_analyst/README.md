# 智能语音数据分析师

基于 LangChain 智能体的语音驱动数据分析系统。通过语音或文本输入自然语言查询，自动分析数据并生成可视化图表。

**支持阿里云通义千问（Qwen）大模型 + 通义听悟语音识别，一站式国产化解决方案！**

## 功能特性

- **语音输入**：支持阿里云通义听悟语音识别，中文识别效果优秀
- **智能分析**：基于通义千问（Qwen）大模型，理解自然语言查询意图
- **自动绘图**：根据自然语言描述自动生成柱状图、折线图、饼图等
- **SQL查询**：自动将自然语言转换为SQL并执行查询
- **Web界面**：用户友好的 Streamlit 网页界面
- **完全中文化**：所有工具和提示词均已中文化

## 系统架构

```
用户语音/文本输入
       ↓
┌─────────────────────────────────────┐
│         ASR 语音识别模块             │
│  (阿里云通义听悟 / Google Speech)    │
└─────────────────────────────────────┘
       ↓
┌─────────────────────────────────────┐
│       LangChain 智能体模块           │
│  (通义千问 Qwen + ReAct 推理模式)    │
└─────────────────────────────────────┘
       ↓
┌──────────────┬──────────────────────┐
│  数据处理    │     可视化生成        │
│ (SQLite)     │   (Matplotlib)       │
└──────────────┴──────────────────────┘
       ↓
   结果输出 + 图表展示
```

## 快速开始

### 1. 安装依赖

```bash
cd voice_data_analyst
pip install -r requirements.txt
```

或使用 uv：
```bash
uv sync
```

### 2. 配置环境变量

创建 `.env` 文件：

```bash
# 阿里云 DashScope API Key（必填）
DASHSCOPE_API_KEY=sk-your-api-key-here

# 模型名称（可选，默认 qwen-plus）
MODEL_NAME=qwen-plus

# 数据路径（可选）
DATA_PATH=./data/sales_data.csv
CHARTS_PATH=./charts
```

**获取 API Key**：
1. 访问 [阿里云 DashScope 控制台](https://dashscope.console.aliyun.com/apiKey)
2. 注册/登录阿里云账号
3. 创建 API Key（新用户有免费额度）

### 3. 运行应用

```bash
python app.py
```

或直接运行：
```bash
streamlit run src/ui/streamlit_app.py
```

应用将在浏览器中自动打开。

## 使用方法

### 文本模式

1. 在侧边栏选择"文本"模式
2. 输入问题，例如："创建各地区销售额的柱状图"
3. 点击"提交"按钮
4. 查看分析结果和生成的图表

### 语音模式

1. 在侧边栏选择"语音"模式
2. 点击麦克风按钮开始录音
3. 说出问题（建议 2-5 秒）
4. 点击"处理语音"按钮
5. 查看识别结果、分析响应和图表

## 示例查询

### 基础查询
- "显示销售额的前5名商品"
- "各地区的销售情况"
- "哪个产品销售额最高"
- "2024年1月的销售总额"

### 图表生成
- "创建各地区销售额的柱状图"
- "显示销售额随时间的趋势图"
- "各产品销售额的饼图"
- "数量与金额的散点图"

### 关键词说明

| 关键词 | 图表类型 |
|--------|----------|
| 柱状图 | 柱状对比 |
| 折线图/趋势图 | 趋势变化 |
| 饼图 | 占比分布 |
| 散点图 | 相关性分析 |

## 项目结构

```
voice_data_analyst/
├── app.py                          # 应用入口
├── .env                            # 环境配置
├── requirements.txt                # 依赖列表
├── src/
│   ├── asr/
│   │   └── whisper_client.py       # 语音识别（通义听悟/Google）
│   ├── agent/
│   │   ├── tools.py                # LangChain 自定义工具
│   │   ├── text_to_sql_agent.py    # 自然语言转SQL智能体
│   │   └── data_analyst_agent.py   # 智能体封装
│   ├── data/
│   │   ├── csv_handler.py          # CSV 文件处理
│   │   └── sql_handler.py          # SQLite 数据库操作
│   ├── visualization/
│   │   └── chart_generator.py      # Matplotlib 图表生成
│   └── ui/
│       └── streamlit_app.py        # Streamlit Web 界面
├── data/
│   ├── sales_data.csv              # 销售数据示例
│   └── products.csv                # 产品信息示例
└── charts/                         # 生成的图表保存目录
```

## 支持的模型

### 大语言模型（通义千问）

| 模型 | 说明 | 推荐场景 |
|------|------|----------|
| qwen-turbo | 快速响应 | 简单查询 |
| qwen-plus | 平衡性能 | **默认推荐** |
| qwen-max | 最强能力 | 复杂分析 |

### 语音识别

| 后端 | 说明 | 中文效果 |
|------|------|----------|
| 通义听悟 (Tingwu) | 阿里云 DashScope | 优秀（推荐） |
| Google Speech | 免费 API | 一般 |
| OpenAI Whisper | 需要 API Key | 优秀 |

## 技术实现

### 自然语言转 SQL

1. 用户输入自然语言问题
2. LLM 生成对应的 SQL 查询语句
3. 自动修正表名和字段名
4. 执行 SQL 并获取结果
5. LLM 分析结果并生成自然语言回答

### 自动图表生成

1. 检测用户请求中的图表关键词
2. 从 SQL 中提取分组字段和聚合字段
3. 执行查询获取数据
4. 根据关键词选择图表类型
5. 生成并保存图表

### 语音识别流程

1. 录制 WAV 音频（48000Hz 立体声）
2. 转换为 16000Hz 单声道
3. 调用通义听悟 API 识别
4. 返回识别文本

## 示例数据

项目包含两份示例数据：

**sales_data.csv（销售记录）**
- 26 条交易记录
- 字段：sale_id, date, product_id, product_name, region, quantity, amount, customer_segment
- 时间范围：2024年1月 - 3月

**products.csv（产品信息）**
- 5 个产品
- 字段：product_id, product_name, category, unit_price, stock_quantity, supplier

## 安全特性

- SQL 注入防护：仅允许 SELECT 查询
- 危险关键词拦截：DROP, DELETE, UPDATE, INSERT 等
- API 密钥保护：通过环境变量存储
- 音频文件大小限制：最大 25MB

## 常见问题

**Q: 如何获取阿里云 API Key？**
A: 访问 https://dashscope.console.aliyun.com/apiKey 注册并创建。

**Q: 语音识别效果不好怎么办？**
A: 确保录音环境安静，说话清晰，时长 2-5 秒。系统会自动将音频转换为最佳格式。

**Q: 支持哪些图表类型？**
A: 柱状图、折线图、饼图、散点图。

**Q: 可以用自己的数据吗？**
A: 可以，将 CSV 文件放入 `data/` 目录，并修改 `.env` 中的 `DATA_PATH`。

**Q: 如何切换模型？**
A: 在 `.env` 中修改 `MODEL_NAME=qwen-plus` 为其他模型。

## 依赖说明

```
langchain>=0.3.0          # 智能体框架
langchain-openai>=0.3.0   # OpenAI 兼容接口
openai>=1.0.0             # API 客户端
dashscope>=1.20.0         # 阿里云 DashScope SDK
pandas>=2.0.0             # 数据处理
matplotlib>=3.7.0         # 图表生成
streamlit>=1.30.0         # Web 界面
streamlit-audiorecorder   # 语音录制
SpeechRecognition>=3.10.0 # Google 语音识别备选
```

## 许可证

MIT License

## 致谢

- [LangChain](https://github.com/langchain-ai/langchain) - 智能体框架
- [阿里云 DashScope](https://dashscope.aliyun.com/) - 通义千问大模型 & 通义听悟语音识别
- [Streamlit](https://streamlit.io/) - Web 界面框架
- [Matplotlib](https://matplotlib.org/) - 可视化库
