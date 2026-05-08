# 配置指南

本文档详细说明如何配置语音数据分析师项目。

## 1. 获取智谱AI API 密钥

### 步骤 1: 注册账号

1. 访问 [智谱AI开放平台](https://open.bigmodel.cn/)
2. 点击右上角"注册/登录"
3. 使用手机号或邮箱注册

### 步骤 2: 获取 API Key

1. 登录后，进入控制台
2. 点击左侧菜单"API密钥"
3. 点击"创建新的API密钥"
4. 复制生成的 API Key

### 步骤 3: 配置到项目

编辑项目根目录下的 `.env` 文件：

```bash
ZHIPU_API_KEY=your-api-key-here
```

## 2. 选择 GLM 模型

智谱AI 提供多个 GLM 模型，您可以根据需求选择：

| 模型 | 特点 | 适用场景 | 推荐指数 |
|------|------|----------|---------|
| glm-4-flash | 速度快，成本低 | 日常查询、快速响应 | ⭐⭐⭐⭐⭐ |
| glm-4 | 标准模型 | 复杂分析 | ⭐⭐⭐⭐ |
| glm-4-plus | 增强能力 | 高级推理、复杂任务 | ⭐⭐⭐ |
| glm-4-air | 轻量模型 | 简单查询 | ⭐⭐ |

在 `.env` 文件中设置：

```bash
MODEL_NAME=glm-4-flash
```

## 3. 语音识别配置

### 方案 A: Google Web Speech API（推荐，免费）

**无需配置**，系统会自动使用此方案。

优点：
- 完全免费
- 无需 API 密钥
- 支持中文和英文

缺点：
- 需要网络连接
- 可能有识别精度限制

### 方案 B: OpenAI Whisper（高精度）

如果您需要更高的语音识别精度，可以使用 OpenAI Whisper：

1. 获取 OpenAI API Key: https://platform.openai.com/api-keys
2. 在 `.env` 文件中添加：

```bash
OPENAI_API_KEY=sk-your-openai-key-here
```

系统会自动优先使用 Whisper。

## 4. 完整配置示例

`.env` 文件示例：

```bash
# 智谱AI API 配置（必需）
ZHIPU_API_KEY=your-zhipu-api-key-here

# 模型配置
MODEL_NAME=glm-4-flash
TEMPERATURE=0.0
MAX_ITERATIONS=10

# 数据配置
DATA_PATH=./data/sales_data.csv
CHARTS_PATH=./charts

# OpenAI API 配置（可选，用于高精度语音识别）
# OPENAI_API_KEY=sk-your-openai-key-here
```

## 5. 测试配置

运行以下命令测试配置是否正确：

```bash
# 安装依赖
uv sync

# 运行测试
uv run pytest tests/test_agent.py -v

# 启动应用
uv run streamlit run src/ui/streamlit_app.py
```

## 6. 常见问题

### Q: 提示 "ZHIPU_API_KEY not found"

**解决方案**：
1. 确认 `.env` 文件在项目根目录
2. 确认 `.env` 文件中有 `ZHIPU_API_KEY=...`
3. 重启 Streamlit 应用

### Q: 语音识别不工作

**解决方案**：
1. 确认已安装 `SpeechRecognition` 包
2. 检查网络连接（Google 需要网络）
3. 尝试使用文本模式

### Q: API 调用失败

**解决方案**：
1. 检查 API Key 是否正确
2. 检查账户余额
3. 检查网络连接
4. 查看错误日志

## 7. 成本说明

### 智谱AI GLM-5

- **免费额度**：新用户有免费额度
- **按量计费**：根据 token 数量计费
- **价格透明**：在控制台可查看实时消耗

### OpenAI Whisper（可选）

- 按音频时长计费
- $0.006/分钟
- 如果不需要高精度，建议使用免费的 Google 方案

## 8. 高级配置

### 调整模型参数

在 `.env` 文件中：

```bash
# 温度参数（0-1，越小越确定）
TEMPERATURE=0.0

# 最大迭代次数
MAX_ITERATIONS=10
```

### 使用自定义数据

1. 准备您的 CSV 文件
2. 修改 `.env` 文件：

```bash
DATA_PATH=./data/your_data.csv
```

3. 重启应用

## 9. 部署建议

### 本地开发

```bash
uv run streamlit run src/ui/streamlit_app.py
```

### 云端部署

支持部署到：
- Streamlit Cloud（免费）
- Railway
- Heroku
- 阿里云 / 腾讯云

部署时记得设置环境变量。

## 10. 安全建议

1. **不要提交 `.env` 文件**到 Git
2. **定期更换 API Key**
3. **限制 API Key 权限**（如果平台支持）
4. **监控 API 使用量**
5. **设置预算告警**

---

如有其他问题，请查看 README.md 或提交 Issue。
