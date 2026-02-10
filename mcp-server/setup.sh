#!/bin/bash

set -e

echo "========================================="
echo "BTC Trader v2 - Setup Script"
echo "========================================="

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo ""
echo "✅ Step 1: Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Step 2: Verifying Python syntax..."
python3 -m py_compile btc_trader_v2.py
python3 -m py_compile example_usage.py

echo ""
echo "✅ Step 3: Making scripts executable..."
chmod +x btc_trader_v2.py
chmod +x example_usage.py

echo ""
echo "========================================="
echo "✅ Installation Complete!"
echo "========================================="
echo ""
echo "📖 Next steps:"
echo ""
echo "1. Choose an AI provider and get API key"
echo "   - OpenAI: https://platform.openai.com/api-keys"
echo "   - Google Gemini: https://ai.google.dev/"
echo "   - Anthropic Claude: https://console.anthropic.com/"
echo "   - DeepSeek: https://platform.deepseek.com/"
echo ""
echo "2. Set environment variables:"
echo "   export AI_PROVIDER=openai              # or google, anthropic, deepseek"
echo "   export AI_MODEL=gpt-4                  # model name"
echo "   export AI_API_KEY=sk-...              # your API key"
echo ""
echo "3. Run the analysis:"
echo "   python3 btc_trader_v2.py"
echo ""
echo "   Or use the example script:"
echo "   python3 example_usage.py"
echo ""
echo "📚 For more info, see BTC_TRADER_README.md"
echo ""
