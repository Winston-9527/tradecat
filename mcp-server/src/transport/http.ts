import express, { Request, Response } from "express";
import cors from "cors";
import helmet from "helmet";
import { Transport } from "../server.js";
import { config } from "../config.js";
import { logger } from "../utils/logger.js";
import { handleGetKlineData } from "../tools/kline.js";
import { handleGetIndicators } from "../tools/indicators.js";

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
          description: 'Trading pair symbol (e.g., "BTC", "ETH", "BNB", "SOL")',
        },
        interval: {
          type: "string",
          description: 'Time interval (e.g., "1m", "5m", "15m", "1h", "4h", "1d")',
        },
        range_type: {
          type: "string",
          enum: ["count", "days"],
          description: "Range type: 'count' for number of bars, 'days' for days back",
        },
        range_value: {
          type: "number",
          description: "Number of bars or days (e.g., 90 days, 180 bars, 100 bars)",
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
          description: 'Trading pair symbol (e.g., "BTC", "ETH", "BNB", "SOL")',
        },
        interval: {
          type: "string",
          description: 'Time interval (e.g., "1m", "5m", "15m", "1h", "4h", "1d")',
        },
        indicator_types: {
          type: "array",
          items: {
            type: "string",
            enum: ["trend", "momentum", "volatility", "volume", "support_resistance"],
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

const toolHandlers = new Map([
  ["get_kline_data", handleGetKlineData],
  ["get_technical_indicators", handleGetIndicators],
  ["subscribe_realtime", async () => {
    return { 
      message: "Use WebSocket or SSE transport for real-time subscriptions",
      websocket_url: `ws://localhost:${config.server.wsPort}`,
      sse_url: `http://localhost:${config.server.ssePort}/sse/subscribe`,
    };
  }],
]);

export class HTTPTransport implements Transport {
  private app: express.Application;
  private httpServer: ReturnType<express.Application["listen"]> | null = null;
  private port: number;
  private running = false;

  constructor(port = config.server.httpPort) {
    this.port = port;
    this.app = express();
    this.setupMiddleware();
    this.setupRoutes();
  }

  private setupMiddleware(): void {
    this.app.use(helmet({
      contentSecurityPolicy: false,
      crossOriginEmbedderPolicy: false,
    }));
    this.app.use(cors());
    this.app.use(express.json({ limit: "10mb" }));
  }

  private setupRoutes(): void {
    this.app.get("/health", (_req: Request, res: Response) => {
      res.json({
        status: "healthy",
        timestamp: new Date().toISOString(),
        version: "1.0.0",
      });
    });

    this.app.post("/mcp/v1/initialize", async (_req: Request, res: Response) => {
      try {
        res.json({
          protocolVersion: "2024-11-05",
          capabilities: {
            tools: {},
          },
          serverInfo: {
            name: "tradecat-mcp-server",
            version: "1.0.0",
          },
        });
      } catch (error) {
        logger.error("Initialize error:", error);
        res.status(500).json({ error: "Internal server error" });
      }
    });

    this.app.post("/mcp/v1/tools/list", async (_req: Request, res: Response) => {
      try {
        res.json({ tools });
      } catch (error) {
        logger.error("Tools list error:", error);
        res.status(500).json({ error: "Internal server error" });
      }
    });

    this.app.post("/mcp/v1/tools/call", async (req: Request, res: Response) => {
      try {
        const { name, arguments: args } = req.body;
        logger.info(`Tool call: ${name}`, { args });
        
        const handler = toolHandlers.get(name);
        if (!handler) {
          res.status(400).json({ error: `Unknown tool: ${name}` });
          return;
        }

        const result = await handler(args);
        res.json({
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        });
      } catch (error) {
        logger.error("Tool call error:", error);
        res.status(500).json({ 
          error: "Internal server error",
          message: error instanceof Error ? error.message : "Unknown error",
        });
      }
    });
  }

  public async start(): Promise<void> {
    if (this.running) {
      return;
    }

    return new Promise((resolve) => {
      this.httpServer = this.app.listen(this.port, () => {
        this.running = true;
        logger.info(`HTTP transport started on port ${this.port}`);
        resolve();
      });
    });
  }

  public async stop(): Promise<void> {
    if (!this.running) {
      return;
    }

    return new Promise((resolve) => {
      if (this.httpServer) {
        this.httpServer.close(() => {
          this.running = false;
          logger.info("HTTP transport stopped");
          resolve();
        });
      } else {
        resolve();
      }
    });
  }

  public isRunning(): boolean {
    return this.running;
  }
}
