# TradeCat MCP Server

MCP (Model Context Protocol) Server for TradeCat, providing cryptocurrency market data and technical indicators for LLM Agents.

## Overview

The TradeCat MCP Server allows AI agents to:
- Query K-line (OHLCV) data for specific time ranges
- Get 38+ technical indicators (MACD, KDJ, RSI, Bollinger Bands, etc.)
- Subscribe to real-time data streams via WebSocket (tick-level) and SSE (minute-level)

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   HTTP (3001)   │     │   SSE (3002)     │     │  WebSocket      │
│   REST API      │     │   Server-Sent    │     │  (3003)         │
│                 │     │   Events         │     │  Real-time      │
└────────┬────────┘     └────────┬─────────┘     └────────┬────────┘
         │                       │                        │
         └───────────────────────┼────────────────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │   TradeCat MCP Server   │
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │   TradeCat API:8088     │
                    └─────────────────────────┘
```

## Installation

```bash
# Clone and enter directory
cd /home/siyuan/tradecat/mcp-server

# Install dependencies
npm install

# Build TypeScript
npm run build

# Configure environment
cp .env.example .env
# Edit .env with your settings
```

## Configuration

Edit `.env` file:

```env
# Server Ports
MCP_HTTP_PORT=3001      # HTTP API port
MCP_SSE_PORT=3002       # SSE port
MCP_WS_PORT=3003        # WebSocket port

# TradeCat API
TRADECAT_API_URL=http://localhost:8088

# Authentication
MCP_API_KEYS=tk_live_your_key,tk_test_another

# Rate Limiting
RATE_LIMIT_PER_SECOND=100

# Logging
LOG_LEVEL=info
LOG_FILE=./logs/mcp-server.log

NODE_ENV=production
```

## Usage

### Start the Server

```bash
# Development
npm run dev

# Production
npm start

# Using PM2
pm2 start ecosystem.config.cjs

# Using startup script
./start.sh start
```

### API Endpoints

#### 1. Health Check
```bash
curl http://localhost:3001/health
```

#### 2. List Available Tools
```bash
curl -X POST http://localhost:3001/mcp/v1/tools/list
```

#### 3. Get K-line Data
```bash
curl -X POST http://localhost:3001/mcp/v1/tools/call \
  -H "Content-Type: application/json" \
  -H "X-API-Key: tk_live_your_key" \
  -d '{
    "name": "get_kline_data",
    "arguments": {
      "symbol": "BTC",
      "interval": "1h",
      "range_type": "count",
      "range_value": 100
    }
  }'
```

#### 4. Get Technical Indicators
```bash
curl -X POST http://localhost:3001/mcp/v1/tools/call \
  -H "Content-Type: application/json" \
  -H "X-API-Key: tk_live_your_key" \
  -d '{
    "name": "get_technical_indicators",
    "arguments": {
      "symbol": "BTC",
      "interval": "1h",
      "indicators": ["MACD", "RSI", "KDJ"]
    }
  }'
```

#### 5. SSE Subscription (Minute-level updates)
```bash
curl -N "http://localhost:3002/sse/subscribe?symbol=BTC&interval=1m"
```

#### 6. WebSocket Connection (Tick-level updates)
```javascript
const ws = new WebSocket('ws://localhost:3003');

ws.onopen = () => {
  ws.send(JSON.stringify({
    action: 'subscribe',
    symbol: 'BTC',
    interval: 'tick'
  }));
};

ws.onmessage = (event) => {
  console.log(JSON.parse(event.data));
};
```

## Available Tools

### get_kline_data
Get K-line (OHLCV) data for a cryptocurrency symbol.

**Parameters:**
- `symbol` (string): Trading pair (e.g., "BTC", "ETH", "BNB", "SOL")
- `interval` (string): Time interval ("1m", "5m", "15m", "1h", "4h", "1d")
- `range_type` (string): "count" for number of bars, "days" for days back
- `range_value` (number): Number of bars or days

**Example:**
```json
{
  "symbol": "BTC",
  "interval": "1h",
  "range_type": "days",
  "range_value": 90
}
```

### get_technical_indicators
Get technical indicators for a cryptocurrency symbol.

**Parameters:**
- `symbol` (string): Trading pair
- `interval` (string): Time interval
- `indicators` (string[], optional): Specific indicators to fetch

**Default Indicators:**
- MACD (Trend)
- RSI (Momentum)
- KDJ (Momentum)
- BOLL (Volatility)

**Additional Available Indicators:**
- Trend: EMA, ADX, SuperTrend, Ichimoku, Donchian, Keltner
- Momentum: CCI, WilliamsR, MFI
- Volatility: ATR
- Volume: OBV, CVD, VWAP
- Support/Resistance: VPVR, SupportResistance

## Testing

```bash
# Run all tests
npm test

# Run tests in watch mode
npm run test:watch

# Run with coverage
npm run test:cov
```

## Deployment

### Using PM2

```bash
# Start with PM2
pm2 start ecosystem.config.cjs

# View logs
pm2 logs tradecat-mcp-server

# Monitor
pm2 monit

# Restart
pm2 restart tradecat-mcp-server

# Stop
pm2 stop tradecat-mcp-server
```

### Using Systemd

Create `/etc/systemd/system/tradecat-mcp.service`:

```ini
[Unit]
Description=TradeCat MCP Server
After=network.target

[Service]
Type=simple
User=tradecat
WorkingDirectory=/home/siyuan/tradecat/mcp-server
ExecStart=/usr/bin/node dist/index.js
Restart=on-failure
RestartSec=5
Environment=NODE_ENV=production

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable tradecat-mcp
sudo systemctl start tradecat-mcp
sudo systemctl status tradecat-mcp
```

## Monitoring

The server exposes a health endpoint:
```bash
curl http://localhost:3001/health
```

Response:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-10T12:00:00.000Z",
  "version": "1.0.0"
}
```

## Troubleshooting

### Server won't start
1. Check if ports 3001, 3002, 3003 are available
2. Verify TradeCat API is running on port 8088
3. Check logs: `tail -f logs/mcp-server.log`

### Authentication errors
1. Ensure `X-API-Key` header is set
2. Verify API key is in `MCP_API_KEYS` env variable
3. Check key format: `tk_live_*` or `tk_test_*`

### Rate limiting
Default is 100 requests/second. Adjust `RATE_LIMIT_PER_SECOND` if needed.

## License

MIT
