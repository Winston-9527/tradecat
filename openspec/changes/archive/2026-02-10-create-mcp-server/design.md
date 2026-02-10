## 上下文

### 当前架构

TradeCat 现有架构为微服务设计：
- **data-service**: 数据采集（Binance WebSocket → PostgreSQL/TimescaleDB）
- **trading-service**: 指标计算（38 个技术指标写入 SQLite）
- **api-service**: REST API 网关（FastAPI，port 8088）
- **PostgreSQL**: 时序数据存储（candles_1m，1200万+条记录）
- **SQLite**: 指标数据（market_data.db，38张表）

### MCP 协议背景

MCP (Model Context Protocol) 是 Anthropic 于 2024 年推出的开放协议，用于标准化 LLM 应用与外部工具的交互。核心概念：

- **Tools**: 可调用函数，Agent 通过自然语言触发
- **Resources**: 可订阅的数据源，支持实时推送
- **Transports**: 通信层（STDIO、SSE、WebSocket、HTTP）
- **Prompts**: 预定义提示模板

本设计使用 **SSE + WebSocket** 混合传输，满足实时性需求。

## 目标 / 非目标

**目标：**
1. 实现 MCP Server 与 TradeCat API 集成
2. 提供 3 个核心 Tools（K线查询、指标查询、市场概览）
3. 支持 SSE 传输（分钟级推送）和 WebSocket（秒级实时）
4. API Key 认证和速率限制
5. 与 TradeCat 同服务器部署

**非目标（第一阶段）：**
- ❌ 复杂的 Prompts 模板（仅使用 Tools）
- ❌ 持久化订阅状态（Redis 可选）
- ❌ 多租户隔离（后续迭代）
- ❌ GraphQL 或 gRPC 接口

## 决策

### 1. 技术栈：Node.js vs Python

**选择：Node.js + TypeScript**

**理由：**
- MCP 官方 SDK (`@modelcontextprotocol/sdk`) 对 Node.js 支持最成熟
- Agent Market 生态（如 Vercel AI SDK）主要使用 Node.js
- 更好的 TypeScript 类型推导和 IDE 支持
- 非阻塞 I/O 适合高并发场景

**替代方案（Python）：**
- 优点：与 TradeCat 现有技术栈一致
- 缺点：MCP SDK 较新，社区支持不足
- 结论：Node.js 更适合快速迭代

### 2. 传输层：SSE + WebSocket 混合

**决策：双通道架构**

```
HTTP POST /mcp/v1/messages    → 初始握手、工具调用
SSE GET   /mcp/v1/sse         → 服务器推送（分钟级）
WS        /mcp/v1/ws          → WebSocket（秒级实时）
```

**理由：**
- SSE 适合单向推送（指标更新、K线收盘）
- WebSocket 适合高频双向通信（tick 级价格）
- 两者互补，满足不同 Agent 需求

### 3. 数据源：直接访问 vs API 代理

**选择：通过 TradeCat API (port 8088) 代理**

**理由：**
- 复用现有业务逻辑（数据聚合、格式转换）
- 避免直接操作数据库带来的维护成本
- 保持数据一致性（TradeCat API 为唯一数据出口）

**权衡：**
- 额外一跳网络请求（localhost，延迟 <1ms）
- 需要处理 TradeCat API 的限流

### 4. 认证方式：API Key vs JWT

**选择：API Key（HTTP Header: `X-API-Key`）**

**理由：**
- 实现简单，无 Token 过期问题
- 适合服务器到服务器的场景
- 易于在 Agent Market 平台配置

**备选 JWT：**
- 适用场景：需要细粒度权限控制、短期 Token
- 暂不采用：增加复杂度，无明确需求

## 风险 / 权衡

**[性能] MCP Server 成为单点瓶颈**
→ 缓解措施：
- 水平扩展：无状态设计，支持多实例
- 连接池：复用与 TradeCat API 的 HTTP 连接
- 可选 Redis 缓存热点数据（BTC/ETH 最新指标）

**[稳定性] TradeCat API 故障影响 MCP**
→ 缓解措施：
- 健康检查：定期探测 TradeCat API，故障时返回 503
- 降级策略：返回缓存数据 + 警告信息
- 超时控制：API 调用设置 5 秒超时

**[安全] API Key 泄露风险**
→ 缓解措施：
- HTTPS 强制（生产环境）
- API Key 定期轮换
- 速率限制：按 Key 限流（100 req/s）
- IP 白名单（可选）

**[复杂度] 双传输层增加维护成本**
→ 缓解措施：
- 抽象传输层：统一接口，底层实现隔离
- 完善的日志和监控
- 先实现 SSE，稳定后添加 WebSocket

## 迁移计划

### 部署步骤

1. **准备环境**
   ```bash
   # 服务器上安装 Node.js 18+
   curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
   sudo apt-get install -y nodejs
   
   # 安装 PM2（进程管理）
   npm install -g pm2
   ```

2. **部署 MCP Server**
   ```bash
   cd /home/siyuan/tradecat
   mkdir -p mcp-server
   # 复制代码、安装依赖
   cd mcp-server && npm install
   ```

3. **配置**
   ```bash
   # 编辑 config/.env
   MCP_PORT=3001
   MCP_WS_PORT=3002
   MCP_API_KEY=tk_live_xxx
   TRADECAT_API_URL=http://localhost:8088
   ```

4. **启动**
   ```bash
   pm2 start src/index.js --name tradecat-mcp
   pm2 save
   pm2 startup
   ```

5. **验证**
   ```bash
   curl http://localhost:3001/mcp/v1/health
   # 返回: {"status": "ok", "version": "1.0.0"}
   ```

### 回滚策略

```bash
# 紧急回滚
pm2 stop tradecat-mcp
pm2 delete tradecat-mcp

# 或切换到旧版本
cd mcp-server
git checkout v0.9.0
pm2 restart tradecat-mcp
```

## 数据流详细设计

```
┌────────────────────────────────────────────────────────────────┐
│                         Agent (Client)                          │
└──────────────┬─────────────────────────────────┬───────────────┘
               │                                 │
     ┌─────────▼──────────┐           ┌─────────▼──────────┐
     │  HTTP POST         │           │  WebSocket         │
     │  /mcp/v1/messages  │           │  /mcp/v1/ws        │
     │                    │           │                    │
     │  1. Initialize     │           │  2. Subscribe      │
     │  2. tools/list     │           │     price.tick     │
     │  3. tools/call     │           │                    │
     └─────────┬──────────┘           └─────────┬──────────┘
               │                                 │
┌──────────────┼─────────────────────────────────┼──────────────┐
│              │         MCP Server              │               │
│  ┌───────────▼─────────────────────────────────▼───────────┐  │
│  │              Transport Manager                           │  │
│  │  ┌────────────────┐  ┌────────────────┐  ┌──────────┐  │  │
│  │  │ HTTP Handler   │  │ SSE Handler    │  │ WS Handler│  │  │
│  │  └───────┬────────┘  └───────┬────────┘  └────┬─────┘  │  │
│  └──────────┼───────────────────┼────────────────┼────────┘  │
│             │                   │                │             │
│  ┌──────────▼───────────────────▼────────────────▼──────────┐  │
│  │              Protocol Handler (MCP SDK)                   │  │
│  │  ┌─────────────────────────────────────────────────────┐  │  │
│  │  │ tools/list → 返回可用 Tools                         │  │  │
│  │  │ tools/call → 路由到业务逻辑                         │  │  │
│  │  │ resources/subscribe → 管理订阅                      │  │  │
│  │  └─────────────────────────────────────────────────────┘  │  │
│  └──────────┬───────────────────────────────────────────────┘  │
│             │                                                   │
│  ┌──────────▼───────────────────────────────────────────────┐  │
│  │              Business Logic Layer                          │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │  │
│  │  │ Kline Tool   │  │ Indicator    │  │ Market       │   │  │
│  │  │ - 聚合查询   │  │   Tool       │  │ Overview     │   │  │
│  │  │ - 周期转换   │  │ - 38 指标    │  │ - 多币种     │   │  │
│  │  │ - 时间范围   │  │ - 信号计算   │  │ - 涨跌幅     │   │  │
│  │  └───────┬──────┘  └───────┬──────┘  └───────┬──────┘   │  │
│  └──────────┼───────────────────┼──────────────────┼────────┘  │
└─────────────┼───────────────────┼──────────────────┼───────────┘
              │                   │                  │
     ┌────────▼───────────────────▼──────────────────▼────────┐
     │                  TradeCat API (Port 8088)               │
     │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
     │  │ /futures/    │  │ /indicator/  │  │ /futures/    │  │
     │  │ ohlc/history │  │ snapshot     │  │ base-data    │  │
     │  └───────┬──────┘  └───────┬──────┘  └───────┬──────┘  │
     └──────────┼───────────────────┼──────────────────┼───────┘
                │                   │                  │
     ┌──────────▼───────────────────▼──────────────────▼────────┐
     │                     Data Layer                          │
     │         PostgreSQL (TimescaleDB)    SQLite              │
     │         - candles_1m                 - indicators       │
     │         - 12M+ records               - 38 tables        │
     └─────────────────────────────────────────────────────────┘
```

## 文件结构

```
mcp-server/
├── src/
│   ├── index.ts                 # 入口，启动 HTTP + WS 服务器
│   ├── server.ts                # MCP Server 实例配置
│   ├── config.ts                # 配置管理（端口、API Key）
│   │
│   ├── transport/
│   │   ├── http.ts              # HTTP 路由（messages, health）
│   │   ├── sse.ts               # SSE 传输实现
│   │   └── websocket.ts         # WebSocket 传输实现
│   │
│   ├── tools/
│   │   ├── index.ts             # Tools 注册中心
│   │   ├── kline.ts             # get_kline_data 实现
│   │   ├── indicators.ts        # get_technical_indicators 实现
│   │   └── market.ts            # get_market_overview 实现
│   │
│   ├── resources/
│   │   └── index.ts             # Resources 注册（后续扩展）
│   │
│   ├── services/
│   │   └── tradecat-api.ts      # TradeCat API 客户端封装
│   │
│   ├── auth/
│   │   └── apikey.ts            # API Key 验证
│   │
│   └── utils/
│       ├── logger.ts            # 日志工具
│       └── errors.ts            # 错误处理
│
├── package.json
├── tsconfig.json
└── README.md
```

## 关键接口定义

### Tool: get_kline_data

```typescript
interface GetKlineDataInput {
  symbol: string;           // "BTCUSDT" | "ETHUSDT" | "BNBUSDT" | "SOLUSDT"
  interval: string;         // "1m" | "5m" | "15m" | "1h" | "4h" | "1d"
  range_type: "count" | "days" | "date_range";
  value: number | { start: string; end: string };
}

interface GetKlineDataOutput {
  symbol: string;
  interval: string;
  data: Array<{
    time: string;           // ISO 8601
    open: number;
    high: number;
    low: number;
    close: number;
    volume: number;
  }>;
  summary: {
    count: number;
    start_time: string;
    end_time: string;
    price_change: number;    // 涨跌幅 %
    max_price: number;
    min_price: number;
  };
}
```

### Tool: get_technical_indicators

```typescript
interface GetIndicatorsInput {
  symbol: string;
  interval: string;
  indicators?: string[];    // ["MACD", "KDJ", "RSI", "BOLL"]
}

interface GetIndicatorsOutput {
  symbol: string;
  interval: string;
  timestamp: string;
  indicators: {
    MACD?: { value: number; signal: string; histogram: number };
    KDJ?: { k: number; d: number; j: number; signal: string };
    RSI?: { value: number; signal: string };
    BOLL?: { upper: number; middle: number; lower: number; bandwidth: number };
  };
  signals: string[];        // 综合信号：["看涨", "超买"]
}
```

## Open Questions

1. **是否需要缓存层？**
   - 建议：第一阶段不引入 Redis，直接代理 TradeCat API
   - 后续：根据性能测试决定是否添加

2. **错误重试策略？**
   - TradeCat API 失败时的重试次数和退避策略
   - 建议：3 次重试，指数退避（1s, 2s, 4s）

3. **日志级别？**
   - 生产环境：INFO 级别，记录请求和响应
   - 调试环境：DEBUG 级别，记录完整 payload

4. **监控指标？**
   - 请求 QPS、延迟 P99、错误率
   - TradeCat API 调用成功率
   - 活跃 WebSocket 连接数
