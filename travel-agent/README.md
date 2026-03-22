# Multi-Agent Travel Assistant

在现有多智能体旅行助手基础上继续增强，保留主链路：

`Frontend / API / CLI -> Orchestrator -> Skill Router -> Agents -> RAG -> Tools -> Reflection -> Final Plan`

本次迭代新增两大能力：

1. Vue 3 + Vite + Element Plus 前端，正式对接 FastAPI
2. 知识缺口检测 + 外部补全 + 临时缓存 + 选择性入长期知识库

## 后端能力概览

- `TravelOrchestrator` 负责任务编排
- `SkillRouter` 负责任务级技能选择
- `DestinationKnowledgeAgent` 现在支持：
  - 优先本地 RAG
  - 缺口检测
  - 命中短期缓存
  - 外部补全
  - 选择性写入长期知识库
- `PlanPresenter` 输出前端友好的结构化数据
- FastAPI 提供 `/api/plan`、`/api/health`、`/api/knowledge/*`

## 前端能力概览

- Vue 3 + Vite + Element Plus
- 输入旅行需求，调用后端 API
- 展示摘要、行程卡片、预算、工具摘要、Reflection
- 默认折叠原始 JSON 调试区

## 目录结构

```text
travel-agent/
├── app/
│   ├── api/
│   ├── agents/
│   ├── knowledge/
│   ├── presenters/
│   ├── rag/
│   ├── skills/
│   ├── tools/
│   ├── config.py
│   ├── graph.py
│   ├── orchestrator.py
│   └── state.py
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── .env.example
│   └── src/
├── demo/
│   └── cli_demo.py
├── .env.example
├── requirements.txt
└── README.md
```

## API 与 provider 选型

### 天气

- Provider: `OpenWeather`
- 用途: 天气摘要、温度范围、降雨概率、是否适合户外

### 地图与 POI

- Provider: `Geoapify`
- 用途: 地理编码、路线规划、POI 搜索
- 说明: 当前对国际目的地更通用，未来可切换高德或 Google Maps

### 汇率

- Provider: `ExchangeRate-API`
- 用途: 汇率换算

### 外部知识补全

- Provider: `SerpApi + Geoapify`
- 用途:
  - SerpApi 用于搜索公开旅游摘要
  - Geoapify POI 结果用于补足景点、主题玩法、区域线索

## 知识增强机制

当前目的地知识流程如下：

1. 本地 RAG 优先检索
2. `KnowledgeGapDetector` 判断是否存在知识缺口
3. 若缺口存在：
   - 先查 `KnowledgeCache`
   - 缓存不足时调用 `ExternalEnrichmentService`
4. 外部结果先写入短期缓存
5. 通过 `KnowledgeUpsertService` 决定是否写入长期知识库
6. 若写入长期知识库，则自动重建本地向量索引

### 三层知识划分

- Long-term Knowledge Base
  - 城市介绍、玩法建议、区域特征、稳定主题推荐
- Enrichment Cache
  - 近期查询得到的主题摘要、POI 摘要、补全信息
- Realtime Data
  - 天气、实时路线、价格，不写入长期知识库

## 环境变量配置

复制模板：

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

需要重点配置：

- `LLM_API_KEY`
- `LLM_MODEL_ID`
- `LLM_BASE_URL`
- `WEATHER_API_KEY`
- `MAP_API_KEY`
- `POI_API_KEY`
- `CURRENCY_API_KEY`
- `SERPAPI_API_KEY`

前端也需要独立环境变量：

```bash
cd frontend
cp .env.example .env
```

其中：

- `VITE_API_BASE_URL=http://127.0.0.1:8000`

## 安装依赖

### 后端

```bash
pip install -r requirements.txt
```

### 前端

```bash
cd frontend
npm install
```

## 构建本地知识索引

```bash
python -m app.rag.ingest
```

## 启动后端 API

```bash
uvicorn app.api.main:app --reload
```

接口：

- `GET /api/health`
- `POST /api/plan`
- `POST /api/knowledge/refresh`
- `GET /api/knowledge/status?destination=东京`

### `POST /api/plan` 请求示例

```json
{
  "user_query": "我想 6 月去东京玩 5 天，预算 8000，喜欢动漫和美食，不想太赶，帮我做一个计划",
  "include_debug": true
}
```

## 启动前端

```bash
cd frontend
npm run dev
```

默认访问：

- `http://localhost:5173`

## 启动 CLI

```bash
python demo/cli_demo.py --request "我想 6 月去东京玩 5 天，预算 8000，喜欢动漫和美食，不想太赶，帮我做一个计划"
```

如果想看 presenter 原始输出：

```bash
python demo/cli_demo.py --raw
```

## 测试知识补全流程

1. 使用一个本地知识库没有覆盖好的目的地，例如：

```bash
curl -X POST http://127.0.0.1:8000/api/plan \
  -H "Content-Type: application/json" \
  -d "{\"user_query\": \"我想去横滨玩 3 天，喜欢港口夜景和亲子活动，帮我做一个计划\"}"
```

2. 查看返回中的：

- `summary.knowledge_gap`
- `summary.knowledge_enrichment`
- `knowledge_panel.source_breakdown`
- `system_warnings`

3. 若想主动刷新某个城市知识：

```bash
curl -X POST http://127.0.0.1:8000/api/knowledge/refresh \
  -H "Content-Type: application/json" \
  -d "{\"destination\": \"横滨\", \"dimensions\": [\"亲子\", \"夜景\", \"美食\"], \"user_query\": \"横滨旅行攻略\"}"
```

## 错误处理策略

- 输入为空：API 返回 400，前端展示表单错误
- 外部 API 缺 key：系统 warning + fallback，不会整体崩溃
- 外部 API 超时：保留已有本地结果，并给出 warning
- 知识补全失败：不会阻断主链路，只减少知识丰富度

## 后续建议

- 对知识缓存接入 Redis / SQLite
- 对外部补全内容增加人工审核标记
- 将 CLI、API、前端的阶段状态流式化
