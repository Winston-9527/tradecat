# BTC Trader v2 - Quick Reference Card

## 🚀 Quick Start (30 seconds)

```bash
cd /home/siyuan/tradecat/mcp-server

# Install dependencies
pip install -r requirements.txt

# Choose provider and run
export AI_PROVIDER=openai
export AI_MODEL=gpt-4
export AI_API_KEY=sk-your-key-here
python3 btc_trader_v2.py
```

## 📋 Provider Setup Commands

### OpenAI (GPT-4)
```bash
export AI_PROVIDER=openai
export AI_MODEL=gpt-4
export AI_API_KEY=sk-your-api-key
python3 btc_trader_v2.py
```

### Google Gemini
```bash
export AI_PROVIDER=google
export AI_MODEL=gemini-pro
export AI_API_KEY=AIzaSy_your_key
python3 btc_trader_v2.py
```

### Anthropic Claude
```bash
export AI_PROVIDER=anthropic
export AI_MODEL=claude-3-opus-20240229
export AI_API_KEY=sk-ant-your-key
python3 btc_trader_v2.py
```

### DeepSeek
```bash
export AI_PROVIDER=deepseek
export AI_MODEL=deepseek-chat
export AI_API_KEY=sk-your-deepseek-key
python3 btc_trader_v2.py
```

### Self-hosted (Ollama)
```bash
export AI_PROVIDER=openai_compatible
export AI_MODEL=llama2
export AI_API_KEY=sk-anything
export AI_BASE_URL=http://localhost:11434/v1
python3 btc_trader_v2.py
```

## 🎯 Common Options

| Variable | Default | Options | Example |
|---|---|---|---|
| AI_PROVIDER | openai | openai, google, anthropic, deepseek, openai_compatible | `deepseek` |
| AI_MODEL | - | provider-specific | `gpt-4`, `gemini-pro`, `claude-3-opus-20240229` |
| AI_API_KEY | - | your API key | `sk-...` |
| AI_BASE_URL | - | custom endpoint | `http://localhost:8000/v1` |
| TRADING_SYMBOL | BTCUSDT | crypto pair | `ETHUSDT`, `BNBUSDT` |
| TRADING_INTERVAL | 15m | 1m, 5m, 15m, 1h, 4h, 1d | `1h` |
| KLINE_COUNT | 180 | any number | `100`, `500` |

## 📖 Usage Examples

```bash
# Basic analysis
python3 btc_trader_v2.py

# Analyze Ethereum with Gemini
export TRADING_SYMBOL=ETHUSDT
export AI_PROVIDER=google
export AI_MODEL=gemini-pro
export AI_API_KEY=AIzaSy_...
python3 btc_trader_v2.py

# Hourly analysis with more data points
export TRADING_INTERVAL=1h
export KLINE_COUNT=500
python3 btc_trader_v2.py

# Use locally-hosted model
export AI_PROVIDER=openai_compatible
export AI_BASE_URL=http://localhost:11434/v1
python3 btc_trader_v2.py
```

## 🔧 Features

- ✅ Multi-provider support (5+ providers)
- ✅ 3x retry logic with exponential backoff
- ✅ 30-second timeout per request
- ✅ Mock K-line + indicator data included
- ✅ Markdown report generation
- ✅ Chinese output
- ✅ Comprehensive error handling

## 📊 Output

Creates a markdown report with:
- Technical analysis
- Trend judgment (up/down/sideways)
- Support & resistance levels
- Trading recommendations
- Risk warnings

Example: `btc_analysis_20240110_120000.md`

## 🐛 Troubleshooting

| Problem | Solution |
|---|---|
| `API_KEY not set` | `export AI_API_KEY=sk-...` |
| `Model not found` | Check model name in provider docs |
| `Connection timeout` | Retry (auto-retries 3x), check internet |
| `Rate limit` | Script auto-retries with backoff |
| `Import error` | `pip install -r requirements.txt` |

## 🔗 Provider Links

| Provider | API Key URL | Models | Cost |
|---|---|---|---|
| OpenAI | https://platform.openai.com/api-keys | gpt-4, gpt-3.5 | ~$0.03/call |
| Gemini | https://ai.google.dev | gemini-pro | Free (60 RPM) |
| Anthropic | https://console.anthropic.com | claude-3-* | ~$0.015/call |
| DeepSeek | https://platform.deepseek.com | deepseek-chat | Very cheap |
| Ollama (Local) | https://ollama.ai | Any model | Free |

## 📦 Files

| File | Purpose |
|---|---|
| `btc_trader_v2.py` | Main script |
| `example_usage.py` | Example with setup checks |
| `requirements.txt` | Dependencies |
| `setup.sh` | Auto-installer |
| `BTC_TRADER_README.md` | Full documentation |
| `QUICK_REFERENCE.md` | This file |

## ⚡ Performance

- OpenAI (GPT-4): ~30-45 seconds
- Gemini: ~20-30 seconds
- Claude: ~25-35 seconds
- DeepSeek: ~15-25 seconds (faster)
- Local (Ollama): ~5-15 seconds (depends on hardware)

## 🎓 Learn More

Full documentation: See `BTC_TRADER_README.md`

---

**Built for TradeCat - AI Crypto Trading Platform**
