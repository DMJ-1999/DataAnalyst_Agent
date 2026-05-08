# 通义千问（Qwen）配置指南

## 🎯 项目已切换到通义千问

您的语音数据分析师现已支持使用阿里云通义千问（Qwen）模型！

## 📋 快速配置步骤

### 第 1 步：获取 DashScope API Key

1. **访问阿里云控制台**
   - 打开：https://dashscope.console.aliyun.com/apiKey
   - 如果未登录，使用阿里云账号登录

2. **创建 API Key**
   - 点击"创建 API Key"
   - 复制生成的 API Key（格式类似：`sk-xxxxxxxxxxxxxx`）

3. **新用户福利**
   - 新用户通常有免费额度
   - 通义千问价格实惠，适合长期使用

### 第 2 步：配置 .env 文件

打开项目中的 `.env` 文件，填入您的 API Key：

```bash
# 通义千问（Qwen）API 配置
DASHSCOPE_API_KEY=sk-your-api-key-here

# 模型配置
MODEL_NAME=qwen-plus
```

### 第 3 步：重启应用

1. 在终端按 `Ctrl+C` 停止应用
2. 再次右键运行 `app.py`

## 🤖 支持的 Qwen 模型

| 模型名称 | 特点 | 价格 | 推荐场景 |
|---------|------|------|---------|
| `qwen-turbo` | 速度最快，成本低 | ⭐⭐⭐⭐⭐ | 简单查询、快速响应 |
| `qwen-plus` | 平衡性能与成本 | ⭐⭐⭐⭐ | 数据分析（推荐）⭐ |
| `qwen-max` | 能力最强 | ⭐⭐⭐ | 复杂推理、深度分析 |
| `qwen-max-longcontext` | 超长上下文 | ⭐⭐ | 大量数据处理 |

## 💡 为什么选择通义千问？

### ✅ 优势：

1. **中文优化**：专门优化中文理解和生成
2. **价格实惠**：比 OpenAI 便宜很多
3. **稳定可靠**：阿里云提供技术支持
4. **免费额度**：新用户有免费试用额度
5. **兼容性好**：完全兼容 OpenAI API 格式

### 📊 价格对比（每百万 token）：

- **Qwen-Plus**: ¥0.4（输入）+ ¥2.0（输出）≈ $0.004
- **GPT-4**: $10.00（输入）+ $30.00（输出）
- **GLM-4**: ¥100（输入）+ ¥100（输出）

**通义千问是最经济实惠的选择！**

## 🔧 技术细节

### API 端点：

```
Base URL: https://dashscope.aliyuncs.com/compatible-mode/v1
```

### 调用方式：

项目使用 LangChain 的 `ChatOpenAI` 类，兼容 OpenAI API 格式：

```python
llm = ChatOpenAI(
    model="qwen-plus",
    api_key="sk-your-key",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)
```

## 📝 常见问题

### Q: API Key 在哪里？
A: https://dashscope.console.aliyun.com/apiKey

### Q: 如何查看使用量？
A: 在阿里云控制台的"费用中心"查看

### Q: 有免费额度吗？
A: 新用户通常有免费试用额度，具体以阿里云官方为准

### Q: 支持 Agent 功能吗？
A: 完全支持！通义千问具备优秀的工具调用和推理能力

### Q: 速度如何？
A: `qwen-turbo` 速度最快，`qwen-plus` 平衡性能和成本

## 🎉 开始使用

1. ✅ 获取 DashScope API Key
2. ✅ 配置到 `.env` 文件
3. ✅ 重启应用
4. ✅ 开始提问！

---

**推荐模型：** `qwen-plus` - 性价比最高，适合数据分析场景
