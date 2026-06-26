# Smart Warehouse AI Agent 系统设计文档

# 1. 系统概述

Smart Warehouse AI Agent 是一个基于大语言模型、多Agent协同和RAG技术构建的智能仓储管理系统。

系统目标：

* 提高仓储效率
* 降低库存成本
* 实现智能决策
* 提供自然语言交互

---

# 2. 系统架构

系统采用分层架构：

```text
Presentation Layer
        ↓
Application Layer
        ↓
AI Agent Layer
        ↓
Tool Layer
        ↓
Data Layer
```

---

# 3. 模块设计

## 3.1 用户层

* Web系统
* 移动端
* 管理后台

---

## 3.2 Agent层

### Inventory Agent

职责：

* 查询库存
* 安全库存预警

### Purchase Agent

职责：

* 自动补货
* 采购建议

### Knowledge Agent

职责：

* RAG知识问答

### Report Agent

职责：

* 报表生成

---

# 4. RAG模块

流程：

文档上传
→ 文本切分
→ Embedding
→ Milvus
→ 检索
→ LLM生成

Chunk Size：500

Overlap：100

Embedding Model：

* bge-large-zh
* text-embedding-3-large

---

# 5. 数据库设计

inventory

| 字段           | 类型      |
| ------------ | ------- |
| id           | int     |
| product_name | varchar |
| quantity     | int     |
| safe_stock   | int     |

orders

| 字段         | 类型      |
| ---------- | ------- |
| order_id   | varchar |
| product_id | int     |
| count      | int     |

---

# 6. 接口设计

GET /inventory

POST /purchase

POST /chat

GET /report

---

# 7. 安全设计

* JWT认证
* RBAC权限控制
* API限流
* 日志审计

---

# 8. 部署方案

* Docker
* Nginx
* FastAPI
* MySQL
* Redis
* Milvus
