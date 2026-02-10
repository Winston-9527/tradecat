import express, { Request, Response } from "express";
import { Transport } from "../server.js";
import { config } from "../config.js";
import { logger } from "../utils/logger.js";

interface SSEClient {
  id: string;
  response: Response;
  symbol?: string;
  interval?: string;
}

export class SSETransport implements Transport {
  private app: express.Application;
  private httpServer: ReturnType<express.Application["listen"] > | null = null;
  private port: number;
  private running = false;
  private clients: Map<string, SSEClient> = new Map();

  constructor(port = config.server.ssePort) {
    this.port = port;
    this.app = express();
    this.setupRoutes();
  }

  private setupRoutes(): void {
    this.app.get("/sse/subscribe", (req: Request, res: Response) => {
      const { symbol, interval = "1m" } = req.query;

      if (!symbol) {
        res.status(400).json({ error: "Symbol parameter required" });
        return;
      }

      res.writeHead(200, {
        "Content-Type": "text/event-stream",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "X-Accel-Buffering": "no",
      });

      const clientId = `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
      const client: SSEClient = {
        id: clientId,
        response: res,
        symbol: symbol as string,
        interval: interval as string,
      };

      this.clients.set(clientId, client);
      logger.info(`SSE client connected: ${clientId}, symbol: ${symbol}`);

      res.write(`event: connected\ndata: ${JSON.stringify({ clientId, symbol, interval })}\n\n`);

      req.on("close", () => {
        this.clients.delete(clientId);
        logger.info(`SSE client disconnected: ${clientId}`);
      });

      req.on("error", (error) => {
        logger.error(`SSE client error: ${clientId}`, error);
        this.clients.delete(clientId);
      });
    });

    this.app.get("/sse/clients", (_req: Request, res: Response) => {
      res.json({
        count: this.clients.size,
        clients: Array.from(this.clients.values()).map(c => ({
          id: c.id,
          symbol: c.symbol,
          interval: c.interval,
        })),
      });
    });
  }

  public broadcast(data: unknown, filter?: { symbol?: string }): void {
    const message = `event: data\ndata: ${JSON.stringify(data)}\n\n`;

    for (const client of this.clients.values()) {
      if (filter?.symbol && client.symbol !== filter.symbol) {
        continue;
      }

      try {
        client.response.write(message);
      } catch (error) {
        logger.error(`Failed to send to client ${client.id}:`, error);
        this.clients.delete(client.id);
      }
    }
  }

  public async start(): Promise<void> {
    if (this.running) {
      return;
    }

    return new Promise((resolve) => {
      this.httpServer = this.app.listen(this.port, () => {
        this.running = true;
        logger.info(`SSE transport started on port ${this.port}`);
        resolve();
      });
    });
  }

  public async stop(): Promise<void> {
    if (!this.running) {
      return;
    }

    for (const client of this.clients.values()) {
      try {
        client.response.end();
      } catch {}
    }
    this.clients.clear();

    return new Promise((resolve) => {
      if (this.httpServer) {
        this.httpServer.close(() => {
          this.running = false;
          logger.info("SSE transport stopped");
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
