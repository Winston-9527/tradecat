# BTC Trader v2 - Multi-AI Provider Trading Analysis

A powerful Python script that supports multiple AI providers for cryptocurrency trading analysis with robust error handling and retry logic.

## Features

✨ **Multiple AI Providers**
- OpenAI (GPT-4, GPT-3.5)
- Google Gemini
- Anthropic Claude
- DeepSeek
- OpenAI-compatible APIs (Ollama, LM Studio, etc.)

🔄 **Robust Error Handling**
- 3-attempt retry logic with exponential backoff
- Graceful timeout handling (30 seconds per request)
- Detailed error logging

📊 **Technical Analysis**
- K-line data fetching (1m, 5m, 15m, 1h, 4h, 1d)
- RSI, MACD, Bollinger Bands, Moving Averages
- Support/Resistance identification

📝 **Report Generation**
- Markdown format
- Chinese language output
- Timestamps and detailed analysis

## Installation

### Prerequisites
- Python 3.8+
- pip

### Setup

```bash
# Clone or navigate to the project
cd /home/siyuan/tradecat/mcp-server

# Install dependencies
pip install -r requirements.txt

# Make script executable (optional)
chmod +x btc_trader_v2.py
chmod +x example_usage.py
```

## Configuration

Set environment variables for your chosen AI provider:

### 1. OpenAI (GPT-4)

```bash
export AI_PROVIDER=openai
export AI_MODEL=gpt-4
export AI_API_KEY=sk-your-api-key-here

# Optional
export TRADING_SYMBOL=BTCUSDT
export TRADING_INTERVAL=15m
export KLINE_COUNT=180
```

### 2. Google Gemini

```bash
export AI_PROVIDER=google
export AI_MODEL=gemini-pro
export AI_API_KEY=AIzaSy_your_api_key_here

export TRADING_SYMBOL=BTCUSDT
export TRADING_INTERVAL=15m
export KLINE_COUNT=180
```

### 3. Anthropic Claude

```bash
export AI_PROVIDER=anthropic
export AI_MODEL=claude-3-opus-20240229
export AI_API_KEY=sk-ant-your-api-key-here

export TRADING_SYMBOL=BTCUSDT
export TRADING_INTERVAL=15m
export KLINE_COUNT=180
```

### 4. DeepSeek

```bash
export AI_PROVIDER=deepseek
export AI_MODEL=deepseek-chat
export AI_API_KEY=sk-your-deepseek-key

export TRADING_SYMBOL=BTCUSDT
export TRADING_INTERVAL=15m
export KLINE_COUNT=180
```

### 5. OpenAI-compatible (e.g., Ollama)

```bash
export AI_PROVIDER=openai_compatible
export AI_MODEL=llama2
export AI_API_KEY=sk-any-key
export AI_BASE_URL=http://localhost:8000/v1

export TRADING_SYMBOL=BTCUSDT
export TRADING_INTERVAL=15m
export KLINE_COUNT=180
```

## Usage

### Basic Usage

```bash
# Run the analysis
python3 btc_trader_v2.py

# Or with explicit environment variables
AI_PROVIDER=openai AI_MODEL=gpt-4 AI_API_KEY=sk-... python3 btc_trader_v2.py
```

### Using Example Script

```bash
python3 example_usage.py
```

### Output

The script generates:
1. **Console output** - Complete analysis text
2. **Markdown report** - Saved as `btc_analysis_YYYYMMDD_HHMMSS.md`

## API Providers

### OpenAI

**Get API Key**: https://platform.openai.com/api-keys

**Available Models**:
- gpt-4
- gpt-4-turbo
- gpt-3.5-turbo

**Cost**: ~$0.03 per analysis

### Google Gemini

**Get API Key**: https://ai.google.dev/

**Available Models**:
- gemini-pro
- gemini-pro-vision

**Cost**: Free tier available (60 RPM)

### Anthropic Claude

**Get API Key**: https://console.anthropic.com/

**Available Models**:
- claude-3-opus-20240229
- claude-3-sonnet-20240229
- claude-3-haiku-20240307

**Cost**: ~$0.015 per analysis

### DeepSeek

**Get API Key**: https://platform.deepseek.com/

**Available Models**:
- deepseek-chat
- deepseek-coder

**Cost**: Very affordable (Chinese provider)

### OpenAI-compatible (Self-hosted)

**Examples**:
- Ollama (https://ollama.ai/)
- LM Studio (https://lmstudio.ai/)
- LocalAI

**Cost**: Free (runs locally)

## Retry Logic

The script implements exponential backoff retry logic:

- **Attempt 1**: Immediate
- **Attempt 2**: 2 seconds wait
- **Attempt 3**: 4 seconds wait
- **Timeout**: 30 seconds per request

Example:
```
API timeout (attempt 1/3), retrying in 1s...
API timeout (attempt 2/3), retrying in 2s...
API call succeeded on attempt 3
```

## Data Sources

Currently uses mock data for demonstration:
- Base price: $42,000
- 180 K-lines with simulated price movement
- Technical indicators: RSI, MACD, Bollinger Bands, MAs

**Production Integration**: Replace `fetch_klines()` and `fetch_indicators()` to connect to actual data sources (TradeCat API, MCP server, Binance API, etc.)

## Logging

Logs are output to console with timestamps:

```
2024-01-10 12:00:00,123 - __main__ - INFO - Initializing openai provider with model: gpt-4
2024-01-10 12:00:00,456 - __main__ - INFO - Fetching K-lines for BTCUSDT (15m)
2024-01-10 12:00:00,789 - __main__ - INFO - Fetching technical indicators
2024-01-10 12:00:01,012 - __main__ - INFO - Sending data to AI provider for analysis...
2024-01-10 12:00:05,234 - __main__ - INFO - Analysis completed
```

## Troubleshooting

### Authentication Error
```
ValueError: API_API_KEY environment variable is required
```
**Solution**: Set `AI_API_KEY` environment variable

### Model Not Found
```
Error: The model `gpt-5` does not exist
```
**Solution**: Use correct model name (check provider documentation)

### Connection Timeout
```
API call failed after 3 attempts: Connection timed out
```
**Solution**: 
- Check internet connection
- Verify API endpoint is accessible
- Check provider status page
- Retry with different provider

### Rate Limiting
```
429 Too Many Requests
```
**Solution**: The script will retry automatically with backoff. If persistent, wait longer between requests.

## Advanced Usage

### Custom K-line Counts

```bash
export KLINE_COUNT=500
python3 btc_trader_v2.py
```

### Different Trading Pairs

```bash
export TRADING_SYMBOL=ETHUSDT
python3 btc_trader_v2.py
```

### Different Time Intervals

```bash
# Supported: 1m, 5m, 15m, 1h, 4h, 1d
export TRADING_INTERVAL=1h
python3 btc_trader_v2.py
```

### Batch Analysis

```bash
#!/bin/bash

for symbol in BTCUSDT ETHUSDT BNBUSDT; do
    echo "Analyzing $symbol..."
    TRADING_SYMBOL=$symbol python3 btc_trader_v2.py
    sleep 30  # Rate limiting
done
```

## Architecture

```
BTCTrader (Main)
├── AIProviderBase (Abstract)
│   ├── OpenAICompatibleProvider
│   ├── GeminiProvider
│   └── AnthropicProvider
├── _retry_api_call (Exponential backoff)
├── fetch_klines (Data source)
├── fetch_indicators (Data source)
└── save_report (Markdown generation)
```

## Contributing

To add a new AI provider:

1. Create a new class inheriting from `AIProviderBase`
2. Implement the `analyze()` method
3. Add provider enum value
4. Update `_init_provider()` method
5. Document in this README

Example:
```python
class MyCustomProvider(AIProviderBase):
    def analyze(self, klines, indicators):
        prompt = self._format_analysis_prompt(klines, indicators)
        # Your implementation
        return analysis
```

## Performance Tips

1. **Use faster models** for testing: `gpt-3.5-turbo`, `claude-3-haiku`
2. **Reduce K-line count** for faster processing: `KLINE_COUNT=100`
3. **Use shorter intervals** if available: `TRADING_INTERVAL=1h`
4. **Self-host with Ollama** for zero latency

## Security

⚠️ **Never commit API keys to version control**

```bash
# Good: Use environment variables
export AI_API_KEY=sk-...
python3 btc_trader_v2.py

# Bad: Don't do this
python3 btc_trader_v2.py --api-key sk-...

# Better: Use .env file (don't commit!)
# .env
# AI_API_KEY=sk-...
# Load with: source .env
```

## License

MIT License - See LICENSE file

## Support

For issues or questions:
1. Check Troubleshooting section
2. Verify environment variables are set
3. Check provider status pages
4. Review logs for detailed error messages

## Changelog

### v2.0.0 (2024-01-10)
- Multi-AI provider support
- Exponential backoff retry logic
- Markdown report generation
- Chinese output support
- Comprehensive error handling

---

**Happy Trading! 🚀**
