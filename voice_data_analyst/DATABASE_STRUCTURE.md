# 📊 数据库结构说明

## 概述

项目现已包含两个数据表，支持更丰富的查询场景和更精准的数据分析。

## 数据表结构

### 1. sales 表（销售记录）

**文件位置：** `data/sales_data.csv`

**字段说明：**

| 字段名 | 数据类型 | 说明 | 示例 |
|--------|---------|------|------|
| sale_id | 整数 | 销售记录ID | 1, 2, 3... |
| date | 日期 | 交易日期 | 2024-01-01 |
| product_id | 字符串 | 产品ID | P001, P002, P003 |
| product_name | 字符串 | 产品名称 | Widget A, Widget B, Widget C |
| region | 字符串 | 销售区域 | 北方、南方、东方、西方 |
| quantity | 整数 | 销售数量 | 100, 50, 200... |
| amount | 浮点数 | 销售金额（元） | 5000.00, 2500.00... |
| customer_segment | 字符串 | 客户类型 | 企业客户、中小企业、个人消费者 |

**数据量：** 26条销售记录

**时间范围：** 2024年1月 - 3月

### 2. products 表（产品信息）

**文件位置：** `data/products.csv`

**字段说明：**

| 字段名 | 数据类型 | 说明 | 示例 |
|--------|---------|------|------|
| product_id | 字符串 | 产品ID | P001, P002, P003, P004, P005 |
| product_name | 字符串 | 产品名称 | Widget A, Widget B, Widget C, Widget D, Widget E |
| category | 字符串 | 产品类别 | 电子产品、家居用品、办公设备 |
| unit_price | 浮点数 | 单价（元） | 50.00, 40.00, 120.00... |
| stock_quantity | 整数 | 库存数量 | 500, 300, 800... |
| supplier | 字符串 | 供应商 | 供应商A, 供应商B, 供应商C, 供应商D |

**数据量：** 5个产品

## 关联关系

- sales.product_id = products.product_id
- 可以通过 product_id 或 product_name 进行表关联查询

## 查询示例

### 1. 查询特定日期的销售记录

```sql
SELECT product_name, quantity, amount
FROM sales
WHERE date = '2024-01-01';
```

### 2. 按产品统计总销售额

```sql
SELECT product_name, SUM(amount) AS total_sales, SUM(quantity) AS total_quantity
FROM sales
GROUP BY product_name
ORDER BY total_sales DESC;
```

### 3. 关联查询：获取产品详情和销售情况

```sql
SELECT
    s.product_name,
    p.category,
    p.unit_price,
    SUM(s.quantity) AS total_quantity,
    SUM(s.amount) AS total_amount
FROM sales s
JOIN products p ON s.product_id = p.product_id
GROUP BY s.product_id, s.product_name, p.category, p.unit_price;
```

### 4. 按客户类型分析销售

```sql
SELECT
    customer_segment,
    COUNT(*) AS transaction_count,
    SUM(amount) AS total_amount,
    AVG(amount) AS avg_amount
FROM sales
GROUP BY customer_segment;
```

### 5. 按地区统计销售

```sql
SELECT
    region,
    SUM(amount) AS total_sales,
    SUM(quantity) AS total_quantity
FROM sales
GROUP BY region
ORDER BY total_sales DESC;
```

### 6. 查询库存不足的产品

```sql
SELECT
    product_name,
    category,
    stock_quantity,
    supplier
FROM products
WHERE stock_quantity < 200
ORDER BY stock_quantity ASC;
```

## pandas 查询示例

### 1. 筛选特定日期

```python
df[df['date'] == '2024-01-01']
```

### 2. 按产品分组统计

```python
df.groupby('product_name')[['quantity', 'amount']].sum()
```

### 3. 按月份统计趋势

```python
df['month'] = pd.to_datetime(df['date']).dt.month
df.groupby('month')['amount'].sum()
```

### 4. 关联两个表

```python
import pandas as pd

sales_df = pd.read_csv('data/sales_data.csv')
products_df = pd.read_csv('data/products.csv')

merged = sales_df.merge(products_df, on='product_id', how='left')
```

## 支持的查询场景

✅ **销售查询**
- 特定日期的销售记录
- 特定产品的销售情况
- 特定地区的销售统计
- 特定客户类型的销售分析

✅ **产品查询**
- 产品库存信息
- 产品价格信息
- 产品类别分析
- 供应商管理

✅ **关联查询**
- 产品销售详情（包含库存、价格）
- 销售业绩分析（按产品、地区、客户类型）
- 库存预警（结合销售数据）

✅ **可视化**
- 销售趋势图（时间序列）
- 产品销售对比（柱状图）
- 地区销售分布（饼图）
- 客户类型占比（饼图）

## 测试查询

在浏览器中尝试以下问题：

1. "2024年01月01卖出了什么商品？"
2. "哪个产品的销售额最高？"
3. "各地区的销售情况如何？"
4. "Widget A 的库存有多少？"
5. "企业客户和个人消费者的购买差异？"

---

**提示：** 所有 SQL 查询只支持 SELECT 语句，不支持 INSERT、UPDATE、DELETE 等修改操作。
