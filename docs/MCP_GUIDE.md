# TradeCat MCP Server - AI Agent 集成指南

## 快速开始
```bash
cd /home/siyuan/tradecat/mcp-server
npm install && npm run build && npm start
curl http://localhost:3001/health
```

## 核心功能

### 1. K线数据
```python
mcp.call_tool("get_kline_data", {
    "symbol": "BTCUSDT",
    "interval": "15m",
    "range_type": "count",
    "value": 180
})
```

### 2. 技术指标
```python
mcp.call_tool("get_technical_indicators", {
    "symbol": "BTCUSDT",
    "interval": "15m"
})
```

### 3. 实时数据
- SSE: http://localhost:3002
- WebSocket: ws://localhost:3003

## Python Agent 集成
```python
import requests
import json

class MCPClient:
    def __init__(self, api_key="tk_test_demo_key"):
        self.url = "http://localhost:3001/mcp/v1/tools/call"
        self.headers = {"X-API-Key": api_key}
    
    def call_tool(self, name, args):
        resp = requests.post(self.url, 
                           json={"name": name, "arguments": args},
                           headers=self.headers)
        data = resp.json()
        return json.loads(data["content"][0]["text"])
```

## 部署
1. 配置环境: cp .env.example .env
2. 启动: npm start
3. 验证: curl http://localhost:3001/health

## 故障排除
- Connection refused: 检查服务是否运行
- 401/403: 检查 X-API-Key
- AI 返回旧价格: 使用 btc_trader_fixed.py

完整文档: /home/siyuan/tradecat/mcp-server/README.md

