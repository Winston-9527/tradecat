#!/bin/bash
# Quick start script for btc_trader_realtime.py
# Sets up environment and runs the analyzer

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

echo "🚀 BTC Realtime Trader Starter"
echo "=============================="
echo ""

# Check if MODELSCOPE_API_KEY is set
if [ -z "$MODELSCOPE_API_KEY" ]; then
    echo "❌ Error: MODELSCOPE_API_KEY environment variable not set"
    echo ""
    echo "Please set your ModelScope API key:"
    echo "  export MODELSCOPE_API_KEY='your-modelscope-api-key'"
    echo ""
    exit 1
fi

# Check if MCP server is running
echo "🔍 Checking MCP server connection..."
MCP_URL="${MCP_BASE_URL:-http://localhost:3001}"
if ! curl -s "$MCP_URL/health" > /dev/null 2>&1; then
    echo "⚠️  Warning: MCP server not responding at $MCP_URL"
    echo "   Make sure MCP server is running before continuing"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "✓ MCP server is running"
fi

echo ""
echo "📊 Environment Configuration:"
echo "  MCP_BASE_URL: ${MCP_BASE_URL:-http://localhost:3001}"
echo "  MCP_API_KEY: ${MCP_API_KEY:-tk_test_demo_key}"
echo "  MODELSCOPE_API_KEY: [SET]"
echo ""

echo "🔄 Running BTC Realtime Analyzer..."
echo "======================================"
echo ""

# Run the script
python3 "$SCRIPT_DIR/btc_trader_realtime.py"

echo ""
echo "📝 Check output markdown files in: $SCRIPT_DIR"
ls -lt "$SCRIPT_DIR"/btc_realtime_analysis_*.md 2>/dev/null | head -5 || echo "No analysis files found yet"
