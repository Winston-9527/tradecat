#!/usr/bin/env python3
import os
import requests
import json
from datetime import datetime

MCP_BASE_URL = os.getenv("MCP_BASE_URL", "http://localhost:3001")
MCP_API_KEY = os.getenv("MCP_API_KEY", "tk_test_demo_key")
AI_PROVIDER = os.getenv("AI_PROVIDER", "openai")
AI_API_KEY = os.getenv("AI_API_KEY", "")
AI_MODEL = os.getenv("AI_MODEL", "gpt-4o-mini")
AI_BASE_URL = os.getenv("AI_BASE_URL", "")
SYMBOL = os.getenv("TRADING_SYMBOL", "BTCUSDT")
INTERVAL = os.getenv("TRADING_INTERVAL", "15m")
KLINE_COUNT = int(os.getenv("KLINE_COUNT", "180"))

def call_mcp_tool(tool_name, arguments):
    url = f"{MCP_BASE_URL}/mcp/v1/tools/call"
    headers = {"Content-Type": "application/json", "X-API-Key": MCP_API_KEY}
    payload = {"name": tool_name, "arguments": arguments}
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        if "content" in data and len(data["content"]) > 0:
            return json.loads(data["content"][0]["text"])
        return data
    except Exception as e:
        print(f"MCP Error: {e}")
        return {}

def get_kline_data(symbol, interval, value=180):
    return call_mcp_tool("get_kline_data", {"symbol": symbol, "interval": interval, "range_type": "count", "value": value})

def get_indicators(symbol, interval):
    return call_mcp_tool("get_technical_indicators", {"symbol": symbol, "interval": interval, "indicators": ["MACD", "RSI", "KDJ", "BOLL"]})

class AIProvider:
    def __init__(self, provider, api_key, model, base_url=""):
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.base_url = base_url or self._get_default_url()
    
    def _get_default_url(self):
        urls = {"openai": "https://api.openai.com/v1", "deepseek": "https://api.deepseek.com/v1"}
        return urls.get(self.provider, "")
    
    def chat(self, messages, temperature=0.7):
        if not self.api_key:
            return "Error: AI_API_KEY not set"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {"model": self.model, "messages": messages, "temperature": temperature, "max_tokens": 2000}
        resp = requests.post(f"{self.base_url}/chat/completions", headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]

def main():
    print("=" * 70)
    print("TradeCat BTC Trading Analyst")
    print("=" * 70)
    print(f"\nConfig: {SYMBOL} {KLINE_COUNT} bars of {INTERVAL}")
    print(f"AI: {AI_PROVIDER} / {AI_MODEL}")
    
    if not AI_API_KEY:
        print("\nWarning: AI_API_KEY not set. Set with: export AI_API_KEY='your-key'")
        print("Supported: AI_PROVIDER=(openai|deepseek|anthropic)")
        return
    
    print(f"\nFetching {SYMBOL} data...")
    kline = get_kline_data(SYMBOL, INTERVAL, KLINE_COUNT)
    indicators = get_indicators(SYMBOL, INTERVAL)
    
    summary = kline.get("summary", {})
    print(f"Data: {summary.get('count', 0)} bars, Price change: {summary.get('price_change', 0):.2f}%")
    
    ai = AIProvider(AI_PROVIDER, AI_API_KEY, AI_MODEL, AI_BASE_URL)
    
    system_msg = """You are a professional crypto trading analyst. Based on K-line data and technical indicators, provide:
1. Trend analysis (bullish/bearish/sideways)
2. Key support/resistance levels
3. Technical indicator signals
4. Trading recommendation (long/short/hold)
5. Entry, stop-loss, and take-profit levels
6. Risk rating (1-5 stars)

Answer in Chinese with clear formatting."""
    
    user_msg = f"""Analyze {SYMBOL} {INTERVAL} data:
K-line Summary:
- Period: {summary.get('start_time')} to {summary.get('end_time')}
- Bars: {summary.get('count')}
- Price Change: {summary.get('price_change', 0):.2f}%
- High: {summary.get('max_price')}, Low: {summary.get('min_price')}

Indicators: {json.dumps(indicators.get('indicators', {}), ensure_ascii=False)}

Provide complete trading analysis."""
    
    print(f"\nCalling {AI_PROVIDER} AI...")
    analysis = ai.chat([{"role": "system", "content": system_msg}, {"role": "user", "content": user_msg}], temperature=0.5)
    
    print("\n" + "=" * 70)
    print("AI Trading Analysis Report")
    print("=" * 70)
    print(analysis)
    
    report_file = f"btc_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    with open(report_file, "w", encoding="utf-8") as f:
        f.write(f"# BTC Analysis Report\n\n**Time:** {datetime.now().isoformat()}\n**AI:** {AI_PROVIDER}/{AI_MODEL}\n\n{analysis}")
    print(f"\nReport saved: {report_file}")

if __name__ == "__main__":
    main()
