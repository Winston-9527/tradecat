import axios, { AxiosInstance } from 'axios';
import { config } from '../config.js';
import { logger } from '../utils/logger.js';

export interface KlineData {
  time: number;
  open: string;
  high: string;
  low: string;
  close: string;
  volume: string;
  volume_usd?: string;
}

export interface IndicatorData {
  [key: string]: unknown;
}

export class TradeCatAPI {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: config.tradecat.apiUrl,
      timeout: 5000,
      headers: {
        'Content-Type': 'application/json',
      },
    });
  }

  private async retryRequest<T>(
    requestFn: () => Promise<T>,
    retries = 3
  ): Promise<T> {
    let lastError: Error | undefined;
    
    for (let attempt = 1; attempt <= retries; attempt++) {
      try {
        return await requestFn();
      } catch (error) {
        lastError = error as Error;
        
        if (attempt === retries) {
          break;
        }
        
        const delay = Math.pow(2, attempt) * 1000;
        logger.warn(`Retry ${attempt}/${retries} after ${delay}ms: ${lastError.message}`);
        await new Promise(resolve => setTimeout(resolve, delay));
      }
    }
    
    throw lastError;
  }

  async getKlineData(
    symbol: string,
    interval: string,
    limit: number = 100
  ): Promise<KlineData[]> {
    return this.retryRequest(async () => {
      const response = await this.client.get('/api/futures/ohlc/history', {
        params: { symbol, interval, limit },
      });

      if (!response.data.success) {
        throw new Error(response.data.msg || 'Failed to fetch kline data');
      }

      return response.data.data;
    });
  }

  async getIndicatorSnapshot(
    symbol: string,
    interval: string,
    panels: string = 'basic'
  ): Promise<Record<string, unknown>> {
    return this.retryRequest(async () => {
      const response = await this.client.get('/api/indicator/snapshot', {
        params: { symbol, interval, panels },
      });

      if (!response.data.success) {
        throw new Error(response.data.msg || 'Failed to fetch indicator data');
      }

      return response.data.data;
    });
  }

  async getBaseData(
    symbol: string,
    interval: string,
    limit: number = 1
  ): Promise<unknown[]> {
    return this.retryRequest(async () => {
      const response = await this.client.get('/api/futures/base-data', {
        params: { symbol, interval, limit },
      });

      if (!response.data.success) {
        throw new Error(response.data.msg || 'Failed to fetch base data');
      }

      return response.data.data?.list || [];
    });
  }

  async healthCheck(): Promise<boolean> {
    try {
      const response = await this.client.get('/api/health', { timeout: 2000 });
      return response.status === 200;
    } catch {
      return false;
    }
  }
}

export const tradecatApi = new TradeCatAPI();
