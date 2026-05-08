# 🔧 表名修复说明

## ✅ 问题已解决

**原因：** 表名与文件名不一致
- 文件名：`sales_data.csv`
- 旧表名：`sales` ❌
- 新表名：`sales_data` ✅

---

## 📊 数据库表结构

### 1. sales_data 表（销售记录）

**文件：** `data/sales_data.csv`
**表名：** `sales_data` ✅

**字段：**
| 字段名 | 类型 | 说明 |
|--------|------|------|
| sale_id | 整数 | 销售记录ID |
| date | 日期 | 交易日期（YYYY-MM-DD）|
| product_id | 字符串 | 产品ID（P001-P003）|
| product_name | 字符串 | 产品名称（Widget A/B/C）|
| region | 字符串 | 销售区域 |
| quantity | 整数 | 销售数量 |
| amount | 浮点数 | 销售金额（元）|
| customer_segment | 字符串 | 客户类型 |

### 2. products 表（产品信息）

**文件：** `data/products.csv`
**表名：** `products` ✅

**字段：**
| 字段名 | 类型 | 说明 |
|--------|------|------|
| product_id | 字符串 | 产品ID |
| product_name | 字符串 | 产品名称 |
| category | 字符串 | 产品类别 |
| unit_price | 浮点数 | 单价 |
| stock_quantity | 整数 | 库存数量 |
| supplier | 字符串 | 供应商 |

---

## ✅ 正确的查询示例

### 查询销售数据
```sql
-- ✅ 正确
SELECT product_name, SUM(amount) AS total_sales
FROM sales_data
GROUP BY product_name
ORDER BY total_sales DESC
LIMIT 5;

-- ❌ 错误（旧表名）
SELECT product_name, SUM(amount)
FROM sales
GROUP BY product_name;
```

### 关联查询
```sql
-- ✅ 正确
SELECT s.product_name, p.category, SUM(s.amount) AS total
FROM sales_data s
JOIN products p ON s.product_id = p.product_id
GROUP BY s.product_name, p.category;

-- ❌ 错误（旧表名）
FROM sales s JOIN products p
```

---

## 🎯 现在可以正常使用

### 测试查询

在浏览器中输入：

1. **"显示销售额的前5名商品"**
   ```sql
   SELECT product_name, SUM(amount) AS total_sales
   FROM sales_data
   GROUP BY product_name
   ORDER BY total_sales DESC
   LIMIT 5;
   ```

2. **"2024年1月1日卖出了什么商品"**
   ```sql
   SELECT DISTINCT product_name
   FROM sales_data
   WHERE date = '2024-01-01';
   ```

3. **"各地区的销售情况"**
   ```sql
   SELECT region, COUNT(*) AS count, SUM(amount) AS total
   FROM sales_data
   GROUP BY region;
   ```

---

## 📝 已修改文件

- ✅ `src/agent/tools.py` - 表名改为 `sales_data`
- ✅ `src/agent/text_to_sql_agent.py` - 更新提示词

---

## 🚀 重启应用

**重要：** 必须重启应用才能生效！

```bash
# 1. 终端按 Ctrl+C 停止
# 2. 右键 app.py -> Run Python
# 3. 在浏览器中测试
```

---

**现在表名与文件名一致，查询应该可以正常工作了！** ✅
