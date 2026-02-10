import { z } from 'zod';
import { tradecatApi } from '../services/tradecat-api.js';
import { MCPError, ErrorCodes } from '../utils/errors.js';

export const GetKlineDataSchema = z.object({
  symbol: z.enum(['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'SOLUSDT']),
  interval: z.enum(['1m', '5m', '15m', '1h', '4h', '1d']).default('1h'),
  range_type: z.enum(['count', 'days']).default('count'),
  value: z.number().min(1).max(1000).default(100),
});

export type GetKlineDataInput = z.infer<typeof GetKlineDataSchema>;

export async function handleGetKlineData(args: unknown): Promise<unknown> {
  const parsed = GetKlineDataSchema.safeParse(args);
  
  if (!parsed.success) {
    throw new MCPError(
      ErrorCodes.INVALID_PARAMS,
      `Invalid parameters: ${parsed.error.message}`,
      parsed.error.errors
    );
  }

  const { symbol, interval, range_type, value } = parsed.data;
  
  let limit = value;
  if (range_type === 'days') {
    const intervalsPerDay = {
      '1m': 1440,
      '5m': 288,
      '15m': 96,
      '1h': 24,
      '4h': 6,
      '1d': 1,
    };
    limit = Math.min(value * (intervalsPerDay[interval] || 24), 1000);
  }

  const klineData = await tradecatApi.getKlineData(symbol, interval, limit);
  
  if (!klineData || klineData.length === 0) {
    throw new MCPError(
      ErrorCodes.SERVICE_UNAVAILABLE,
      'No kline data available'
    );
  }

  const first = klineData[0];
  const last = klineData[klineData.length - 1];
  const prices = klineData.map(d => parseFloat(d.close));
  const maxPrice = Math.max(...prices);
  const minPrice = Math.min(...prices);
  const priceChange = ((parseFloat(last.close) - parseFloat(first.close)) / parseFloat(first.close)) * 100;

  return {
    symbol,
    interval,
    data: klineData.map(d => ({
      time: new Date(d.time).toISOString(),
      open: parseFloat(d.open),
      high: parseFloat(d.high),
      low: parseFloat(d.low),
      close: parseFloat(d.close),
      volume: parseFloat(d.volume),
    })),
    summary: {
      count: klineData.length,
      start_time: new Date(first.time).toISOString(),
      end_time: new Date(last.time).toISOString(),
      price_change: parseFloat(priceChange.toFixed(2)),
      max_price: maxPrice,
      min_price: minPrice,
    },
  };
}
