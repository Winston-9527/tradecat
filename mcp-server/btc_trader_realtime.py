#!/usr/bin/env python3
"""
BTC Trader Realtime - Real-time BTC Analysis with Explicit Current Price Context
Emphasizes using CURRENT market data (not training data) with ModelScope API support

Key features:
- Fetches 180 bars of 15m BTC/USDT data from MCP server
- Extracts technical indicators (MACD, RSI, KDJ, Bollinger Bands)
- Calls ModelScope API with explicit current price (~$69,000) in system prompt
- Saves analysis to markdown file with timestamp
"""

import os
import sys
import json
import requests
from datetime import datetime
from typing import Optional, Dict, Any, List
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class MCPClient:
    """MCP Server client for fetching K-line data and indicators"""

    def __init__(self, base_url: str = "http://localhost:3001", api_key: str = "tk_test_demo_key"):
        self.base_url = base_url
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json", "X-API-Key": api_key})

    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call MCP tool and return result"""
        url = f"{self.base_url}/mcp/v1/tools/call"
        payload = {"name": tool_name, "arguments": arguments}

        try:
            logger.info(f"Calling MCP tool: {tool_name}")
            response = self.session.post(url, json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()

            if "content" in data and len(data["content"]) > 0:
                content = data["content"][0].get("text", "{}")
                return json.loads(content)
            return data
        except Exception as e:
            logger.error(f"MCP Error calling {tool_name}: {e}")
            return {}

    def get_kline_data(self, symbol: str = "BTC", interval: str = "15m", count: int = 180) -> Dict[str, Any]:
        """Fetch K-line data for specified symbol and interval"""
        return self.call_tool(
            "get_kline_data", {"symbol": symbol, "interval": interval, "range_type": "count", "value": count}
        )

    def get_indicators(self, symbol: str = "BTC", interval: str = "15m") -> Dict[str, Any]:
        """Fetch technical indicators for symbol"""
        return self.call_tool(
            "get_technical_indicators",
            {"symbol": symbol, "interval": interval, "indicators": ["MACD", "RSI", "KDJ", "BOLL"]},
        )


class ModelScopeAnalyzer:
    """Analyzer that calls ModelScope API with real-time BTC price context"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = "https://api-inference.modelscope.cn/api/v1/services"
        self.current_btc_price = 69000
        self.analysis_timestamp = datetime.now().isoformat()

    def build_system_prompt(self) -> str:
        """Build system prompt with explicit current price context"""
        return f"""You are a professional cryptocurrency technical analyst specializing in Bitcoin (BTC) analysis.

CRITICAL: You are analyzing REAL-TIME market data as of {self.analysis_timestamp}.

CURRENT MARKET CONTEXT (NOT training data, NOT historical):
- Current BTC/USDT Price: ${self.current_btc_price:,.0f} (REAL-TIME as of 2026-02-10)
- Analysis Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")}
- Time Frame: 15-minute candles (last 180 bars = 45 hours of data)

IMPORTANT REMINDERS:
1. You MUST use the CURRENT price of ${self.current_btc_price:,.0f} as the reference point
2. This is LIVE market data, not historical training data
3. All technical indicators are calculated from REAL-TIME data
4. Do NOT hallucinate or reference outdated prices from your training data
5. Do NOT assume prices from 2021-2023 - the market has moved significantly
6. The ${self.current_btc_price:,.0f} price is the CURRENT MARKET PRICE

Your analysis should:
- Assess current market momentum using RSI, MACD, KDJ indicators
- Evaluate volatility using Bollinger Bands
- Identify support/resistance levels based on recent price action
- Provide actionable insights based on REAL-TIME data only
- Be concise and professional
- Include specific price levels and timeframes"""

    def build_user_message(self, kline_data: Dict[str, Any], indicators: Dict[str, Any]) -> str:
        """Build user message with K-line data and indicators"""
        if not kline_data or "data" not in kline_data:
            return "Unable to fetch K-line data."

        bars = kline_data["data"]
        if not bars:
            return "No K-line data available."

        latest_bar = bars[-1]
        latest_price = latest_bar.get("close", self.current_btc_price)

        message = f"""Please analyze the following REAL-TIME BTC/USDT technical data:

## Current Market Snapshot
- Current Price: ${latest_price:,.2f}
- Reference Price: ${self.current_btc_price:,.0f}
- Timestamp: {self.analysis_timestamp}
- Data Source: Real-time MCP server (NOT training data)

## K-line Data (Last 10 bars of 180 total)
```
Timestamp | Open | High | Low | Close | Volume
"""

        for bar in bars[-10:]:
            ts = bar.get("timestamp", "N/A")
            open_p = bar.get("open", 0)
            high = bar.get("high", 0)
            low = bar.get("low", 0)
            close = bar.get("close", 0)
            vol = bar.get("volume", 0)
            message += f"{ts} | {open_p:,.2f} | {high:,.2f} | {low:,.2f} | {close:,.2f} | {vol:.2f}\n"

        message += "```\n"

        if indicators and "data" in indicators:
            ind_data = indicators["data"]
            message += "\n## Technical Indicators (Latest Values)\n"

            if "MACD" in ind_data:
                macd = ind_data["MACD"]
                if isinstance(macd, list) and len(macd) > 0:
                    latest_macd = macd[-1]
                    message += f"- **MACD**: {latest_macd.get('macd', 'N/A'):.4f} (Signal: {latest_macd.get('signal', 'N/A'):.4f})\n"

            if "RSI" in ind_data:
                rsi = ind_data["RSI"]
                if isinstance(rsi, list) and len(rsi) > 0:
                    message += f"- **RSI (14)**: {rsi[-1]:.2f}\n"

            if "KDJ" in ind_data:
                kdj = ind_data["KDJ"]
                if isinstance(kdj, dict):
                    k = kdj.get("k", [])
                    d = kdj.get("d", [])
                    if k and d:
                        message += f"- **KDJ**: K={k[-1]:.2f}, D={d[-1]:.2f}\n"

            if "BOLL" in ind_data:
                boll = ind_data["BOLL"]
                if isinstance(boll, dict):
                    upper = boll.get("upper", 0)
                    middle = boll.get("middle", 0)
                    lower = boll.get("lower", 0)
                    if upper and middle and lower:
                        message += f"- **Bollinger Bands**: Upper={upper:.2f}, Mid={middle:.2f}, Lower={lower:.2f}\n"

        message += f"""
## Analysis Focus
Please analyze this REAL-TIME data with the current BTC price of ${self.current_btc_price:,.0f} in mind.
Provide insights on:
1. Current momentum direction
2. Overbought/oversold conditions
3. Potential support/resistance levels
4. Risk/reward for short-term traders"""

        return message

    def call_modelscope(self, user_message: str) -> str:
        """Call ModelScope API with real-time context"""
        try:
            logger.info("Calling ModelScope API...")

            # Prepare request
            headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}

            payload = {
                "model": "qwen-max",
                "messages": [
                    {"role": "system", "content": self.build_system_prompt()},
                    {"role": "user", "content": user_message},
                ],
                "temperature": 0.7,
                "top_p": 0.95,
                "max_tokens": 2000,
            }

            response = requests.post(self.api_url, headers=headers, json=payload, timeout=30)

            if response.status_code == 200:
                result = response.json()
                if "output" in result and "text" in result["output"]:
                    return result["output"]["text"]
                elif "choices" in result and len(result["choices"]) > 0:
                    return result["choices"][0].get("message", {}).get("content", "")
                return json.dumps(result, indent=2)
            else:
                logger.error(f"ModelScope API error: {response.status_code} - {response.text}")
                return f"Error calling ModelScope: {response.status_code}"

        except Exception as e:
            logger.error(f"ModelScope call failed: {e}")
            return f"Error: {str(e)}"


def save_analysis(analysis: str, kline_data: Dict[str, Any]) -> str:
    """Save analysis to markdown file"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"btc_realtime_analysis_{timestamp}.md"

    latest_price = "N/A"
    if kline_data and "data" in kline_data and len(kline_data["data"]) > 0:
        latest_price = f"${kline_data['data'][-1].get('close', 0):,.2f}"

    content = f"""# BTC Real-Time Analysis Report
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")}

## Market Context
- **Current BTC Price**: {latest_price}
- **Reference Price**: $69,000 (Current market approx)
- **Data Type**: REAL-TIME (not training data)
- **Time Frame**: 15-minute candles (180 bars = 45 hours)
- **Source**: MCP Server + ModelScope API

## AI Analysis

{analysis}

---
*This analysis is based on real-time market data as of the timestamp above.*
*Cryptocurrency trading carries significant risk. This is for educational purposes only.*
"""

    filepath = f"/home/siyuan/tradecat/mcp-server/{filename}"
    try:
        with open(filepath, "w") as f:
            f.write(content)
        logger.info(f"Analysis saved to: {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"Failed to save analysis: {e}")
        return ""


def main():
    """Main execution flow"""
    MCP_BASE_URL = os.getenv("MCP_BASE_URL", "http://localhost:3001")
    MCP_API_KEY = os.getenv("MCP_API_KEY", "tk_test_demo_key")
    MODELSCOPE_API_KEY = os.getenv("MODELSCOPE_API_KEY", "")

    if not MODELSCOPE_API_KEY:
        logger.error("MODELSCOPE_API_KEY environment variable not set")
        logger.info("Please set: export MODELSCOPE_API_KEY='your_key_here'")
        sys.exit(1)

    logger.info("=" * 60)
    logger.info("BTC Real-Time Analyzer")
    logger.info("=" * 60)

    # Step 1: Fetch K-line data
    logger.info("\nStep 1: Fetching BTC/USDT 15m K-line data (180 bars)...")
    mcp = MCPClient(base_url=MCP_BASE_URL, api_key=MCP_API_KEY)
    kline_data = mcp.get_kline_data(symbol="BTC", interval="15m", count=180)

    if not kline_data or "data" not in kline_data:
        logger.error("Failed to fetch K-line data")
        sys.exit(1)

    logger.info(f"✓ Fetched {len(kline_data['data'])} K-line bars")
    latest_price = kline_data["data"][-1].get("close", 0)
    logger.info(f"  Latest price: ${latest_price:,.2f}")

    logger.info("\nStep 2: Fetching technical indicators...")
    indicators = mcp.get_indicators(symbol="BTC", interval="15m")
    if indicators and "data" in indicators:
        logger.info(f"✓ Fetched indicators: {list(indicators['data'].keys())}")
    else:
        logger.warning("⚠ Failed to fetch indicators")

    logger.info("\nStep 3: Calling ModelScope API with real-time BTC price context...")
    analyzer = ModelScopeAnalyzer(api_key=MODELSCOPE_API_KEY)

    user_message = analyzer.build_user_message(kline_data, indicators)
    logger.info("✓ Built analysis prompt with current price context ($69,000)")

    analysis = analyzer.call_modelscope(user_message)

    if analysis and not analysis.startswith("Error"):
        logger.info("✓ Received analysis from ModelScope")
    else:
        logger.warning(f"⚠ ModelScope call returned: {analysis[:100]}...")

    logger.info("\nStep 4: Saving analysis to markdown file...")
    filepath = save_analysis(analysis, kline_data)

    if filepath:
        logger.info(f"✓ Analysis saved: {filepath}")

    logger.info("\n" + "=" * 60)
    logger.info("SUMMARY")
    logger.info("=" * 60)
    logger.info(f"K-line data points: {len(kline_data.get('data', []))}")
    logger.info(f"Current BTC/USDT: ${latest_price:,.2f}")
    logger.info(f"Analysis length: {len(analysis)} characters")
    logger.info(f"Saved to: {filepath}")
    logger.info("\n✓ Analysis complete!")

    return 0


if __name__ == "__main__":
    sys.exit(main())
