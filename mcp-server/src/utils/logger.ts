import pino from 'pino';
import { config } from '../config.js';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';
import { mkdirSync } from 'fs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

// Ensure log directory exists
try {
  mkdirSync(join(__dirname, '../logs'), { recursive: true });
} catch {
  // Directory already exists
}

export const logger = pino({
  level: config.logging.level,
  transport: config.nodeEnv === 'development' 
    ? {
        target: 'pino-pretty',
        options: {
          colorize: true,
          translateTime: 'HH:MM:ss Z',
          ignore: 'pid,hostname',
        },
      }
    : undefined,
  ...(config.nodeEnv === 'production' && {
    destination: join(__dirname, '..', config.logging.file),
  }),
});

export function logRequest(method: string, tool: string, agentId?: string): void {
  logger.info({ method, tool, agentId }, 'MCP Request');
}

export function logError(error: Error, context?: Record<string, unknown>): void {
  logger.error({ error: error.message, stack: error.stack, ...context }, 'MCP Error');
}
