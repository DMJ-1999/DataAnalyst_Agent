# 🎯 项目已切换到通义千问（Qwen）

## ⚡ 快速开始（3 步）

### 第 1 步：获取 API Key（2分钟）

1. 打开：https://dashscope.console.aliyun.com/apiKey
2. 登录阿里云账号
3. 点击"创建 API Key"
4. 复制您的 API Key

**新用户福利：** 阿里云通常提供免费试用额度！

### 第 2 步：配置 API Key（30秒）

打开项目根目录下的 `.env` 文件，粘贴您的 API Key：

```bash
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxxx
```

### 第 3 步：运行应用（10秒）

**方式 1：右键运行（推荐）**
1. 右键点击 `app.py`
2. 选择 "Run Python"
3. 浏览器自动打开

**方式 2：命令行**
```bash
python app.py
```

## 🎨 可用模型

在 `.env` 文件中修改 `MODEL_NAME`：

- `qwen-turbo` - 最快最便宜 ⚡
- `qwen-plus` - 推荐，平衡性能与成本 ⭐⭐⭐⭐⭐
- `qwen-max` - 最强能力 🧠

## 📊 价格优势

通义千问比其他模型便宜 **100-1000 倍**：

- Qwen-Plus: ¥0.4/百万 token
- GPT-4: $30/百万 token
- 完全相同的 API 格式，只需换 Key！

## ✅ 修改总结

已完成以下修改：

1. ✅ `.env` - 改为 `DASHSCOPE_API_KEY`
2. ✅ `data_analyst_agent.py` - 使用通义千问 API
3. ✅ `streamlit_app.py` - 更新错误提示
4. ✅ 创建配置指南 `QWEN_GUIDE.md`

## 🔧 测试

在浏览器中输入：

- "按产品显示总销售额"
- "哪个产品销售额最高？"
- "创建各地区销售额的柱状图"

## 📖 详细文档

查看 [QWEN_GUIDE.md](QWEN_GUIDE.md) 了解更多细节。

---

**现在就获取 API Key 并开始使用吧！** 🚀
