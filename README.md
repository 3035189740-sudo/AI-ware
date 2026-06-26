# Smart Warehouse AI Agent

Smart Warehouse AI Agent 是一个面向仓储场景的 AI Agent 后端项目，基于 FastAPI 实现库存问答、补货建议、知识库问答和日报接口。当前版本是可本地运行的 V1：默认使用 SQLite 持久化样例库存、出入库流水和采购单，使用轻量关键词 RAG，保留了后续接入 MySQL、Redis、Milvus、LangGraph 和大模型的边界。

## 已实现功能

- 智能问答：`POST /api/chat`
- 库存查询：`GET /api/inventory`、`GET /api/inventory/{product_id}`
- 库存预警：`GET /api/inventory/warnings`
- 库存操作：`POST /api/inventory/inbound`、`POST /api/inventory/outbound`、`POST /api/inventory/adjust`
- 补货建议：`POST /api/purchase/recommend`
- 采购单创建：`POST /api/purchase/orders`
- 知识库上传：`POST /api/rag/upload`
- 知识库问答：`POST /api/rag/chat`
- 日报生成：`GET /api/report/daily`
- Web 控制台：`GET /`

## 项目结构

```text
app/
  api/          FastAPI 路由
  agents/       Inventory/Purchase/Knowledge/Report Agent
  core/         配置
  db/           SQLAlchemy 数据库连接和初始化
  graph/        工作流入口，后续可替换为 LangGraph
  models/       领域实体、ORM 模型和 Pydantic 模型
  rag/          RAG 检索入口
  services/     仓储数据服务和知识库服务
  tools/        Agent 工具调用层
data/           示例知识库
tests/          API 测试
```

## 本地启动

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

首次启动会自动创建 `data/warehouse.db` 并写入演示数据。

访问：

- API 首页：http://localhost:8000
- Swagger 文档：http://localhost:8000/docs

Web 控制台支持库存看板、库存操作、智能问答、补货建议和知识库问答。

如果只想运行当前 V1 的轻量依赖，可以先安装：

```powershell
.\.venv\Scripts\python.exe -m pip install fastapi uvicorn pytest python-multipart httpx
```

## 示例请求

```powershell
curl -X POST http://localhost:8000/api/chat `
  -H "Content-Type: application/json" `
  -d "{\"message\":\"A商品库存还有多少？\"}"
```

```powershell
curl -X POST http://localhost:8000/api/purchase/recommend `
  -H "Content-Type: application/json" `
  -d "{\"product_id\":2}"
```

```powershell
curl -X POST http://localhost:8000/api/inventory/inbound `
  -H "Content-Type: application/json" `
  -d "{\"product_id\":1,\"count\":10,\"note\":\"到货入库\"}"
```

```powershell
curl -X POST http://localhost:8000/api/rag/chat `
  -H "Content-Type: application/json" `
  -d "{\"question\":\"危险品应该如何存放？\"}"
```

## 测试

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Docker

```powershell
docker compose up --build
```

Compose 文件包含 backend、MySQL、Redis、Milvus 和 MinIO。当前 V1 后端使用 SQLAlchemy 仓储，默认 SQLite 即可启动；后续可以把 `KnowledgeBase` 替换为 Milvus 向量检索。

## 数据库配置

默认配置：

```env
DATABASE_URL=sqlite:///./data/warehouse.db
```

切换到 MySQL 时可改为：

```env
DATABASE_URL=mysql+pymysql://root:123456@mysql:3306/warehouse
```

应用启动时会自动建表和初始化演示数据。生产环境建议引入 Alembic 管理迁移。

## 后续路线

- 引入 Alembic 管理数据库迁移
- 使用 LangGraph 编排真实多 Agent 工作流
- 使用 bge-large-zh 或 OpenAI Embeddings 接入 Milvus
- 接入真实 LLM 做意图识别、工具调用和答案生成
- 增加 JWT、RBAC、API 限流和审计日志
