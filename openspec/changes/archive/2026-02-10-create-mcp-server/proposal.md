## 为什么

TradeCat 目前提供 REST API 供前端访问，但 LLM Agent 需要更结构化、上下文感知的接口来获取市场数据。现有 API 需要 Agent 进行多次调用、手动聚合数据，且缺乏实时流式推送能力。

MCP (Model Context Protocol) 是 Anthropic 推出的开放协议，专为 LLM 应用设计，提供标准化的工具调用和资源访问机制。通过为 TradeCat 构建 MCP Server，Agent 可以：
- 使用自然语言描述需求（如"获取 BTC 近 90 天日线数据"）
- 单次调用获取聚合后的完整数据
- 订阅实时数据流（价格、指标更新）
- 获得结构化的分析建议

## 变更内容

### 新增组件

1. **MCP Server Core (Node.js/FastAPI)**
   - 独立服务部署在 TradeCat 同一服务器
   - 端口：3001（与 TradeCat API 8088 区分）
   - 支持 MCP 2024-11-05 协议版本

2. **传输层实现**
   - **HTTP POST**: `/mcp/v1/messages` - 接收 Agent 请求
   - **SSE**: `/mcp/v1/sse` - 服务器推送事件（分钟级指标更新）
   - **WebSocket**: `/mcp/v1/ws` - 实时数据流（秒级价格）

3. **核心 Tools (第一阶段 MVP)**
   - `get_kline_data`: 获取指定时间范围的 K 线数据
   - `get_technical_indicators`: 获取技术指标（MACD/KDJ/RSI/布林带等）
   - `get_market_overview`: 获取市场概览（多币种价格/涨跌）

4. **认证与权限**
   - API Key 认证（从 HTTP Header 读取）
   - 速率限制：默认 100 req/s
   - 数据权限：支持所有币种（BTC/ETH/BNB/SOL）

### 与 TradeCat 集成

- **上游数据源**: 调用 TradeCat API (localhost:8088)
- **下游消费**: Agent 通过 MCP 协议访问
- **缓存层**: Redis（可选，用于热点数据）

## 功能 (Capabilities)

### 新增功能

- `mcp-server-core`: MCP Server 核心框架和协议处理
- `mcp-transport-sse`: SSE 传输层实现，支持分钟级数据推送
- `mcp-transport-ws`: WebSocket 传输层实现，支持秒级实时流
- `mcp-tool-kline`: K线数据查询 Tool，支持多周期、时间范围聚合
- `mcp-tool-indicators`: 技术指标查询 Tool，支持 38 个指标
- `mcp-tool-market`: 市场概览 Tool，多币种数据聚合
- `mcp-auth`: API Key 认证和速率限制
- `mcp-streaming`: 实时数据流管理（订阅/取消/推送）

### 修改功能

无（此为新增服务，不影响现有 TradeCat 组件）

## 影响

### 系统架构
- 新增独立服务 `mcp-server/`，与现有微服务并行部署
- 复用 TradeCat API (port 8088) 作为数据源
- 可选引入 Redis 缓存（非必需）

### 部署影响
- 服务器端口占用：3001 (MCP HTTP), 3002 (MCP WebSocket)
- 配置文件：`config/.env` 新增 MCP 相关配置
- 启动脚本：`scripts/start.sh` 新增 mcp-server 选项

### 依赖影响
- Node.js 18+ 或 Python 3.10+
- 依赖包：`@modelcontextprotocol/sdk`, `sse-starlette` 等
- 与现有 Python 服务无冲突

### 数据流
```
Agent → MCP Server (3001) → TradeCat API (8088) → PostgreSQL/TimescaleDB
     ↳ WebSocket (3002)    ↳ WebSocket (聚合后)
```

### 向后兼容
- 100% 向后兼容，现有前端和 API 不受影响
- MCP Server 为可选组件，不启用不影响核心功能
