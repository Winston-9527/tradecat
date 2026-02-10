#!/usr/bin/env python3
"""
BTC Trader v2 - Multi-AI Provider Trading Analysis Script
Supports: OpenAI, Google Gemini, Anthropic Claude, DeepSeek, OpenAI-compatible APIs
"""

import os
import sys
import json
import time
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from pathlib import Path
from enum import Enum

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class AIProvider(Enum):
    """Supported AI providers"""

    OPENAI = "openai"
    GOOGLE = "google"
    ANTHROPIC = "anthropic"
    DEEPSEEK = "deepseek"
    OPENAI_COMPATIBLE = "openai_compatible"


@dataclass
class KlineData:
    """K-line data structure"""

    symbol: str
    interval: str
    timestamp: int
    open_price: float
    high_price: float
    low_price: float
    close_price: float
    volume: float


@dataclass
class TechnicalIndicators:
    """Technical indicators structure"""

    rsi: float
    macd: Dict[str, float]
    bollingerbands: Dict[str, float]
    moving_averages: Dict[str, float]


class AIProviderBase(ABC):
    """Abstract base class for AI providers"""

    def __init__(self, api_key: str, model: str, base_url: Optional[str] = None):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        self.session = self._create_session()

    @staticmethod
    def _create_session() -> requests.Session:
        """Create session with retry strategy"""
        session = requests.Session()
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS", "POST"],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        return session

    @abstractmethod
    def analyze(self, klines: List[KlineData], indicators: TechnicalIndicators) -> str:
        """Analyze market data and return recommendations in Chinese"""
        pass

    def _retry_api_call(self, func, max_retries: int = 3) -> str:
        last_error = None
        for attempt in range(max_retries):
            try:
                return func()
            except (requests.Timeout, requests.ConnectionError) as e:
                wait_time = 2**attempt
                last_error = e
                if attempt == max_retries - 1:
                    logger.error(f"API call failed after {max_retries} attempts: {e}")
                    raise
                logger.warning(f"API timeout (attempt {attempt + 1}/{max_retries}), retrying in {wait_time}s...")
                time.sleep(wait_time)
            except Exception as e:
                logger.error(f"API call failed: {e}")
                raise
        if last_error:
            raise last_error
        raise RuntimeError("API call failed")

    def _format_analysis_prompt(self, klines: List[KlineData], indicators: TechnicalIndicators) -> str:
        """Format the analysis prompt"""
        latest_kline = klines[-1] if klines else None

        prompt = f"""
请分析以下BTC/USDT交易数据，并提供交易建议。

最新K线数据:
- 时间: {datetime.fromtimestamp(latest_kline.timestamp / 1000).isoformat() if latest_kline else "N/A"}
- 开盘价: ${latest_kline.open_price if latest_kline else "N/A"}
- 最高价: ${latest_kline.high_price if latest_kline else "N/A"}
- 最低价: ${latest_kline.low_price if latest_kline else "N/A"}
- 收盘价: ${latest_kline.close_price if latest_kline else "N/A"}
- 成交量: {latest_kline.volume if latest_kline else "N/A"}

技术指标:
- RSI: {indicators.rsi:.2f}
- MACD:
  - 信号线: {indicators.macd.get("signal", 0):.4f}
  - 直方图: {indicators.macd.get("histogram", 0):.4f}
- 布林带:
  - 上轨: {indicators.bollingerbands.get("upper", 0):.2f}
  - 中线: {indicators.bollingerbands.get("middle", 0):.2f}
  - 下轨: {indicators.bollingerbands.get("lower", 0):.2f}
- 移动平均线:
  - MA20: {indicators.moving_averages.get("ma20", 0):.2f}
  - MA50: {indicators.moving_averages.get("ma50", 0):.2f}
  - MA200: {indicators.moving_averages.get("ma200", 0):.2f}

请提供:
1. 技术面分析
2. 当前趋势判断 (上升/下降/震荡)
3. 支撑位和阻力位
4. 交易建议 (买入/卖出/持仓)
5. 风险提示

所有回复必须使用中文。
"""
        return prompt


class OpenAICompatibleProvider(AIProviderBase):
    """OpenAI-compatible API provider (OpenAI, DeepSeek, etc.)"""

    def analyze(self, klines: List[KlineData], indicators: TechnicalIndicators) -> str:
        """Analyze using OpenAI-compatible API"""
        prompt = self._format_analysis_prompt(klines, indicators)

        def api_call():
            headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}

            data = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "你是一个专业的加密货币交易分析师。"},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.7,
                "max_tokens": 2000,
            }

            url = f"{self.base_url}/chat/completions" if self.base_url else "https://api.openai.com/v1/chat/completions"
            response = self.session.post(url, json=data, headers=headers, timeout=30)
            response.raise_for_status()

            result = response.json()
            return result["choices"][0]["message"]["content"]

        return self._retry_api_call(api_call)


class GeminiProvider(AIProviderBase):
    """Google Gemini AI provider"""

    def analyze(self, klines: List[KlineData], indicators: TechnicalIndicators) -> str:
        """Analyze using Google Gemini API"""
        prompt = self._format_analysis_prompt(klines, indicators)

        def api_call():
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"

            headers = {"Content-Type": "application/json"}

            data = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.7, "maxOutputTokens": 2000},
            }

            params = {"key": self.api_key}
            response = self.session.post(url, json=data, params=params, headers=headers, timeout=30)
            response.raise_for_status()

            result = response.json()
            return result["candidates"][0]["content"]["parts"][0]["text"]

        return self._retry_api_call(api_call)


class AnthropicProvider(AIProviderBase):
    """Anthropic Claude AI provider"""

    def analyze(self, klines: List[KlineData], indicators: TechnicalIndicators) -> str:
        """Analyze using Anthropic Claude API"""
        prompt = self._format_analysis_prompt(klines, indicators)

        def api_call():
            url = "https://api.anthropic.com/v1/messages"

            headers = {"x-api-key": self.api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"}

            data = {
                "model": self.model,
                "max_tokens": 2000,
                "system": "你是一个专业的加密货币交易分析师。",
                "messages": [{"role": "user", "content": prompt}],
            }

            response = self.session.post(url, json=data, headers=headers, timeout=30)
            response.raise_for_status()

            result = response.json()
            return result["content"][0]["text"]

        return self._retry_api_call(api_call)


class BTCTrader:
    """Main BTC Trading Analysis Engine"""

    def __init__(self):
        self.provider = self._init_provider()
        self.symbol = os.getenv("TRADING_SYMBOL", "BTCUSDT")
        self.interval = os.getenv("TRADING_INTERVAL", "15m")
        self.kline_count = int(os.getenv("KLINE_COUNT", "180"))

    def _init_provider(self) -> AIProviderBase:
        """Initialize AI provider based on environment configuration"""
        provider_name = os.getenv("AI_PROVIDER", "openai").lower()
        api_key = os.getenv("AI_API_KEY")
        model = os.getenv("AI_MODEL")
        base_url = os.getenv("AI_BASE_URL")

        if not api_key:
            raise ValueError("AI_API_KEY environment variable is required")
        if not model:
            raise ValueError("AI_MODEL environment variable is required")

        logger.info(f"Initializing {provider_name} provider with model: {model}")

        if provider_name == "openai":
            return OpenAICompatibleProvider(api_key, model, "https://api.openai.com/v1")
        elif provider_name == "google":
            return GeminiProvider(api_key, model)
        elif provider_name == "anthropic":
            return AnthropicProvider(api_key, model)
        elif provider_name == "deepseek":
            return OpenAICompatibleProvider(api_key, model, "https://api.deepseek.com")
        elif provider_name == "openai_compatible":
            if not base_url:
                raise ValueError("AI_BASE_URL is required for openai_compatible provider")
            return OpenAICompatibleProvider(api_key, model, base_url)
        else:
            raise ValueError(f"Unsupported AI provider: {provider_name}")

    def fetch_klines(self) -> List[KlineData]:
        """Fetch K-line data from MCP server or mock data"""
        logger.info(f"Fetching K-lines for {self.symbol} ({self.interval})")

        # Mock K-line data for demonstration
        # In production, replace with actual MCP server call
        klines = []
        base_price = 42000
        current_time = int(time.time() * 1000)
        interval_ms = self._parse_interval_to_ms()

        for i in range(self.kline_count):
            timestamp = current_time - (self.kline_count - i - 1) * interval_ms
            price_variation = (i % 10 - 5) * 50  # Simulate price movement

            klines.append(
                KlineData(
                    symbol=self.symbol,
                    interval=self.interval,
                    timestamp=timestamp,
                    open_price=base_price + price_variation,
                    high_price=base_price + price_variation + 100,
                    low_price=base_price + price_variation - 100,
                    close_price=base_price + price_variation + 50,
                    volume=1000 + (i % 500),
                )
            )

        logger.info(f"Fetched {len(klines)} K-lines")
        return klines

    def fetch_indicators(self) -> TechnicalIndicators:
        """Fetch technical indicators from MCP server or mock data"""
        logger.info("Fetching technical indicators")

        # Mock indicator data for demonstration
        # In production, replace with actual MCP server call
        indicators = TechnicalIndicators(
            rsi=65.5,
            macd={"signal": 250.5, "histogram": 45.2},
            bollingerbands={"upper": 43500, "middle": 42000, "lower": 40500},
            moving_averages={"ma20": 41800, "ma50": 41500, "ma200": 40500},
        )

        return indicators

    def _parse_interval_to_ms(self) -> int:
        """Parse interval string to milliseconds"""
        interval_map = {
            "1m": 60 * 1000,
            "5m": 5 * 60 * 1000,
            "15m": 15 * 60 * 1000,
            "1h": 60 * 60 * 1000,
            "4h": 4 * 60 * 60 * 1000,
            "1d": 24 * 60 * 60 * 1000,
        }
        return interval_map.get(self.interval, 15 * 60 * 1000)

    def analyze(self) -> str:
        """Perform analysis and return recommendations"""
        try:
            logger.info("Starting analysis...")

            klines = self.fetch_klines()
            indicators = self.fetch_indicators()

            logger.info("Sending data to AI provider for analysis...")
            analysis = self.provider.analyze(klines, indicators)

            logger.info("Analysis completed")
            return analysis
        except Exception as e:
            logger.error(f"Analysis failed: {e}", exc_info=True)
            raise

    def save_report(self, analysis: str, output_file: Optional[str] = None) -> str:
        """Save analysis report to markdown file"""
        if not output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"btc_analysis_{timestamp}.md"

        report_content = f"""# BTC/USDT 交易分析报告

**生成时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

**交易对**: {self.symbol}

**时间周期**: {self.interval}

**K线数量**: {self.kline_count}

---

## 分析结果

{analysis}

---

*报告由 BTC Trader v2 自动生成*
"""

        output_path = Path(output_file)
        output_path.write_text(report_content, encoding="utf-8")
        logger.info(f"Report saved to {output_path.absolute()}")
        return str(output_path.absolute())

    def run(self, output_file: Optional[str] = None) -> None:
        logger.info("=" * 60)
        logger.info("BTC Trader v2 - Starting Analysis Workflow")
        logger.info("=" * 60)

        try:
            analysis = self.analyze()
            saved_file = self.save_report(analysis, output_file)

            print("\n" + "=" * 60)
            print("分析完成 / Analysis Complete")
            print("=" * 60)
            print(analysis)
            print("=" * 60)
            print(f"报告已保存到: {saved_file}")
            print("=" * 60)

        except Exception as e:
            logger.error(f"Fatal error during workflow: {e}", exc_info=True)
            sys.exit(1)


def main():
    """Main entry point"""
    trader = BTCTrader()
    trader.run()


if __name__ == "__main__":
    main()
