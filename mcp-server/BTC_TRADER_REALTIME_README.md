# BTC Trader Realtime - ModelScope Integration

Real-time BTC technical analysis script that explicitly emphasizes current market data (not training data) when calling ModelScope API.

## Key Features

✅ **Fetches Real-Time Data**
- 180 bars of 15m BTC/USDT K-line data from MCP server
- Technical indicators: MACD, RSI, KDJ, Bollinger Bands

✅ **Explicit Current Price Context**
- Current BTC price ($69,000 as of 2026-02-10) embedded in system prompt
- Prevents AI from hallucinating outdated prices from training data
- Emphasizes "REAL-TIME" vs "training data" throughout

✅ **ModelScope API Integration**
- Supports qwen-max and other ModelScope models
- Configurable temperature, top_p, max_tokens
- Proper error handling and logging

✅ **Markdown Report Generation**
- Saves analysis to timestamped markdown file
- Includes market context, K-line data, indicators, and AI analysis

## Requirements

```bash
pip install requests
```

## Configuration

### Environment Variables

```bash
# MCP Server connection
export MCP_BASE_URL="http://localhost:3001"
export MCP_API_KEY="tk_test_demo_key"

# ModelScope API (REQUIRED)
export MODELSCOPE_API_KEY="your-modelscope-api-key"
```

### Current BTC Price Update

Edit the script to update `self.current_btc_price` in the `ModelScopeAnalyzer.__init__()` method:

```python
self.current_btc_price = 69000  # Update this value
```

## Usage

### Basic Usage

```bash
./btc_trader_realtime.py
```

### With Custom Configuration

```bash
MCP_BASE_URL="http://localhost:3001" \
MCP_API_KEY="tk_live_your_key" \
MODELSCOPE_API_KEY="your_key" \
./btc_trader_realtime.py
```

### Expected Output

```
============================================================
BTC Real-Time Analyzer
============================================================

Step 1: Fetching BTC/USDT 15m K-line data (180 bars)...
✓ Fetched 180 K-line bars
  Latest price: $68,543.21

Step 2: Fetching technical indicators...
✓ Fetched indicators: ['MACD', 'RSI', 'KDJ', 'BOLL']

Step 3: Calling ModelScope API with real-time BTC price context...
✓ Built analysis prompt with current price context ($69,000)
✓ Received analysis from ModelScope

Step 4: Saving analysis to markdown file...
✓ Analysis saved: /home/siyuan/tradecat/mcp-server/btc_realtime_analysis_20260210_120000.md

============================================================
SUMMARY
============================================================
K-line data points: 180
Current BTC/USDT: $68,543.21
Analysis length: 2145 characters
Saved to: /home/siyuan/tradecat/mcp-server/btc_realtime_analysis_20260210_120000.md

✓ Analysis complete!
```

## Output File Example

```markdown
# BTC Real-Time Analysis Report
Generated: 2026-02-10 12:00:00 UTC

## Market Context
- **Current BTC Price**: $68,543.21
- **Reference Price**: $69,000 (Current market approx)
- **Data Type**: REAL-TIME (not training data)
- **Time Frame**: 15-minute candles (180 bars = 45 hours)
- **Source**: MCP Server + ModelScope API

## AI Analysis

[ModelScope API response here...]

---
*This analysis is based on real-time market data as of the timestamp above.*
*Cryptocurrency trading carries significant risk. This is for educational purposes only.*
```

## How It Prevents AI Hallucination

The script uses multiple techniques to ensure AI uses current market data:

1. **System Prompt Emphasis**
   ```
   CRITICAL: You are analyzing REAL-TIME market data as of [timestamp].
   CURRENT MARKET CONTEXT (NOT training data, NOT historical):
   - Current BTC/USDT Price: $69,000 (REAL-TIME as of 2026-02-10)
   ```

2. **Explicit Price in User Message**
   ```
   Current Price: $68,543.21
   Reference Price: $69,000
   Data Source: Real-time MCP server (NOT training data)
   ```

3. **Repetition of Key Facts**
   ```
   - This is LIVE market data, not historical training data
   - Do NOT hallucinate or reference outdated prices
   - The $69,000 price is the CURRENT MARKET PRICE
   ```

## Error Handling

- **MCP Connection Failed**: Script exits with error message
- **K-line Data Not Found**: Script exits gracefully
- **ModelScope API Error**: Script logs error and returns error message (still saves to file)
- **File Save Error**: Script logs error but continues execution

## Troubleshooting

### MODELSCOPE_API_KEY not set
```
ERROR - MODELSCOPE_API_KEY environment variable not set
Please set: export MODELSCOPE_API_KEY='your_key_here'
```

**Solution**: Set the environment variable before running

### MCP Server Connection Refused
```
ERROR - MCP Error calling get_kline_data: [Errno 111] Connection refused
```

**Solution**: Ensure MCP server is running on port 3001 (or adjust MCP_BASE_URL)

### ModelScope API returns 401
```
ERROR - ModelScope API error: 401 - Unauthorized
```

**Solution**: Verify your MODELSCOPE_API_KEY is correct and active

## Architecture

```
┌─────────────────────────┐
│  btc_trader_realtime.py │
└────────────┬────────────┘
             │
    ┌────────┴────────┐
    │                 │
┌───▼──────────┐  ┌──▼────────────┐
│  MCPClient   │  │ModelScopeAPI  │
│ (get data)   │  │(AI analysis)  │
└───┬──────────┘  └──┬────────────┘
    │                │
┌───▼──────────┐  ┌──▼────────────┐
│ MCP Server   │  │ ModelScope    │
│ :3001        │  │ API           │
└──────────────┘  └───────────────┘
```

## Development

### Adding New Indicators

In `MCPClient.get_indicators()`:

```python
def get_indicators(self, symbol: str = "BTC", interval: str = "15m") -> Dict[str, Any]:
    return self.call_tool("get_technical_indicators", {
        "symbol": symbol,
        "interval": interval,
        "indicators": ["MACD", "RSI", "KDJ", "BOLL", "EMA", "ATR"]  # Add here
    })
```

In `ModelScopeAnalyzer.build_user_message()`:

```python
if "EMA" in ind_data:
    ema = ind_data["EMA"]
    if isinstance(ema, dict):
        message += f"- **EMA**: {ema.get('value', 'N/A'):.2f}\n"
```

### Changing Analysis Model

In `ModelScopeAnalyzer.call_modelscope()`:

```python
payload = {
    "model": "qwen-max",  # Change to qwen-1.5-7b-chat, etc.
    ...
}
```

## License

This script is part of the TradeCat project and follows the same license.

## Support

For issues:
1. Check that MCP server is running
2. Verify API keys are set correctly
3. Review logs for specific error messages
4. Check output markdown file even if API call failed
