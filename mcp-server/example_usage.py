#!/usr/bin/env python3
"""
Example usage of BTC Trader v2 with different AI providers
"""

import os
import sys
from btc_trader_v2 import BTCTrader

if __name__ == "__main__":
    print("=" * 70)
    print("BTC Trader v2 - Multi-AI Provider Example")
    print("=" * 70)

    print("\n✅ Configuration from environment variables:")
    print(f"  AI Provider: {os.getenv('AI_PROVIDER', 'Not set')}")
    print(f"  AI Model: {os.getenv('AI_MODEL', 'Not set')}")
    print(f"  Trading Symbol: {os.getenv('TRADING_SYMBOL', 'BTCUSDT')}")
    print(f"  Trading Interval: {os.getenv('TRADING_INTERVAL', '15m')}")
    print(f"  K-line Count: {os.getenv('KLINE_COUNT', '180')}")

    if not os.getenv("AI_API_KEY"):
        print("\n❌ Error: AI_API_KEY environment variable not set")
        print("\nQuick setup examples:")
        print("\n1. OpenAI:")
        print("   export AI_PROVIDER=openai")
        print("   export AI_MODEL=gpt-4")
        print("   export AI_API_KEY=sk-...")

        print("\n2. Google Gemini:")
        print("   export AI_PROVIDER=google")
        print("   export AI_MODEL=gemini-pro")
        print("   export AI_API_KEY=AIzaSy...")

        print("\n3. Anthropic Claude:")
        print("   export AI_PROVIDER=anthropic")
        print("   export AI_MODEL=claude-3-opus-20240229")
        print("   export AI_API_KEY=sk-ant-...")

        print("\n4. DeepSeek:")
        print("   export AI_PROVIDER=deepseek")
        print("   export AI_MODEL=deepseek-chat")
        print("   export AI_API_KEY=sk-...")

        print("\n5. OpenAI Compatible (e.g., Ollama, LM Studio):")
        print("   export AI_PROVIDER=openai_compatible")
        print("   export AI_MODEL=llama2")
        print("   export AI_API_KEY=sk-...")
        print("   export AI_BASE_URL=http://localhost:8000/v1")

        sys.exit(1)

    print("\n🚀 Starting analysis...")
    trader = BTCTrader()
    trader.run()
    print("\n✅ Done!")
