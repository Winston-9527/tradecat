#!/bin/bash

# BTC Trader Fixed - Usage Examples
# Run these commands from /home/siyuan/tradecat/mcp-server

echo "=========================================="
echo "BTC Trader Fixed - Usage Examples"
echo "=========================================="
echo ""

# Example 1: Basic usage with defaults
echo "Example 1: Basic usage (MCP server required at localhost:3001)"
echo "Command:"
echo "  python3 btc_trader_fixed.py"
echo ""

# Example 2: Custom MCP server
echo "Example 2: Custom MCP server"
echo "Command:"
echo "  MCP_BASE_URL=http://your-server:3001 python3 btc_trader_fixed.py"
echo ""

# Example 3: Analyze different symbol
echo "Example 3: Analyze ETH instead of BTC"
echo "Command:"
echo "  SYMBOL=ETHUSDT python3 btc_trader_fixed.py"
echo ""

# Example 4: With AI analysis enabled
echo "Example 4: With AI analysis (ModelScope API key required)"
echo "Command:"
echo "  AI_API_KEY=your_modelscope_key python3 btc_trader_fixed.py"
echo ""

# Example 5: All custom parameters
echo "Example 5: All custom parameters"
echo "Command:"
cat << 'EXAMPLE'
export MCP_BASE_URL="http://localhost:3001"
export MCP_API_KEY="tk_test_demo_key"
export AI_API_KEY="sk-your-modelscope-key"
export AI_MODEL="deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B"
export SYMBOL="BTCUSDT"
export INTERVAL="15m"
export KLINE_COUNT="180"
python3 btc_trader_fixed.py
EXAMPLE
echo ""

# Example 6: Different interval
echo "Example 6: Analyze with 1h interval instead of 15m"
echo "Command:"
echo "  INTERVAL=1h KLINE_COUNT=100 python3 btc_trader_fixed.py"
echo ""

# Example 7: Run without AI (fallback to data-driven analysis)
echo "Example 7: Run without AI (no API key needed)"
echo "Command:"
echo "  python3 btc_trader_fixed.py"
echo "(Works without AI_API_KEY - falls back to data-driven analysis)"
echo ""

# Example 8: Check MCP server health first
echo "Example 8: Verify MCP server is running"
echo "Command:"
echo "  curl http://localhost:3001/health"
echo ""

# Example 9: Run with longer timeout
echo "Example 9: Increase timeout for slower networks"
echo "Command:"
echo "  MCP_TIMEOUT=60 python3 btc_trader_fixed.py"
echo ""

# Example 10: Batch analysis of multiple symbols
echo "Example 10: Analyze multiple symbols in sequence"
echo "Command:"
cat << 'EXAMPLE'
for symbol in BTCUSDT ETHUSDT BNBUSDT SOLUSDT; do
  echo "Analyzing $symbol..."
  SYMBOL=$symbol python3 btc_trader_fixed.py
  echo ""
  sleep 2
done
EXAMPLE
echo ""

echo "=========================================="
echo "Expected Output Structure:"
echo "=========================================="
echo ""
echo "✓ Real MCP data fetched: YES"
echo "✓ Real current price: $69,245.50"
echo "✓ Klines received: 180"
echo "✓ Mock data used: NO"
echo ""
echo "=========================================="
