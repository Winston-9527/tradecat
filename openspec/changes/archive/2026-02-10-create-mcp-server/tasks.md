## 1. 项目初始化和环境搭建

- [ ] 1.1 创建 mcp-server 目录结构（src/, config/, tests/）
- [ ] 1.2 初始化 Node.js 项目（package.json, tsconfig.json）
- [ ] 1.3 安装核心依赖：@modelcontextprotocol/sdk, express, ws, axios
- [ ] 1.4 安装开发依赖：typescript, nodemon, @types/node, @types/express, @types/ws
- [ ] 1.5 配置 TypeScript 编译器选项
- [ ] 1.6 配置 ESLint 和 Prettier

## 2. 核心框架搭建

- [ ] 2.1 创建 MCP Server 主类（Server.ts），实现标准协议方法
- [ ] 2.2 实现 initialize 方法，返回 serverInfo 和 capabilities
- [ ] 2.3 实现 tools/list 方法，注册所有可用 Tools
- [ ] 2.4 实现 tools/call 方法，路由到具体 Tool 处理函数
- [ ] 2.5 创建配置管理模块（config.ts），读取环境变量
- [ ] 2.6 创建日志工具（logger.ts），使用 winston 或 pino
- [ ] 2.7 创建错误处理模块（errors.ts），定义 MCPError 类

## 3. 传输层实现

- [ ] 3.1 创建 HTTP 传输层（http.ts），处理 POST /mcp/v1/messages
- [ ] 3.2 创建健康检查端点 GET /mcp/v1/health
- [ ] 3.3 实现 SSE 传输层（sse.ts），支持服务器推送
- [ ] 3.4 实现 WebSocket 传输层（websocket.ts），支持实时双向通信
- [ ] 3.5 创建传输管理器（transport-manager.ts），统一管理多种传输
- [ ] 3.6 实现连接生命周期管理（建立、保活、断开）

## 4. TradeCat API 客户端

- [ ] 4.1 创建 TradeCat API 客户端类（tradecat-api.ts）
- [ ] 4.2 实现 K线数据查询方法（调用 /futures/ohlc/history）
- [ ] 4.3 实现指标查询方法（调用 /indicator/snapshot）
- [ ] 4.4 实现基础数据查询方法（调用 /futures/base-data）
- [ ] 4.5 添加请求重试逻辑（3次，指数退避）
- [ ] 4.6 添加超时控制（5秒超时）
- [ ] 4.7 实现连接池复用（axios keep-alive）

## 5. Tools 实现

- [ ] 5.1 创建 K线数据 Tool（kline.ts）
- [ ] 5.2 实现周期映射逻辑（1m/5m/15m/1h/4h/1d → TradeCat API）
- [ ] 5.3 实现范围类型处理（count/days/date_range）
- [ ] 5.4 实现数据聚合和统计计算
- [ ] 5.5 创建技术指标 Tool（indicators.ts）
- [ ] 5.6 实现 38 个指标的数据提取和格式化
- [ ] 5.7 实现买卖信号计算逻辑
- [ ] 5.8 实现综合信号计算
- [ ] 5.9 创建市场概览 Tool（market.ts）
- [ ] 5.10 实现多币种数据聚合

## 6. 认证和权限控制

- [ ] 6.1 创建认证中间件（auth/apikey.ts）
- [ ] 6.2 实现 API Key 验证逻辑（从 Header 读取 X-API-Key）
- [ ] 6.3 实现速率限制（rate-limiter.ts），基于内存或 Redis
- [ ] 6.4 实现按 API Key 的限流计数
- [ ] 6.5 实现数据权限检查（币种白名单）
- [ ] 6.6 创建权限配置文件（config/permissions.json）

## 7. 测试和调试

- [ ] 7.1 编写单元测试（Jest），覆盖核心逻辑
- [ ] 7.2 编写集成测试，模拟 Agent 调用场景
- [ ] 7.3 创建调试脚本（scripts/test-mcp.ts）
- [ ] 7.4 使用 MCP Inspector 测试 Tools
- [ ] 7.5 测试各种错误场景（无效参数、API 故障等）
- [ ] 7.6 性能测试：并发 100 个连接

## 8. 部署和文档

- [ ] 8.1 编写 README.md（架构说明、配置指南、API 文档）
- [ ] 8.2 创建 .env.example 配置文件模板
- [ ] 8.3 编写部署文档（DEPLOY.md），包含 PM2 配置
- [ ] 8.4 创建 systemd 服务配置文件（可选）
- [ ] 8.5 更新 TradeCat 主文档，添加 MCP Server 说明
- [ ] 8.6 创建 Docker 镜像（可选，Dockerfile + docker-compose.yml）

## 9. 集成和上线

- [ ] 9.1 在 TradeCat 服务器部署 MCP Server
- [ ] 9.2 配置 Nginx 反向代理（如果需要域名和 HTTPS）
- [ ] 9.3 配置防火墙规则（开放 3001/3002 端口）
- [ ] 9.4 生成生产环境 API Key
- [ ] 9.5 配置日志轮转（logrotate）
- [ ] 9.6 设置监控告警（Prometheus + Grafana 或简单脚本）
- [ ] 9.7 与 Agent 平台对接测试
- [ ] 9.8 灰度发布，逐步切换流量

## 10. 优化和迭代（后续版本）

- [ ] 10.1 添加 Redis 缓存层，缓存热点数据
- [ ] 10.2 实现 Streaming Resources（实时价格订阅）
- [ ] 10.3 添加更多 Tools（持仓量、资金费率等）
- [ ] 10.4 支持 Prompts 模板（交易策略建议）
- [ ] 10.5 添加更多认证方式（JWT、OAuth2）
- [ ] 10.6 支持多租户隔离
- [ ] 10.7 添加使用统计和计费功能
