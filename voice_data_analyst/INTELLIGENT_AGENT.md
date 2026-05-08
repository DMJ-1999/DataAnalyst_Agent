# 🤖 智能自然语言转SQL系统

## ✨ 新功能

项目现已升级为**真正的智能自然语言转SQL系统**！

不再需要固定的查询模板，系统可以：
- ✅ 自动理解自然语言问题
- ✅ 智能生成SQL查询语句
- ✅ 自动执行查询
- ✅ 智能分析和解释结果
- ✅ SQL错误自动修复

---

## 🎯 工作流程

```
用户问题
    ↓
理解意图（LLM）
    ↓
生成SQL查询
    ↓
执行SQL
    ↓
分析结果（LLM）
    ↓
自然语言回复
```

---

## 💬 支持的查询类型

### 1. 销售查询

**问：** "显示销售额的前五名商品"
```sql
SELECT product_name, SUM(amount) AS total_sales
FROM sales
GROUP BY product_name
ORDER BY total_sales DESC
LIMIT 5
```

**问：** "2024年1月1日卖出了什么商品"
```sql
SELECT DISTINCT product_name
FROM sales
WHERE date = '2024-01-01'
```

**问：** "各地区的销售情况如何"
```sql
SELECT region, COUNT(*) AS count, SUM(amount) AS total
FROM sales
GROUP BY region
```

### 2. 产品查询

**问：** "哪个产品的库存最少"
```sql
SELECT product_name, stock_quantity
FROM products
ORDER BY stock_quantity ASC
LIMIT 1
```

**问：** "电子产品的平均单价是多少"
```sql
SELECT AVG(unit_price)
FROM products
WHERE category = '电子产品'
```

### 3. 关联查询

**问：** "电子产品的总销售额是多少"
```sql
SELECT SUM(s.amount)
FROM sales s
JOIN products p ON s.product_id = p.product_id
WHERE p.category = '电子产品'
```

**问：** "库存不足的产品的销售情况"
```sql
SELECT s.product_name, p.stock_quantity, SUM(s.amount) AS total_sales
FROM sales s
JOIN products p ON s.product_id = p.product_id
WHERE p.stock_quantity < 200
GROUP BY s.product_id, s.product_name, p.stock_quantity
```

### 4. 统计分析

**问：** "按客户类型统计销售"
```sql
SELECT customer_segment, COUNT(*) AS count, SUM(amount) AS total
FROM sales
GROUP BY customer_segment
```

**问：** "月度销售趋势"
```sql
SELECT substr(date, 1, 7) AS month, SUM(amount) AS total
FROM sales
GROUP BY month
ORDER BY month
```

---

## 🔧 技术实现

### 核心组件

#### 1. SQL生成器
```python
def _generate_sql(self, question: str) -> str:
    """使用LLM将自然语言转换为SQL"""
    prompt = SQL_GENERATION_PROMPT.format(question=question)
    response = self.llm.invoke(prompt)
    return response.content.strip()
```

#### 2. 智能执行器
```python
def invoke(self, inputs: dict) -> dict:
    # 1. 理解问题
    # 2. 生成SQL
    # 3. 执行查询
    # 4. 如果失败，尝试修复SQL
    # 5. 分析结果
    # 6. 生成自然语言回复
```

#### 3. 错误修复器
```python
# SQL执行失败时，让LLM分析错误并修复
fix_prompt = f"""SQL查询执行失败。
错误信息：{error}
原SQL：{sql}

请分析错误原因并返回修正后的SQL语句。"""
```

---

## 📊 数据库结构

### sales 表（销售记录）
- `sale_id` - 销售ID
- `date` - 日期（YYYY-MM-DD）
- `product_id` - 产品ID
- `product_name` - 产品名称
- `region` - 地区
- `quantity` - 数量
- `amount` - 金额
- `customer_segment` - 客户类型

### products 表（产品信息）
- `product_id` - 产品ID
- `product_name` - 产品名称
- `category` - 类别
- `unit_price` - 单价
- `stock_quantity` - 库存
- `supplier` - 供应商

---

## 🚀 使用示例

### 启动应用
```bash
右键点击 app.py -> Run Python
```

### 在浏览器中提问

**示例 1：**
```
用户: 显示销售额的前五名商品
```

**Agent 的处理过程：**
1. 识别为销售查询问题 ✓
2. 生成SQL：`SELECT product_name, SUM(amount)...` ✓
3. 执行查询 ✓
4. 分析结果：Widget C 以 39,600元 排名第一
5. 生成回复：详细列出前五名商品的销售额

**示例 2：**
```
用户: 2024年1月卖得最好的产品是什么
```

**Agent 的处理过程：**
1. 理解时间范围：2024年1月
2. 生成SQL：`...WHERE date LIKE '2024-01%'...`
3. 执行查询
4. 分析结果
5. 回复：Widget A 在1月的销售额最高

---

## 💡 高级特性

### 1. 自动错误修复
```
SQL错误 → LLM分析 → 修正SQL → 重新执行
```

### 2. 智能结果分析
- 自动提取关键数据
- 计算占比、增长率等
- 提供业务洞察

### 3. 多表关联
- 自动识别需要关联的表
- 正确使用 JOIN 语句
- 处理关联查询结果

---

## 📈 性能优化

### SQL生成优化
- 清晰的提示词模板
- 明确的字段说明
- 丰富的示例

### 执行优化
- 线程安全的数据库连接
- 自动超时处理
- 错误重试机制

---

## 🔍 调试信息

Agent 在执行过程中会输出详细的调试信息：

```
============================================================
用户问题: 显示销售额的前五名商品
============================================================

正在生成SQL查询...
生成的SQL:
SELECT product_name, SUM(amount) AS total_sales
FROM sales GROUP BY product_name ORDER BY total_sales DESC LIMIT 5

正在执行SQL查询...
查询结果:
product_name  total_sales
Widget C      39600.0
Widget A      38750.0
Widget B      18250.0

正在分析结果...
```

---

## 📚 相关文档

- [DATABASE_STRUCTURE.md](DATABASE_STRUCTURE.md) - 数据库结构详解
- [QWEN_GUIDE.md](QWEN_GUIDE.md) - 通义千问配置
- [UPDATE.md](UPDATE.md) - 数据库更新说明

---

**现在，您可以用任何自然语言提问，系统都会智能地生成并执行相应的SQL查询！** 🎉
