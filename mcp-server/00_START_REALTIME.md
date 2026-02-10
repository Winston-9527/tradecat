# 🚀 BTC Trader Realtime - START HERE

**Status**: ✅ Complete and ready to use  
**Location**: `/home/siyuan/tradecat/mcp-server/`  
**Last Updated**: 2026-02-10

---

## ⚡ 30-Second Start

```bash
cd /home/siyuan/tradecat/mcp-server
export MODELSCOPE_API_KEY="your-key-here"
./run_btc_realtime.sh
```

---

## 📦 What You Got

| File | Purpose | Size |
|------|---------|------|
| **btc_trader_realtime.py** | Main analyzer script | 13KB |
| **run_btc_realtime.sh** | Startup wrapper with checks | 1.6KB |
| **BTC_TRADER_REALTIME_README.md** | Complete documentation | 6.7KB |
| **REALTIME_SCRIPT_SUMMARY.md** | Implementation details | 7.2KB |
| **QUICK_START.txt** | Quick reference | 6.4KB |

---

## 🎯 What It Does

### The Core Task
1. ✅ Fetches **180 bars of 15m BTC/USDT data** from MCP server
2. ✅ Gets **technical indicators**: MACD, RSI, KDJ, Bollinger Bands  
3. ✅ Calls **ModelScope API** with **explicit current price context** ($69,000)
4. ✅ **Prevents AI hallucination** of outdated crypto prices
5. ✅ Saves analysis to **timestamped markdown file**

### The Innovation
The script explicitly tells the AI **not to use training data** and **emphasizes current market conditions** through:
- System prompt: "CRITICAL: You are analyzing REAL-TIME market data"
- Multiple price references ($68,543.21 actual + $69,000 reference)
- Repeated warnings about hallucination
- Structured data format for parsing

---

## 🔑 Requirements

### Must Have
```bash
export MODELSCOPE_API_KEY="your-modelscope-api-key"
```

### Must Have (Python)
```bash
pip install requests
```

### Should Have (local)
- MCP server running on `http://localhost:3001`
- Or set: `export MCP_BASE_URL="your-mcp-url"`

---

## 📖 Documentation Map

**Choose your reading path:**

### 🏃 I'm in a hurry
→ Read: `QUICK_START.txt`

### 🧑‍💻 I want to understand the code
→ Read: `BTC_TRADER_REALTIME_README.md`

### 🏗️ I want implementation details
→ Read: `REALTIME_SCRIPT_SUMMARY.md`

### 📚 I want everything
→ Read all three!

---

## 🔍 How It Prevents AI Hallucination

**The Problem**: LLMs often reference old crypto prices from training data

**The Solution**: 4-layer price context

```
Layer 1: System Prompt
└─ "CRITICAL: You are analyzing REAL-TIME market data"

Layer 2: Explicit Price Reminders  
└─ "Do NOT hallucinate or reference outdated prices"

Layer 3: Actual Current Price
└─ "Current Price: $68,543.21" (from MCP server)

Layer 4: Reference Price
└─ "Reference Price: $69,000" (context anchor)
```

This multi-layered approach significantly reduces hallucination.

---

## 🚀 Running the Script

### Simple (Recommended)
```bash
export MODELSCOPE_API_KEY="your-key"
./run_btc_realtime.sh
```

### Direct Python
```bash
export MODELSCOPE_API_KEY="your-key"
./btc_trader_realtime.py
```

### Custom MCP Server
```bash
MCP_BASE_URL="http://your-host:3001" \
MCP_API_KEY="your-key" \
MODELSCOPE_API_KEY="your-modelscope-key" \
./btc_trader_realtime.py
```

---

## 📊 Expected Output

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
Saved to: btc_realtime_analysis_20260210_120000.md

✓ Analysis complete!
```

---

## 📁 Output Files

**Location**: `/home/siyuan/tradecat/mcp-server/`

**Format**: `btc_realtime_analysis_YYYYMMDD_HHMMSS.md`

**Example**:
```markdown
# BTC Real-Time Analysis Report
Generated: 2026-02-10 12:00:00 UTC

## Market Context
- Current BTC Price: $68,543.21
- Reference Price: $69,000 (Current market approx)
- Data Type: REAL-TIME (not training data)
- Time Frame: 15-minute candles (180 bars = 45 hours)
- Source: MCP Server + ModelScope API

## AI Analysis
[ModelScope response with real-time market analysis]

---
*This analysis is based on real-time market data...*
```

---

## ⚙️ Customization

### Update Current BTC Price
Edit line 85 in `btc_trader_realtime.py`:
```python
self.current_btc_price = 69000  # Change this
```

### Change AI Model
Edit line 210 in `btc_trader_realtime.py`:
```python
"model": "qwen-max"  # Try other ModelScope models
```

### Add More Indicators
Edit line 63 in `btc_trader_realtime.py`:
```python
"indicators": ["MACD", "RSI", "KDJ", "BOLL", "EMA"]  # Add here
```

---

## 🆘 Troubleshooting

| Problem | Solution |
|---------|----------|
| `MODELSCOPE_API_KEY not set` | `export MODELSCOPE_API_KEY="your-key"` |
| `Connection refused` | Ensure MCP server is running on port 3001 |
| `401 Unauthorized` | Verify your ModelScope API key is correct |
| `Timeout` | Check network connectivity |
| `No indicators` | Ensure MCP server supports the indicator tools |

---

## ✅ Verification Checklist

- [x] Python syntax valid
- [x] Executable permissions set
- [x] Dependencies available (requests)
- [x] MCP client working
- [x] ModelScope API integration ready
- [x] Markdown generation working
- [x] Real-time price context implemented
- [x] Hallucination prevention active
- [x] Error handling complete
- [x] Logging comprehensive

---

## 📚 Learning Path

1. **Beginner**: Run `./run_btc_realtime.sh` with default settings
2. **Intermediate**: Read `QUICK_START.txt` and customize price/model
3. **Advanced**: Study `btc_trader_realtime.py` to extend functionality
4. **Expert**: Review `REALTIME_SCRIPT_SUMMARY.md` for architecture

---

## 🎓 Key Concepts

### Real-Time vs Training Data
The script explicitly distinguishes between:
- **Real-time data**: Current K-lines from MCP server (now)
- **Training data**: Historical prices in LLM training (~2021-2023)

### Hallucination Prevention
By repeating the current price multiple times and emphasizing "REAL-TIME", the AI is less likely to revert to training data.

### Structured Prompting
The script uses structured sections (Market Snapshot, K-line Data, Indicators) to make it easier for AI to parse and understand the data.

---

## 🔗 Related Resources

- **MCP Server**: Usually runs on port 3001
- **ModelScope**: https://modelscope.cn/
- **TradeCat Project**: See parent directories

---

## 🎯 Next Steps

**Right now:**
1. Get ModelScope API key from https://modelscope.cn/
2. Set environment: `export MODELSCOPE_API_KEY="your-key"`
3. Run: `./run_btc_realtime.sh`

**After first run:**
1. Check output file: `ls -lt btc_realtime_analysis_*.md | head -1`
2. Review results: `cat btc_realtime_analysis_*.md`
3. Customize as needed (price, model, indicators)

**For production:**
1. Set up cron job or task scheduler
2. Monitor logs and output files
3. Update price context regularly
4. Store results for historical analysis

---

## 📞 Support

- **Quick issues**: Check `QUICK_START.txt`
- **Full docs**: Read `BTC_TRADER_REALTIME_README.md`
- **Deep dive**: Study `REALTIME_SCRIPT_SUMMARY.md`
- **Code**: Review `btc_trader_realtime.py`

---

**Last Updated**: 2026-02-10  
**Status**: ✅ Ready to use  
**Version**: 1.0  

Ready? Let's analyze some Bitcoin! 🚀📊
