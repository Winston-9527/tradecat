import { describe, it, expect, beforeEach, jest } from '@jest/globals';
import { GetIndicatorsSchema, handleGetIndicators } from '../../src/tools/indicators.js';
import { tradecatApi } from '../../src/services/tradecat-api.js';

jest.mock('../../src/services/tradecat-api.js', () => ({
  tradecatApi: {
    getIndicatorSnapshot: jest.fn(),
  },
}));

describe('indicators tool', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  describe('GetIndicatorsSchema', () => {
    it('should validate valid input', () => {
      const input = {
        symbol: 'BTCUSDT',
        interval: '1h',
        indicators: ['MACD', 'RSI'],
      };
      
      const result = GetIndicatorsSchema.safeParse(input);
      expect(result.success).toBe(true);
    });

    it('should reject invalid symbol', () => {
      const input = {
        symbol: 'INVALID',
        interval: '1h',
      };
      
      const result = GetIndicatorsSchema.safeParse(input);
      expect(result.success).toBe(false);
    });
  });

  describe('handleGetIndicators', () => {
    it('should return indicator data successfully', async () => {
      const mockSnapshot = {
        panels: {
          basic: {
            tables: {
              MACD: {
                periods: {
                  '1h': {
                    macd: 100.5,
                    signal: 95.2,
                    histogram: 5.3,
                  },
                },
              },
            },
          },
        },
      };

      const mockFn = tradecatApi.getIndicatorSnapshot as ReturnType<typeof jest.fn>;
      mockFn.mockResolvedValue(mockSnapshot);

      const args = {
        symbol: 'BTCUSDT',
        interval: '1h',
        indicators: ['MACD'],
      };

      const result = await handleGetIndicators(args);

      expect(result).toHaveProperty('symbol', 'BTCUSDT');
      expect(result).toHaveProperty('interval', '1h');
      expect(result).toHaveProperty('indicators');
    });

    it('should throw error when data unavailable', async () => {
      const mockFn = tradecatApi.getIndicatorSnapshot as ReturnType<typeof jest.fn>;
      mockFn.mockResolvedValue(null);

      const args = {
        symbol: 'BTCUSDT',
        interval: '1h',
      };

      await expect(handleGetIndicators(args)).rejects.toThrow('Indicator data unavailable');
    });
  });
});
