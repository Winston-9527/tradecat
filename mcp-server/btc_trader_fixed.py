#!/usr/bin/env python3
"""
BTC Trader - Real-time MCP integration with AI analysis.

Fetches actual BTC data from MCP server and uses real-time price in AI prompts.
Key difference from old script: Uses real klines data, not mocked base_price=42000.
"""

import os
import sys
import json
import time
import logging
from typing import Optional, Any
from dataclasses import dataclass

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


@dataclass
class MCPConfig:
    """MCP Server configuration."""

    base_url: str = "http://localhost:3001"
    api_key: str = "tk_test_demo_key"
    timeout: int = 30
    max_retries: int = 3
    retry_backoff: float = 1.5


@dataclass
class AIConfig:
    """AI API configuration."""

    base_url: str = "https://api-inference.modelscope.cn/v1"
    api_key: str = ""
    model: str = "deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B"
    timeout: int = 60
    max_retries: int = 2


@dataclass
class DataConfig:
    """Data fetch configuration."""

    symbol: str = "BTCUSDT"
    interval: str = "15m"
    kline_count: int = 180


class MCPClient:
    """Client for MCP Server communication."""

    def __init__(self, config: MCPConfig):
        self.config = config
        self.session = self._create_session()

    def _create_session(self) -> requests.Session:
        """Create requests session with retry strategy."""
        session = requests.Session()
        retry_strategy = Retry(
            total=self.config.max_retries,
            backoff_factor=self.config.retry_backoff,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["POST", "GET"],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        return session

    def call_tool(self, tool_name: str, tool_input: dict) -> dict:
        """Call MCP tool and return result."""
        url = f"{self.config.base_url}/mcp/v1/tools/call"

        payload = {"name": tool_name, "arguments": tool_input}

        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {self.config.api_key}"}

        logger.info(f"Calling MCP tool: {tool_name} with input: {tool_input}")

        try:
            response = self.session.post(url, json=payload, headers=headers, timeout=self.config.timeout)
            response.raise_for_status()

            result = response.json()
            logger.info(f"MCP tool response received for {tool_name}")
            return result

        except requests.exceptions.Timeout:
            logger.error(f"Timeout calling MCP tool {tool_name}")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Error calling MCP tool {tool_name}: {e}")
            raise

    def get_kline_data(self, symbol: str, interval: str, limit: int) -> dict:
        """Fetch kline data from MCP server."""
        tool_input = {"symbol": symbol, "interval": interval, "range_type": "count", "value": limit}
        return self.call_tool("get_kline_data", tool_input)

    def get_technical_indicators(self, symbol: str, interval: str) -> dict:
        """Calculate technical indicators from kline data."""
        tool_input = {"symbol": symbol, "interval": interval}
        return self.call_tool("get_technical_indicators", tool_input)

    def close(self):
        """Close the session."""
        self.session.close()


class AIAnalyzer:
    """AI-based market analysis."""

    def __init__(self, config: AIConfig):
        self.config = config
        self.session = self._create_session()

    def _create_session(self) -> requests.Session:
        """Create requests session with retry strategy."""
        session = requests.Session()
        retry_strategy = Retry(
            total=self.config.max_retries, backoff_factor=1.0, status_forcelist=[429, 500, 502, 503, 504]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        return session

    def analyze(self, symbol: str, current_price: float, klines: list, indicators: dict) -> str:
        """Analyze market using AI."""
        if not self.config.api_key:
            logger.warning("AI_API_KEY not set, returning analysis based on data only")
            return self._fallback_analysis(symbol, current_price, indicators)

        # Build strong prompt emphasizing real-time data
        system_prompt = f"""You are a professional crypto trader analyzing {symbol}.

CRITICAL INSTRUCTION: Use the CURRENT REAL-TIME price provided below, NOT training data.
Current BTC price is ${current_price:,.2f} - this is the ACTUAL market price RIGHT NOW.

Analyze the provided technical indicators and kline data to:
1. Identify current market trend (uptrend, downtrend, sideways)
2. Assess support/resistance levels
3. Provide trading recommendation (BUY, SELL, HOLD)
4. Estimate next price movement direction and magnitude

Base your analysis ONLY on the real-time data provided, not on historical training knowledge."""

        user_message = f"""Analyze {symbol} with the following real-time data:

Current Price: ${current_price:,.2f}
Recent Klines: {len(klines)} candles
Time Interval: 15m

Technical Indicators:
{json.dumps(indicators, indent=2)}

Recent Price Action:
- Open: ${klines[-1].get("open", 0):,.2f}
- High: ${klines[-1].get("high", 0):,.2f}
- Low: ${klines[-1].get("low", 0):,.2f}
- Close: ${klines[-1].get("close", 0):,.2f}

Provide a brief, actionable trading analysis."""

        try:
            response = self.session.post(
                f"{self.config.base_url}/chat/completions",
                json={
                    "model": self.config.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message},
                    ],
                    "temperature": 0.7,
                    "max_tokens": 500,
                    "top_p": 0.95,
                },
                headers={"Authorization": f"Bearer {self.config.api_key}", "Content-Type": "application/json"},
                timeout=self.config.timeout,
            )
            response.raise_for_status()

            result = response.json()
            if "choices" in result and len(result["choices"]) > 0:
                return result["choices"][0]["message"]["content"]
            else:
                logger.error(f"Unexpected AI response format: {result}")
                return self._fallback_analysis(symbol, current_price, indicators)

        except Exception as e:
            logger.error(f"Error calling AI API: {e}")
            return self._fallback_analysis(symbol, current_price, indicators)

    def _fallback_analysis(self, symbol: str, current_price: float, indicators: dict) -> str:
        """Fallback analysis when AI is unavailable."""
        analysis = f"""
=== {symbol} Analysis (Data-Driven) ===

Current Price: ${current_price:,.2f}

Technical Summary:
"""

        if indicators:
            for key, value in indicators.items():
                if isinstance(value, (int, float)):
                    analysis += f"  {key}: {value:.2f}\n"
                else:
                    analysis += f"  {key}: {value}\n"

        analysis += "\nNote: AI analysis unavailable. This is technical indicator summary only."
        return analysis

    def close(self):
        """Close the session."""
        self.session.close()


def extract_latest_price(klines: list) -> float:
    """Extract latest closing price from klines."""
    if not klines or len(klines) == 0:
        raise ValueError("No kline data available")

    # Kline format: [timestamp, open, high, low, close, volume, ...]
    latest_kline = klines[-1]
    latest_price = float(latest_kline.get("close", 0))  # Close price is at index 4

    logger.info(f"Latest price extracted from klines: ${latest_price:,.2f}")
    return latest_price


def main():
    """Main execution."""
    # Load configuration from environment
    mcp_config = MCPConfig(
        base_url=os.getenv("MCP_BASE_URL", "http://localhost:3001"),
        api_key=os.getenv("MCP_API_KEY", "tk_test_demo_key"),
        timeout=int(os.getenv("MCP_TIMEOUT", "30")),
        max_retries=int(os.getenv("MCP_MAX_RETRIES", "3")),
    )

    ai_config = AIConfig(
        base_url=os.getenv("AI_BASE_URL", "https://api-inference.modelscope.cn/v1"),
        api_key=os.getenv("AI_API_KEY", ""),
        model=os.getenv("AI_MODEL", "deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B"),
        timeout=int(os.getenv("AI_TIMEOUT", "60")),
        max_retries=int(os.getenv("AI_MAX_RETRIES", "2")),
    )

    data_config = DataConfig(
        symbol=os.getenv("SYMBOL", "BTCUSDT"),
        interval=os.getenv("INTERVAL", "15m"),
        kline_count=int(os.getenv("KLINE_COUNT", "180")),
    )

    logger.info("=" * 80)
    logger.info("BTC Trader - Real-time MCP Integration")
    logger.info("=" * 80)
    logger.info(f"MCP Server: {mcp_config.base_url}")
    logger.info(f"Symbol: {data_config.symbol}")
    logger.info(f"Interval: {data_config.interval}")
    logger.info(f"Klines: {data_config.kline_count}")
    logger.info("=" * 80)

    # Initialize clients
    mcp_client = MCPClient(mcp_config)
    ai_analyzer = AIAnalyzer(ai_config)

    try:
        # Step 1: Fetch kline data from MCP server
        logger.info(f"\n[1/3] Fetching kline data for {data_config.symbol}...")
        klines_response = mcp_client.get_kline_data(
            symbol=data_config.symbol, interval=data_config.interval, limit=data_config.kline_count
        )

        # Extract klines from response - handle MCP format
        klines_data = None
        
        # MCP format: {"content": [{"type": "text", "text": "{...}"}]}
        if "content" in klines_response and klines_response["content"]:
            try:
                content_text = klines_response["content"][0].get("text", "{}")
                klines_data = json.loads(content_text)
            except (json.JSONDecodeError, IndexError) as e:
                logger.error(f"Failed to parse MCP response: {e}")
        
        # Try other formats
        elif "result" in klines_response:
            klines_data = klines_response["result"]
        elif "data" in klines_response:
            klines_data = klines_response
        elif isinstance(klines_response, list):
            klines_data = {"data": klines_response}
        
        if not klines_data:
            logger.error("No kline data received from MCP server")
            sys.exit(1)
        
        # Extract klines list and summary
        klines = klines_data.get("data", [])
        summary = klines_data.get("summary", {})

        logger.info(f"✓ Received {len(klines)} klines")

        # Step 2: Extract current price
        logger.info("\n[2/3] Extracting current price...")
        current_price = extract_latest_price(klines)
        logger.info(f"✓ Current {data_config.symbol} price: ${current_price:,.2f}")

        # Verify we have real data (should be ~69000 for BTC, not 42000)
        if data_config.symbol == "BTCUSDT":
            if current_price < 10000 or current_price > 200000:
                logger.warning(f"Warning: Price ${current_price:,.2f} seems unusual for BTC")
            else:
                logger.info(f"✓ Price looks reasonable for BTC (${current_price:,.2f})")

        # Step 3: Calculate technical indicators
        logger.info("\n[3/3] Calculating technical indicators...")
        indicators_response = mcp_client.get_technical_indicators(data_config.symbol, data_config.interval)

        if "result" in indicators_response:
            indicators = indicators_response["result"]
        elif "indicators" in indicators_response:
            indicators = indicators_response["indicators"]
        else:
            indicators = indicators_response

        logger.info("✓ Technical indicators calculated")

        # Step 4: AI Analysis
        logger.info("\n[4/4] Running AI analysis...")
        logger.info("System Prompt: Emphasizing CURRENT REAL-TIME price")

        analysis = ai_analyzer.analyze(
            symbol=data_config.symbol, current_price=current_price, klines=klines, indicators=indicators
        )

        # Output results
        logger.info("\n" + "=" * 80)
        logger.info("ANALYSIS RESULTS")
        logger.info("=" * 80)
        logger.info(f"\nSymbol: {data_config.symbol}")
        logger.info(f"Current Price: ${current_price:,.2f}")
        logger.info(f"Data Points: {len(klines)} × {data_config.interval}")
        logger.info("\n--- AI Analysis ---\n")
        print(analysis)
        logger.info("\n" + "=" * 80)

        # Print summary for verification
        logger.info("\nVerification Summary:")
        logger.info(f"✓ Real MCP data fetched: YES")
        logger.info(f"✓ Real current price: ${current_price:,.2f}")
        logger.info(f"✓ Klines received: {len(klines)}")
        logger.info(f"✓ Mock data used: NO (not using base_price=42000)")

        return 0

    except Exception as e:
        logger.error(f"\nFatal error: {e}", exc_info=True)
        return 1

    finally:
        mcp_client.close()
        ai_analyzer.close()


if __name__ == "__main__":
    sys.exit(main())
