import { z } from 'zod';
import { tradecatApi } from '../services/tradecat-api.js';
import { MCPError, ErrorCodes } from '../utils/errors.js';

export const GetIndicatorsSchema = z.object({
  symbol: z.enum(['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'SOLUSDT']),
  interval: z.enum(['1m', '5m', '15m', '1h', '4h', '1d']).default('1h'),
  indicators: z.array(z.string()).optional(),
});

export type GetIndicatorsInput = z.infer<typeof GetIndicatorsSchema>;

function calculateSignal(name: string, data: Record<string, unknown>): string {
  switch (name) {
    case 'MACD': {
      const histogram = data.MACD柱状图 as number;
      if (histogram > 0) return '看涨';
      if (histogram < 0) return '看跌';
      return '中性';
    }
    case 'KDJ': {
      const k = data.K值 as number;
      const j = data.J值 as number;
      if (k > 80 || j > 100) return '超买';
      if (k < 20 || j < 0) return '超卖';
      return '中性';
    }
    case 'RSI': {
      const value = data.谐波值 as number;
      if (value > 70) return '超买';
      if (value < 30) return '超卖';
      return '中性';
    }
    default:
      return '观望';
  }
}

export async function handleGetIndicators(args: unknown): Promise<unknown> {
  const parsed = GetIndicatorsSchema.safeParse(args);
  
  if (!parsed.success) {
    throw new MCPError(
      ErrorCodes.INVALID_PARAMS,
      `Invalid parameters: ${parsed.error.message}`,
      parsed.error.errors
    );
  }

  const { symbol, interval } = parsed.data;
  const indicatorNames = parsed.data.indicators || ['MACD', 'KDJ', 'RSI', 'BOLL'];

  const snapshot = await tradecatApi.getIndicatorSnapshot(symbol, interval, 'basic') as {
    panels?: {
      basic?: {
        tables?: Record<string, { periods?: Record<string, Record<string, unknown>> }>
      }
    }
  };
  
  if (!snapshot?.panels?.basic) {
    throw new MCPError(
      ErrorCodes.SERVICE_UNAVAILABLE,
      'Indicator data unavailable'
    );
  }

  const tables = snapshot.panels.basic.tables || {};

  const result: Record<string, { value: unknown; signal: string }> = {};

  for (const name of indicatorNames) {
    const tableKey = getTableKey(name);
    const table = tables[tableKey];
    
    if (table?.periods?.[interval]) {
      const data = table.periods[interval];
      result[name] = {
        value: extractIndicatorValue(name, data),
        signal: calculateSignal(name, data),
      };
    }
  }

  const signals = Object.values(result).map(r => r.signal);
  const bullishCount = signals.filter(s => s === '看涨' || s === '超卖').length;
  const bearishCount = signals.filter(s => s === '看跌' || s === '超买').length;
  
  let overallSignal = '观望';
  if (bullishCount >= 3) overallSignal = '强烈看涨';
  else if (bullishCount >= 2) overallSignal = '看涨';
  else if (bearishCount >= 3) overallSignal = '强烈看跌';
  else if (bearishCount >= 2) overallSignal = '看跌';

  return {
    symbol,
    interval,
    timestamp: new Date().toISOString(),
    indicators: result,
    overall_signal: overallSignal,
  };
}

function getTableKey(indicator: string): string {
  const mapping: Record<string, string> = {
    'MACD': 'MACD柱状排行卡片',
    'KDJ': 'KDJ排行卡片',
    'RSI': 'RSI谐波排行卡片',
    'BOLL': '布林带排行卡片',
    'ATR': '支撑阻力排行卡片',
    'OBV': 'OBV排行卡片',
  };
  return mapping[indicator] || indicator;
}

function extractIndicatorValue(name: string, data: Record<string, unknown>): unknown {
  switch (name) {
    case 'MACD':
      return {
        macd: data.MACD,
        signal: data.MACD信号线,
        histogram: data.MACD柱状图,
        dif: data.DIF,
        dea: data.DEA,
      };
    case 'KDJ':
      return {
        k: data.K值,
        d: data.D值,
        j: data.J值,
      };
    case 'RSI':
      return {
        value: data.谐波值,
      };
    case 'BOLL':
      return {
        upper: data.上轨价格,
        middle: data.中轨价格,
        lower: data.下轨价格,
        bandwidth: data.带宽,
        percent_b: data.百分比b,
      };
    default:
      return data;
  }
}
