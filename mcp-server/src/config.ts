import dotenv from 'dotenv';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

// Load environment variables
dotenv.config({ path: join(__dirname, '../.env') });

export interface Config {
  server: {
    httpPort: number;
    ssePort: number;
    wsPort: number;
  };
  tradecat: {
    apiUrl: string;
  };
  auth: {
    apiKeys: string[];
    rateLimitPerSecond: number;
  };
  logging: {
    level: string;
    file: string;
  };
  redis?: {
    url: string;
  };
  nodeEnv: string;
}

export const config: Config = {
  server: {
    httpPort: parseInt(process.env.MCP_HTTP_PORT || '3001', 10),
    ssePort: parseInt(process.env.MCP_SSE_PORT || '3002', 10),
    wsPort: parseInt(process.env.MCP_WS_PORT || '3003', 10),
  },
  tradecat: {
    apiUrl: process.env.TRADECAT_API_URL || 'http://localhost:8088',
  },
  auth: {
    apiKeys: (process.env.MCP_API_KEYS || '').split(',').filter(Boolean),
    rateLimitPerSecond: parseInt(process.env.RATE_LIMIT_PER_SECOND || '100', 10),
  },
  logging: {
    level: process.env.LOG_LEVEL || 'info',
    file: process.env.LOG_FILE || './logs/mcp-server.log',
  },
  redis: process.env.REDIS_URL ? {
    url: process.env.REDIS_URL,
  } : undefined,
  nodeEnv: process.env.NODE_ENV || 'development',
};

// Validation
export function validateConfig(): void {
  if (config.auth.apiKeys.length === 0) {
    console.warn('Warning: No API keys configured. Authentication is disabled.');
  }
  
  if (config.server.httpPort === config.server.wsPort) {
    throw new Error('HTTP port and WebSocket port must be different');
  }
}
