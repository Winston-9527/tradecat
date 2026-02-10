#!/usr/bin/env python3
"""
BTC Trader v2 - Configuration Verification & Test Script
Validates setup and provider configuration
"""

import os
import sys


def check_dependencies():
    print("🔍 Checking dependencies...")
    try:
        import requests

        print("  ✅ requests")
        import urllib3

        print("  ✅ urllib3")
        return True
    except ImportError as e:
        print(f"  ❌ Missing: {e}")
        return False


def check_env_vars():
    print("\n🔍 Checking environment variables...")
    required = {
        "AI_PROVIDER": ["openai", "google", "anthropic", "deepseek", "openai_compatible"],
        "AI_API_KEY": None,
        "AI_MODEL": None,
    }

    results = {}
    for var, valid_values in required.items():
        value = os.getenv(var)
        if not value:
            print(f"  ❌ {var}: NOT SET")
            results[var] = False
        else:
            if valid_values and value not in valid_values:
                print(f"  ⚠️  {var}: {value} (unexpected, but may be valid)")
            else:
                print(f"  ✅ {var}: {value if var != 'AI_API_KEY' else '***'}")
            results[var] = True

    # Check optional vars
    optional = ["AI_BASE_URL", "TRADING_SYMBOL", "TRADING_INTERVAL", "KLINE_COUNT"]
    print("\n  Optional variables:")
    for var in optional:
        value = os.getenv(var)
        if value:
            print(f"    ✅ {var}: {value}")
        else:
            print(f"    ℹ️  {var}: (using default)")

    return all(results.values())


def check_provider_config():
    print("\n🔍 Checking provider configuration...")
    provider = os.getenv("AI_PROVIDER", "").lower()
    api_key = os.getenv("AI_API_KEY", "")
    model = os.getenv("AI_MODEL", "")
    base_url = os.getenv("AI_BASE_URL", "")

    if not provider:
        print("  ❌ AI_PROVIDER not set")
        return False

    if not api_key:
        print("  ❌ AI_API_KEY not set")
        return False

    if not model:
        print("  ❌ AI_MODEL not set")
        return False

    if provider == "openai_compatible" and not base_url:
        print("  ❌ AI_BASE_URL required for openai_compatible provider")
        return False

    print(f"  ✅ Provider configuration valid")
    return True


def check_script_imports():
    print("\n🔍 Checking script imports...")
    try:
        from btc_trader_v2 import (
            BTCTrader,
            OpenAICompatibleProvider,
            GeminiProvider,
            AnthropicProvider,
            AIProvider,
        )

        print("  ✅ BTCTrader")
        print("  ✅ OpenAICompatibleProvider")
        print("  ✅ GeminiProvider")
        print("  ✅ AnthropicProvider")
        print("  ✅ AIProvider")
        return True
    except ImportError as e:
        print(f"  ❌ Import error: {e}")
        return False


def test_provider_init():
    print("\n🔍 Testing provider initialization...")
    try:
        from btc_trader_v2 import BTCTrader

        if not os.getenv("AI_API_KEY"):
            print("  ⚠️  Skipping (AI_API_KEY not set)")
            return True

        trader = BTCTrader()
        print(f"  ✅ Provider initialized: {trader.provider.__class__.__name__}")
        print(f"  ✅ Symbol: {trader.symbol}")
        print(f"  ✅ Interval: {trader.interval}")
        print(f"  ✅ K-line count: {trader.kline_count}")
        return True
    except Exception as e:
        print(f"  ❌ Initialization error: {e}")
        return False


def test_data_fetching():
    print("\n🔍 Testing data fetching...")
    try:
        from btc_trader_v2 import BTCTrader

        trader = BTCTrader()

        klines = trader.fetch_klines()
        print(f"  ✅ Fetched {len(klines)} K-lines")

        indicators = trader.fetch_indicators()
        print(f"  ✅ Fetched indicators (RSI: {indicators.rsi})")

        return True
    except Exception as e:
        print(f"  ❌ Data fetching error: {e}")
        return False


def print_quick_setup():
    print("\n" + "=" * 60)
    print("⚡ QUICK SETUP (if not configured)")
    print("=" * 60)

    examples = {
        "OpenAI": [
            "export AI_PROVIDER=openai",
            "export AI_MODEL=gpt-4",
            "export AI_API_KEY=sk-your-api-key",
        ],
        "Google Gemini": [
            "export AI_PROVIDER=google",
            "export AI_MODEL=gemini-pro",
            "export AI_API_KEY=AIzaSy_your_key",
        ],
        "Anthropic Claude": [
            "export AI_PROVIDER=anthropic",
            "export AI_MODEL=claude-3-opus-20240229",
            "export AI_API_KEY=sk-ant-your-key",
        ],
        "DeepSeek": [
            "export AI_PROVIDER=deepseek",
            "export AI_MODEL=deepseek-chat",
            "export AI_API_KEY=sk-your-key",
        ],
        "Ollama (Self-hosted)": [
            "export AI_PROVIDER=openai_compatible",
            "export AI_MODEL=llama2",
            "export AI_BASE_URL=http://localhost:11434/v1",
        ],
    }

    for provider, commands in examples.items():
        print(f"\n{provider}:")
        for cmd in commands:
            print(f"  {cmd}")

    print("\nThen run:")
    print("  python3 btc_trader_v2.py")
    print("=" * 60)


def main():
    print("=" * 60)
    print("BTC Trader v2 - Configuration Verification")
    print("=" * 60)

    checks = [
        ("Dependencies", check_dependencies()),
        ("Environment Variables", check_env_vars()),
        ("Provider Configuration", check_provider_config()),
        ("Script Imports", check_script_imports()),
        ("Provider Initialization", test_provider_init()),
        ("Data Fetching", test_data_fetching()),
    ]

    print("\n" + "=" * 60)
    print("📊 Verification Summary")
    print("=" * 60)

    passed = 0
    for name, result in checks:
        status = "✅ PASS" if result else "⚠️  WARN/SKIP"
        print(f"{status}: {name}")
        if result:
            passed += 1

    print(f"\n{passed}/{len(checks)} checks passed")

    if not os.getenv("AI_API_KEY"):
        print_quick_setup()
        print("\n📖 For more info: cat BTC_TRADER_README.md")
        print("📋 Quick commands: cat QUICK_REFERENCE.md")
    else:
        print("\n✅ Setup looks good! You can now run:")
        print("   python3 btc_trader_v2.py")

    print("=" * 60)

    return passed == len(checks)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
