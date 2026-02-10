#!/usr/bin/env python3
"""
简单轻量 MCP Agent 测试脚本
使用 LangChain 调用 TradeCat MCP Server
"""

import os
import requests
import json
from typing import Dict, Any, Optional

# 设置 MCP Server 地址和 API Key
MCP_BASE_URL = os.getenv("MCP_BASE_URL", "http://localhost:3001")
MCP_API_KEY = os.getenv("MCP_API_KEY", "tk_test_demo_key")

class MCPTool:
    """MCP Tool 包装器"""
    
    def __init__(self, name: str, description: str, func):
        self.name = name
        self.description = description
        self.func = func
    
    def run(self, **kwargs) -> str:
        """执行工具"""
        try:
            result = self.func(**kwargs)
            return json.dumps(result, indent=2, ensure_ascii=False)
        except Exception as e:
            return f"错误: {str(e)}"

def call_mcp_tool(tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    调用 MCP Server 的 Tool
    
    Args:
        tool_name: 工具名称 (get_kline_data / get_technical_indicators)
        arguments: 工具参数
    
    Returns:
        API 响应结果
    """
    url = f"{MCP_BASE_URL}/mcp/v1/tools/call"
    
    headers = {
        "Content-Type": "application/json",
        "X-API-Key": MCP_API_KEY,  # MCP API Key 在这里使用
    }
    
    payload = {
        "name": tool_name,
        "arguments": arguments
    }
    
    response = requests.post(url, headers=headers, json=payload, timeout=30)
    response.raise_for_status()
    
    data = response.json()
    
    # MCP 返回格式: { "content": [{"type": "text", "text": "..."}] }
    if "content" in data and len(data["content"]) > 0:
        text_content = data["content"][0]["text"]
        return json.loads(text_content)
    
    return data

def get_kline_data(symbol: str, interval: str = "1h", range_type: str = "count", value: int = 10) -> Dict:
    """获取 K-line 数据"""
    return call_mcp_tool("get_kline_data", {
        "symbol": symbol,
        "interval": interval,
        "range_type": range_type,
        "value": value
    })

def get_technical_indicators(symbol: str, interval: str = "1h", indicators: Optional[list] = None) -> Dict:
    """获取技术指标"""
    args = {
        "symbol": symbol,
        "interval": interval,
    }
    if indicators:
        args["indicators"] = indicators
    return call_mcp_tool("get_technical_indicators", args)

# ============ LangChain 集成 ============

try:
    from langchain.tools import BaseTool, StructuredTool
    from langchain.agents import AgentType, initialize_agent
    from langchain.llms import OpenAI
    from pydantic import BaseModel, Field
    
    # 定义参数 Schema
    class KlineInput(BaseModel):
        symbol: str = Field(default="BTCUSDT", description="交易对，如 BTCUSDT, ETHUSDT")
        interval: str = Field(default="1h", description="时间周期: 1m, 5m, 15m, 1h, 4h, 1d")
        range_type: str = Field(default="count", description="范围类型: count(数量) 或 days(天数)")
        value: int = Field(default=10, description="数量或天数")
    
    class IndicatorsInput(BaseModel):
        symbol: str = Field(default="BTCUSDT", description="交易对")
        interval: str = Field(default="1h", description="时间周期")
        indicators: list = Field(default=None, description="指标列表，如 ['MACD', 'RSI']")
    
    # 创建 LangChain Tools
    kline_tool = StructuredTool(
        name="get_kline_data",
        description="获取加密货币的K线(OHLCV)数据。支持BTC、ETH、BNB、SOL等币种。",
        func=lambda **kwargs: json.dumps(get_kline_data(**kwargs), ensure_ascii=False),
        args_schema=KlineInput,
    )
    
    indicators_tool = StructuredTool(
        name="get_technical_indicators",
        description="获取技术指标数据，包括MACD、RSI、KDJ、布林带等38+指标。",
        func=lambda **kwargs: json.dumps(get_technical_indicators(**kwargs), ensure_ascii=False),
        args_schema=IndicatorsInput,
    )
    
    LANGCHAIN_AVAILABLE = True
    
except ImportError:
    print("⚠️  LangChain 未安装，将使用简单模式")
    print("安装命令: pip install langchain openai")
    LANGCHAIN_AVAILABLE = False

# ============ 测试函数 ============

def test_basic():
    """基础测试 - 不依赖 LangChain"""
    print("=" * 60)
    print("🧪 MCP Agent 基础测试")
    print("=" * 60)
    
    # 测试 1: 获取 K-line
    print("\n📊 测试 1: 获取 BTC K-line 数据")
    try:
        result = get_kline_data(symbol="BTCUSDT", interval="1h", value=5)
        print(f"✅ 成功! 获取到 {result.get('summary', {}).get('count', 0)} 条数据")
        print(f"   时间范围: {result.get('summary', {}).get('start_time', 'N/A')} 到 {result.get('summary', {}).get('end_time', 'N/A')}")
        print(f"   价格变动: {result.get('summary', {}).get('price_change', 'N/A')}%")
    except Exception as e:
        print(f"❌ 失败: {e}")
    
    # 测试 2: 获取指标
    print("\n📈 测试 2: 获取 BTC 技术指标")
    try:
        result = get_technical_indicators(symbol="BTCUSDT", interval="1h", indicators=["MACD", "RSI"])
        indicators = result.get("indicators", {})
        print(f"✅ 成功! 获取到 {len(indicators)} 个指标")
        for name, data in list(indicators.items())[:2]:
            print(f"   - {name}: {data.get('signal', 'N/A')} (值: {data.get('value', 'N/A')})")
    except Exception as e:
        print(f"❌ 失败: {e}")
    
    print("\n" + "=" * 60)
    print("✅ 基础测试完成!")
    print("=" * 60)

def test_langchain_agent():
    """LangChain Agent 测试"""
    if not LANGCHAIN_AVAILABLE:
        print("❌ LangChain 未安装，跳过 Agent 测试")
        return
    
    print("\n" + "=" * 60)
    print("🤖 LangChain Agent 测试")
    print("=" * 60)
    
    # 需要设置 OpenAI API Key
    openai_key = os.getenv("OPENAI_API_KEY")
    if not openai_key:
        print("⚠️  未设置 OPENAI_API_KEY，使用模拟模式")
        print("   设置命令: export OPENAI_API_KEY='sk-...'")
        
        # 模拟 Agent 调用
        print("\n📝 模拟 Agent 思考过程:")
        print("   User: BTC 最近1小时的技术指标怎么样？")
        print("   Agent: 我需要调用 get_technical_indicators 工具")
        print(f"   Agent: 调用参数: symbol='BTCUSDT', interval='1h'")
        
        result = get_technical_indicators("BTCUSDT", "1h")
        print(f"   Agent: 获取到数据，正在分析...")
        print(f"   Agent: BTC 当前指标 - {json.dumps(result.get('indicators', {}), indent=2)[:200]}...")
        return
    
    # 创建 Agent
    llm = OpenAI(temperature=0)
    tools = [kline_tool, indicators_tool]
    
    agent = initialize_agent(
        tools,
        llm,
        agent=AgentType.STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION,
        verbose=True,
        handle_parsing_errors=True,
    )
    
    # 测试查询
    queries = [
        "BTC 最近10根1小时K线的价格走势如何？",
        "ETH 的技术指标显示什么信号？给我MACD和RSI",
    ]
    
    for query in queries:
        print(f"\n👤 User: {query}")
        try:
            response = agent.run(query)
            print(f"🤖 Agent: {response}")
        except Exception as e:
            print(f"❌ 错误: {e}")

if __name__ == "__main__":
    print("🚀 TradeCat MCP Agent 测试")
    print(f"   MCP Server: {MCP_BASE_URL}")
    print(f"   API Key: {MCP_API_KEY[:10]}...")
    
    # 运行基础测试
    test_basic()
    
    # 运行 LangChain Agent 测试
    test_langchain_agent()
    
    print("\n" + "=" * 60)
    print("🎉 所有测试完成!")
    print("=" * 60)
