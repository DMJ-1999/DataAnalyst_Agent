# 语音驱动的数据分析师（Voice-Driven Data Analyst）

基于 LangChain 智能体的语音驱动数据分析系统。通过语音或文本输入自然语言查询，智能分析您的数据。

**🚀 现已支持阿里云通义千问（Qwen）模型，性价比最高！**

## ✨ 功能特性

- **语音输入**：支持多种语音识别方案（OpenAI Whisper / Google Speech Recognition）
- **智能分析**：基于智谱AI GLM-5 的 LangChain 智能体，理解您的查询意图
- **数据查询**：执行 SQL 查询或 pandas 操作分析数据
- **可视化生成**：自动生成图表和图形
- **Web 界面**：用户友好的 Streamlit 网页界面
- **完全中文化**：所有工具和提示词均已中文化

## 🆓 免费使用

本项目使用智谱AI（阿里云提供的免费API），无需OpenAI账号！

1. 访问 [智谱AI开放平台](https://open.bigmodel.cn/)
2. 注册账号并获取免费 API Key
3. 配置到 `.env` 文件即可使用

## 🚀 快速开始

### 1. 安装依赖

```bash
cd voice_data_analyst
uv sync
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，添加您的智谱AI API Key
```

在 `.env` 文件中设置：
```bash
ZHIPU_API_KEY=your-zhipu-api-key-here
```

### 3. 运行应用

```bash
uv run streamlit run src/ui/streamlit_app.py
```

## 📖 使用方法

### 文本模式
1. 在侧边栏选择"文本"模式
2. 输入您的问题（例如："按产品显示总销售额"）
3. 点击"提交"按钮
4. 查看响应和生成的图表

### 语音模式
1. 在侧边栏选择"语音"模式
2. 点击麦克风按钮开始录音
3. 说出您的问题
4. 点击"处理语音"按钮
5. 查看转录文本、响应结果和图表

**语音识别方案**：
- 如果配置了 `OPENAI_API_KEY`，使用 Whisper（高精度）
- 否则自动使用 Google Speech Recognition（免费）

## 💡 示例查询

- "各地区的总收入是多少？"
- "显示销售额随时间的变化趋势"
- "哪个产品的销售额最高？"
- "按客户细分创建销售额柱状图"
- "比较 Widget A 和 Widget B 的表现"
- "显示销售额前5名的产品"
- "创建各月份销售额的折线图"

## 📁 项目结构

```
voice_data_analyst/
├── src/
│   ├── asr/whisper_client.py       # 语音识别（支持多后端）
│   ├── agent/
│   │   ├── tools.py                # 中文自定义工具
│   │   └── data_analyst_agent.py   # GLM-5 智能体
│   ├── data/
│   │   ├── csv_handler.py          # CSV 操作
│   │   └── sql_handler.py          # SQLite 操作
│   ├── visualization/chart_generator.py # 图表生成
│   └── ui/streamlit_app.py         # 中文 Web 界面
├── data/sales_data.csv             # 示例销售数据
├── charts/                         # 生成的可视化图表
└── tests/test_agent.py             # 单元测试
```

## 🏗️ 系统架构

### ASR 模块（语音识别）
- 支持 OpenAI Whisper API（高精度，需要API密钥）
- 支持 Google Web Speech API（免费，自动使用）
- 支持 CMU Sphinx（离线，免费）
- 自动选择最佳可用方案

### Agent 模块（智能体）
- 使用智谱AI GLM-5 模型
- 完全中文化的提示词
- 带自定义工具的 LangChain 智能体
- ReAct 模式推理

### Data 模块（数据处理）
- CSV 处理器：加载数据文件
- SQLite 处理器：执行 SQL 查询
- 安全检查：防止 SQL 注入

### Visualization 模块（可视化）
- 基于 Matplotlib 的图表生成
- 支持柱状图、折线图、饼图、散点图
- 将图表保存为 PNG 文件

### UI 模块（用户界面）
- 完全中文化的 Streamlit 界面
- 音频录制器集成
- 实时响应显示
- 对话历史跟踪

## 🔒 安全特性

- SQL 注入防护（仅允许 SELECT 查询）
- 通过环境变量保护 API 密钥
- 所有用户输入验证
- 受限的 Python 执行环境

## 🛠️ 开发指南

### 运行测试

```bash
uv run pytest tests/
```

### 添加新工具

1. 在 `src/agent/tools.py` 中创建新的工具函数
2. 使用 `@tool` 装饰器
3. 将工具添加到 `src/agent/data_analyst_agent.py` 中智能体的工具列表
4. 工具描述使用中文

## 📊 示例数据

项目包含真实的销售数据：
- **26 条交易记录**，跨越 3 个月
- **3 个产品**：Widget A、B、C
- **4 个地区**：北方、南方、东方、西方
- **3 个客户细分**：企业、中小企业、消费者
- 字段：日期、产品、地区、数量、金额、客户细分

## ⚙️ 系统要求

- Python 3.10+
- 智谱AI API 密钥（免费获取）
- 网络连接

## 🎯 核心功能

### 6 个自定义工具

| 工具 | 描述 | 输入参数 |
|------|------|---------|
| `get_data_schema` | 获取数据结构信息 | data_type: "csv" 或 "sql" |
| `execute_sql_query` | 执行 SQL SELECT 查询 | query: SQL 查询字符串 |
| `execute_pandas_query` | 执行 pandas 表达式 | expression: pandas 表达式 |
| `create_chart` | 生成可视化图表 | chart_type, x_column, y_column, title |
| `list_columns` | 列出可用列 | 无需参数 |
| `get_data_summary` | 获取统计摘要 | 无需参数 |

### 支持的图表类型

- **柱状图（Bar）**：用于比较数据
- **折线图（Line）**：用于趋势分析
- **饼图（Pie）**：用于比例展示
- **散点图（Scatter）**：用于相关性分析

### 支持的 GLM 模型

- `glm-4-flash`：快速响应，推荐使用（默认）
- `glm-4`：标准模型
- `glm-4-plus`：增强模型
- `glm-4-air`：轻量模型

## 📝 开发路线图

- [x] 支持智谱AI GLM-5 模型
- [x] 完全中文化界面和工具
- [x] 多种语音识别方案
- [ ] 支持更多数据源（Excel、数据库连接）
- [ ] 添加数据导出功能
- [ ] 支持自定义数据上传
- [ ] 多语言支持
- [ ] 离线模式（本地模型）

## 🤝 贡献

欢迎贡献代码！请查看测试文件了解项目结构。

## 📄 许可证

MIT License

## 🙏 致谢

- LangChain - 智能体框架
- 智谱AI - GLM-5 模型（免费API）
- OpenAI - Whisper ASR（可选）
- Google - Web Speech API（免费）
- Streamlit - Web 界面框架
- Matplotlib - 可视化库

## ❓ 常见问题

**Q: 必须要 OpenAI API 密钥吗？**
A: 不需要！本项目默认使用智谱AI的免费API。语音识别部分如果没有OpenAI密钥会自动使用Google的免费服务。

**Q: 智谱AI API 如何获取？**
A: 访问 https://open.bigmodel.cn/ 注册账号，即可获得免费的API密钥。

**Q: 语音识别支持哪些语言？**
A: 中文和英文均可，系统会自动识别。

**Q: 如何切换 GLM 模型？**
A: 在 `.env` 文件中修改 `MODEL_NAME`，可选：glm-4-flash、glm-4、glm-4-plus、glm-4-air。

---

**注意**：首次使用前，请确保在 `.env` 文件中配置您的智谱AI API 密钥。
