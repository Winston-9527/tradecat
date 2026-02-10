import { describe, it, expect, beforeEach, jest } from '@jest/globals';
import { GetKlineDataSchema, handleGetKlineData } from '../../src/tools/kline.js';
import { tradecatApi } from '../../src/services/tradecat-api.js';

jest.mock('../../src/services/tradecat-api.js', () => ({
  tradecatApi: {
    getKlineData: jest.fn(),
  },
}));

describe('kline tool', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  describe('GetKlineDataSchema', () => {
    it('should validate valid input with count range', () => {
      const input = {
        symbol: 'BTCUSDT',
        interval: '1h',
        range_type: 'count',
        value: 100,
      };
      
      const result = GetKlineDataSchema.safeParse(input);
      expect(result.success).toBe(true);
    });

    it('should validate valid input with days range', () => {
      const input = {
        symbol: 'ETHUSDT',
        interval: '1d',
        range_type: 'days',
        value: 90,
      };
      
      const result = GetKlineDataSchema.safeParse(input);
      expect(result.success).toBe(true);
    });

    it('should reject invalid symbol', () => {
      const input = {
        symbol: 'INVALID',
        interval: '1h',
        range_type: 'count',
        value: 100,
      };
      
      const result = GetKlineDataSchema.safeParse(input);
      expect(result.success).toBe(false);
    });
  });

  describe('handleGetKlineData', () => {
    it('should return kline data successfully', async () => {
      const mockData = [
        {
          time: 1704067200000,
          open: '42000.00',
          high: '43000.00',
          low: '41000.00',
          close: '42500.00',
          volume: '1000.00',
        },
      ];

      const mockFn = tradecatApi.getKlineData as ReturnType<typeof jest.fn>;
      mockFn.mockResolvedValue(mockData);

      const args = {
        symbol: 'BTCUSDT',
        interval: '1h',
        range_type: 'count' as const,
        value: 100,
      };

      const result = await handleGetKlineData(args);

      expect(result).toHaveProperty('symbol', 'BTCUSDT');
      expect(result).toHaveProperty('interval', '1h');
      expect(result).toHaveProperty('data');
      expect(result).toHaveProperty('summary');
      expect((result as { summary: { count: number } }).summary.count).toBe(1);
      expect(tradecatApi.getKlineData).toHaveBeenCalledWith('BTCUSDT', '1h', 100);
    });

    it('should throw error for invalid input', async () => {
      const args = {
        symbol: 'INVALID',
        interval: '1h',
        range_type: 'count' as const,
        value: 100,
      };

      await expect(handleGetKlineData(args)).rejects.toThrow('Invalid parameters');
    });
  });
});
