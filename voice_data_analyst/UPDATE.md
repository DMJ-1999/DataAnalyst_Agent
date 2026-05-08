# 🎉 数据库更新：新增产品信息表

## ✅ 已完成的更新

### 1. 新增数据表

#### 📊 sales 表（销售记录）
- **26条记录**：2024年1-3月的销售数据
- **新增字段**：`sale_id`, `product_id`
- **包含字段**：销售ID、日期、产品ID、产品名称、地区、数量、金额、客户类型

#### 📦 products 表（产品信息）- 新增！
- **5个产品**：Widget A-E
- **包含字段**：产品ID、产品名称、类别、单价、库存、供应商
- **支持关联查询**：通过 product_id 关联销售数据

### 2. 更新内容

✅ **创建产品数据**
- `data/products.csv` - 产品信息表

✅ **更新销售数据**
- `data/sales_data.csv` - 添加 sale_id 和 product_id 字段

✅ **修改代码**
- `sql_handler.py` - 支持加载多表
- `tools.py` - 自动加载两个表
- `data_analyst_agent.py` - 更新系统提示，说明两个表的结构

✅ **创建文档**
- `DATABASE_STRUCTURE.md` - 完整的数据库结构说明

## 🎯 现在可以执行的查询

### 单表查询

**查询销售记录：**
```sql
SELECT * FROM sales WHERE date = '2024-01-01';
```

**查询产品信息：**
```sql
SELECT * FROM products WHERE stock_quantity < 200;
```

### 关联查询

**销售详情（含产品信息）：**
```sql
SELECT
    s.product_name,
    p.category,
    p.unit_price,
    s.quantity,
    s.amount
FROM sales s
JOIN products p ON s.product_id = p.product_id
WHERE s.date = '2024-01-01';
```

## 💬 测试问题

在浏览器中尝试：

1. ✅ "2024年01月01卖出了什么商品？"
   - 查询：`SELECT product_name FROM sales WHERE date = '2024-01-01'`

2. ✅ "哪个产品的库存最少？"
   - 查询：`SELECT product_name, stock_quantity FROM products ORDER BY stock_quantity ASC LIMIT 1`

3. ✅ "Widget A 的单价是多少？"
   - 查询：`SELECT product_name, unit_price FROM products WHERE product_name = 'Widget A'`

4. ✅ "按产品类别统计销售额"
   - 需要关联查询：JOIN sales 和 products

## 📋 数据示例

### sales 表（部分数据）
```
sale_id | date       | product_id | product_name | region | quantity | amount  | customer_segment
1       | 2024-01-01 | P001       | Widget A     | 北方   | 100      | 5000.00 | 企业客户
2       | 2024-01-02 | P002       | Widget B     | 南方   | 50       | 2500.00 | 中小企业
```

### products 表（完整数据）
```
product_id | product_name | category   | unit_price | stock_quantity | supplier
P001       | Widget A     | 电子产品   | 50.00      | 500            | 供应商A
P002       | Widget B     | 电子产品   | 50.00      | 300            | 供应商B
P003       | Widget C     | 家居用品   | 40.00      | 800            | 供应商C
P004       | Widget D     | 办公设备   | 120.00     | 150            | 供应商A
P005       | Widget E     | 电子产品   | 80.00      | 400            | 供应商D
```

## 🚀 重启应用

**重要：** 需要重启应用才能加载新数据表！

1. 在终端按 `Ctrl+C` 停止应用
2. 右键点击 `app.py` -> Run Python
3. 在浏览器中测试新的查询

## 📚 相关文档

- [DATABASE_STRUCTURE.md](DATABASE_STRUCTURE.md) - 完整的数据库结构说明
- [QWEN_GUIDE.md](QWEN_GUIDE.md) - 通义千问配置指南

---

**现在重启应用，就可以使用两个表进行精准查询了！** 🎊
