# 🚀 BTC Trader v2 - START HERE

## ⚡ 30-Second Quick Start

```bash
cd /home/siyuan/tradecat/mcp-server
pip install -r requirements.txt

# Pick one: OpenAI, Google Gemini, Claude, DeepSeek, or Ollama
export AI_PROVIDER=openai
export AI_MODEL=gpt-4
export AI_API_KEY=sk-your-api-key-here

python3 btc_trader_v2.py
```

That's it! 🎉

## 📚 Documentation Files

| File | Purpose | Read Time |
|---|---|---|
| **00_START_HERE.md** | This file - quick orientation | 2 min |
| **QUICK_REFERENCE.md** | Commands & examples cheat sheet | 3 min |
| **BTC_TRADER_README.md** | Complete feature guide | 10 min |
| **IMPLEMENTATION_SUMMARY.md** | Architecture & technical details | 5 min |

## 🎯 What You Can Do

- ✅ Analyze BTC trading data with AI
- ✅ Get recommendations in Chinese
- ✅ Use 5 different AI providers
- ✅ Auto-retry on API failures
- ✅ Generate markdown reports

## 🤖 Supported AI Providers

### 1. OpenAI (GPT-4) - Recommended
```bash
export AI_PROVIDER=openai
export AI_MODEL=gpt-4
export AI_API_KEY=sk-...
```
**Get key**: https://platform.openai.com/api-keys

### 2. Google Gemini - Free tier available
```bash
export AI_PROVIDER=google
export AI_MODEL=gemini-pro
export AI_API_KEY=AIzaSy_...
```
**Get key**: https://ai.google.dev/

### 3. Anthropic Claude - Fastest
```bash
export AI_PROVIDER=anthropic
export AI_MODEL=claude-3-opus-20240229
export AI_API_KEY=sk-ant-...
```
**Get key**: https://console.anthropic.com/

### 4. DeepSeek - Cheapest
```bash
export AI_PROVIDER=deepseek
export AI_MODEL=deepseek-chat
export AI_API_KEY=sk-...
```
**Get key**: https://platform.deepseek.com/

### 5. Self-hosted (Ollama) - Free & Fast
```bash
# First: install Ollama from https://ollama.ai
# Then: ollama run llama2

export AI_PROVIDER=openai_compatible
export AI_MODEL=llama2
export AI_BASE_URL=http://localhost:11434/v1
```

## 🔍 Verify Setup

Check if everything is configured correctly:

```bash
python3 verify.py
```

This will:
- ✓ Check dependencies
- ✓ Validate environment variables
- ✓ Test provider initialization
- ✓ Show setup instructions if needed

## 📊 Example Output

When you run the script, you get:

1. **Console Output**: Full analysis in Chinese
2. **Markdown File**: Saved as `btc_analysis_YYYYMMDD_HHMMSS.md`

Example analysis includes:
- Technical indicators (RSI, MACD, Bollinger Bands, MAs)
- Trend judgment (up/down/sideways)
- Support & resistance levels
- Trading recommendations
- Risk warnings

## 🎛️ Customization

Change what the script analyzes:

```bash
# Analyze Ethereum instead of Bitcoin
export TRADING_SYMBOL=ETHUSDT

# Use hourly data instead of 15-minute
export TRADING_INTERVAL=1h

# Analyze more/fewer candles
export KLINE_COUNT=500

python3 btc_trader_v2.py
```

## 🔧 Troubleshooting

**Problem**: `AI_API_KEY environment variable is required`
- **Solution**: Set the API key: `export AI_API_KEY=sk-...`

**Problem**: `API call failed after 3 attempts`
- **Solution**: Script automatically retries 3 times. If still failing:
  - Check internet connection
  - Verify API key is correct
  - Check provider status page
  - Try a different provider

**Problem**: `Import error: No module named 'requests'`
- **Solution**: Install dependencies: `pip install -r requirements.txt`

## 💡 Tips

1. **Start with Gemini** if you want free tier
2. **Use DeepSeek** if you want cheapest
3. **Use Ollama** if you want offline/no API key
4. **Use GPT-4** if you want best quality
5. **Run verify.py** if you're unsure

## 🚀 Next Steps

1. **Pick an AI provider** from the 5 options above
2. **Get an API key** (links provided)
3. **Set environment variables** (shown above)
4. **Run**: `python3 btc_trader_v2.py`
5. **Check report**: `btc_analysis_*.md`

## 📖 More Information

For detailed guides:
- **QUICK_REFERENCE.md** - Copy-paste commands
- **BTC_TRADER_README.md** - Complete documentation
- **IMPLEMENTATION_SUMMARY.md** - Technical architecture

## 💬 FAQ

**Q: Can I use multiple providers?**
A: Yes! Just change `AI_PROVIDER` and `AI_API_KEY` env vars and run again.

**Q: What if the API times out?**
A: The script automatically retries 3 times with exponential backoff (1s, 2s, 4s).

**Q: Can I analyze other cryptocurrencies?**
A: Yes! Set `TRADING_SYMBOL=ETHUSDT` or any other pair.

**Q: Where are the reports saved?**
A: In the current directory as `btc_analysis_YYYYMMDD_HHMMSS.md`

**Q: Can I run this offline?**
A: Yes! Use the OpenAI-compatible provider with Ollama (self-hosted).

## ✨ Key Features

- 🤖 **5 AI Providers**: OpenAI, Gemini, Claude, DeepSeek, Ollama
- 🔄 **Auto-Retry**: 3 attempts with exponential backoff
- 📊 **Technical Analysis**: RSI, MACD, Bollinger Bands, MAs
- 📝 **Markdown Reports**: Saved automatically
- 🌐 **Chinese Output**: Analysis in Chinese
- ⚙️ **Easy Config**: Just environment variables
- 🛡️ **Error Handling**: Graceful timeout handling

## 🎓 Architecture

```
User → Environment Variables → BTCTrader Engine
    ↓
    AI Provider Selection
    ↓
    Fetch Data (K-lines + Indicators)
    ↓
    Call AI API (with 3x retry)
    ↓
    Generate Markdown Report
    ↓
    Output → Console + File
```

---

**Ready?** Pick a provider above and run:
```bash
python3 btc_trader_v2.py
```

**Questions?** See `BTC_TRADER_README.md` for full documentation.

Happy trading! 🚀📈
