import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";

import { logger } from "./utils/logger.js";
import { MCPError, ErrorCodes } from "./utils/errors.js";
import { handleGetKlineData } from "./tools/kline.js";
import { handleGetIndicators } from "./tools/indicators.js";

const tools = [
  {
    name: "get_kline_data",
    description:
      "Get K-line (OHLCV) data for a cryptocurrency symbol. " +
      "Supports retrieving data by count (number of bars) or date range. " +
      "Available intervals: 1m, 5m, 15m, 1h, 4h, 1d.",
    inputSchema: {
      type: "object",
      properties: {
        symbol: {
          type: "string",
          description:
            'Trading pair symbol (e.g., "BTC", "ETH", "BNB", "SOL")',
        },
        interval: {
          type: "string",
          description:
            'Time interval (e.g., "1m", "5m", "15m", "1h", "4h", "1d")',
        },
        range_type: {
          type: "string",
          enum: ["count", "days"],
          description: "Range type: 'count' for number of bars, 'days' for days back",
        },
        range_value: {
          type: "number",
          description:
            "Number of bars or days (e.g., 90 days, 180 bars, 100 bars)",
        },
      },
      required: ["symbol", "interval", "range_type", "range_value"],
    },
  },
  {
    name: "get_technical_indicators",
    description:
      "Get technical indicators for a cryptocurrency symbol. " +
      "Returns 38+ indicators including trend, momentum, volatility, volume, and support/resistance. " +
      "Includes signal interpretation and recommendations.",
    inputSchema: {
      type: "object",
      properties: {
        symbol: {
          type: "string",
          description:
            'Trading pair symbol (e.g., "BTC", "ETH", "BNB", "SOL")',
        },
        interval: {
          type: "string",
          description:
            'Time interval (e.g., "1m", "5m", "15m", "1h", "4h", "1d")',
        },
        indicator_types: {
          type: "array",
          items: {
            type: "string",
            enum: [
              "trend",
              "momentum",
              "volatility",
              "volume",
              "support_resistance",
            ],
          },
          description:
            "Filter by indicator types (optional). Available: trend, momentum, volatility, volume, support_resistance",
        },
      },
      required: ["symbol", "interval"],
    },
  },
  {
    name: "subscribe_realtime",
    description:
      "Subscribe to real-time market data updates. " +
      "Uses WebSocket for tick-level data and SSE for minute-level data.",
    inputSchema: {
      type: "object",
      properties: {
        symbol: {
          type: "string",
          description: 'Trading pair symbol (e.g., "BTC", "ETH")',
        },
        data_type: {
          type: "string",
          enum: ["tick", "kline"],
          description: "Data type: 'tick' for tick-level (WebSocket), 'kline' for K-line updates (SSE)",
        },
        interval: {
          type: "string",
          description: 'K-line interval for kline type (e.g., "1m", "5m")',
        },
      },
      required: ["symbol", "data_type"],
    },
  },
];

export interface Transport {
  start(): Promise<void>;
  stop(): Promise<void>;
  isRunning(): boolean;
}

type ToolHandler = (args: unknown) => Promise<unknown>;

const toolHandlers: Map<string, ToolHandler> = new Map([
  ["get_kline_data", handleGetKlineData],
  ["get_technical_indicators", handleGetIndicators],
  ["subscribe_realtime", async () => {
    throw new MCPError(ErrorCodes.INVALID_REQUEST, "Use WebSocket or SSE transport for real-time subscriptions");
  }],
]);

export class MCPServer {
  private server: Server;
  private transports: Transport[] = [];
  private isStarted = false;

  constructor() {
    this.server = new Server(
      {
        name: "tradecat-mcp-server",
        version: "1.0.0",
      },
      {
        capabilities: {
          tools: {},
        },
      }
    );

    this.setupHandlers();
  }

  private setupHandlers(): void {
    this.server.setRequestHandler(ListToolsRequestSchema, async () => {
      logger.debug("List tools request received");
      return { tools };
    });

    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      const { name, arguments: args } = request.params;
      logger.info(`Tool call received: ${name}`, { args });

      const handler = toolHandlers.get(name);
      if (!handler) {
        logger.error(`Unknown tool: ${name}`);
        throw new MCPError(ErrorCodes.METHOD_NOT_FOUND, `Unknown tool: ${name}`);
      }

      try {
        const result = await handler(args);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      } catch (error) {
        logger.error(`Error executing tool ${name}:`, error);
        throw error;
      }
    });
  }

  public addTransport(transport: Transport): void {
    this.transports.push(transport);
  }

  public async start(): Promise<void> {
    if (this.isStarted) {
      logger.warn("Server is already started");
      return;
    }

    logger.info("Starting MCP Server...");

    for (const transport of this.transports) {
      await transport.start();
    }

    this.isStarted = true;
    logger.info("MCP Server started successfully");
  }

  public async stop(): Promise<void> {
    if (!this.isStarted) {
      return;
    }

    logger.info("Stopping MCP Server...");

    for (const transport of this.transports) {
      await transport.stop();
    }

    this.isStarted = false;
    logger.info("MCP Server stopped");
  }

  public getServer(): Server {
    return this.server;
  }

  public isRunning(): boolean {
    return this.isStarted;
  }
}

let serverInstance: MCPServer | null = null;

export function getServer(): MCPServer {
  if (!serverInstance) {
    serverInstance = new MCPServer();
  }
  return serverInstance;
}

export function resetServer(): void {
  serverInstance = null;
}
