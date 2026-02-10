## ADDED Requirements

### 需求：K线查询工具必须支持多时间周期
get_kline_data Tool 必须支持 1m、5m、15m、1h、4h、1d 六种时间周期，并能自动选择合适的数据源。

#### 场景：查询分钟级 K线
- **当** Agent 请求 interval=1m，symbol=BTCUSDT，value=100
- **那么** 系统必须从 TimescaleDB candles_1m 表查询最近 100 条数据

#### 场景：查询小时级 K线
- **当** Agent 请求 interval=1h，symbol=BTCUSDT，value=24
- **那么** 系统必须从 TimescaleDB candles_1h 连续聚合视图查询最近 24 条数据

#### 场景：查询日级 K线
- **当** Agent 请求 interval=1d，symbol=BTCUSDT，value=90
- **那么** 系统必须从 candles_1d 视图查询最近 90 天数据

### 需求：K线查询工具必须支持多种范围类型
get_kline_data Tool 必须支持 count、days、date_range 三种范围类型，满足不同的查询需求。

#### 场景：按数量查询
- **当** Agent 设置 range_type=count，value=500
- **那么** 系统必须返回最近 500 条 K线数据

#### 场景：按天数查询
- **当** Agent 设置 range_type=days，value=30
- **那么** 系统必须返回最近 30 天的所有 K线数据

#### 场景：按日期范围查询
- **当** Agent 设置 range_type=date_range，value={start: "2024-01-01", end: "2024-01-31"}
- **那么** 系统必须返回该日期范围内的所有 K线数据

### 需求：K线查询工具必须返回聚合统计信息
get_kline_data Tool 除了返回原始 K线数据外，还必须返回汇总统计信息。

#### 场景：返回统计数据
- **当** Agent 成功查询 K线数据
- **那么** 响应必须包含 count、start_time、end_time、price_change、max_price、min_price 等统计字段

### 需求：K线查询工具必须处理大数据量请求
当 Agent 请求的数据量超过限制时，系统必须返回错误并提供合理的替代方案。

#### 场景：请求数量超过限制
- **当** Agent 请求 value=2000（超过最大限制 1000）
- **那么** 系统必须返回错误码 -32602 (Invalid params)，并提示最大允许值为 1000

#### 场景：日期范围过大
- **当** Agent 请求日期范围超过 365 天
- **那么** 系统必须返回错误，并建议缩小范围或使用更高级别的周期（如 1d 替代 1h）

## 修改需求

无

## 移除需求

无
