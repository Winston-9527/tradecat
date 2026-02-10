import { WebSocketServer, WebSocket } from "ws";
import { Transport } from "../server.js";
import { config } from "../config.js";
import { logger } from "../utils/logger.js";

interface WSClient {
  id: string;
  socket: WebSocket;
  subscriptions: Set<string>;
  isAlive: boolean;
}

export class WebSocketTransport implements Transport {
  private wss: WebSocketServer | null = null;
  private port: number;
  private running = false;
  private clients: Map<string, WSClient> = new Map();
  private heartbeatInterval: NodeJS.Timeout | null = null;

  constructor(port = config.server.wsPort) {
    this.port = port;
  }

  private setupWebSocket(): void {
    this.wss = new WebSocketServer({ port: this.port });

    this.wss.on("connection", (socket: WebSocket) => {
      const clientId = `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
      const client: WSClient = {
        id: clientId,
        socket,
        subscriptions: new Set(),
        isAlive: true,
      };

      this.clients.set(clientId, client);
      logger.info(`WebSocket client connected: ${clientId}`);

      socket.on("message", (data: Buffer) => {
        try {
          const message = JSON.parse(data.toString());
          this.handleMessage(clientId, message);
        } catch (error) {
          logger.error(`Invalid message from ${clientId}:`, error);
          socket.send(JSON.stringify({ error: "Invalid JSON" }));
        }
      });

      socket.on("pong", () => {
        const client = this.clients.get(clientId);
        if (client) {
          client.isAlive = true;
        }
      });

      socket.on("close", () => {
        this.clients.delete(clientId);
        logger.info(`WebSocket client disconnected: ${clientId}`);
      });

      socket.on("error", (error) => {
        logger.error(`WebSocket error for ${clientId}:`, error);
        this.clients.delete(clientId);
      });

      socket.send(JSON.stringify({
        event: "connected",
        clientId,
        message: "Connected to TradeCat MCP WebSocket",
      }));
    });

    this.heartbeatInterval = setInterval(() => {
      for (const [clientId, client] of this.clients) {
        if (!client.isAlive) {
          client.socket.terminate();
          this.clients.delete(clientId);
          logger.info(`Terminated inactive client: ${clientId}`);
          continue;
        }
        client.isAlive = false;
        client.socket.ping();
      }
    }, 30000);
  }

  private handleMessage(clientId: string, message: unknown): void {
    const client = this.clients.get(clientId);
    if (!client) return;

    const msg = message as { action?: string; symbol?: string; interval?: string };

    switch (msg.action) {
      case "subscribe": {
        if (msg.symbol) {
          const key = `${msg.symbol}:${msg.interval || "tick"}`;
          client.subscriptions.add(key);
          client.socket.send(JSON.stringify({
            event: "subscribed",
            symbol: msg.symbol,
            interval: msg.interval || "tick",
          }));
          logger.info(`Client ${clientId} subscribed to ${key}`);
        }
        break;
      }
      case "unsubscribe": {
        if (msg.symbol) {
          const key = `${msg.symbol}:${msg.interval || "tick"}`;
          client.subscriptions.delete(key);
          client.socket.send(JSON.stringify({
            event: "unsubscribed",
            symbol: msg.symbol,
            interval: msg.interval || "tick",
          }));
        }
        break;
      }
      case "ping": {
        client.socket.send(JSON.stringify({ event: "pong", timestamp: Date.now() }));
        break;
      }
      default: {
        client.socket.send(JSON.stringify({ error: "Unknown action" }));
      }
    }
  }

  public broadcast(data: unknown, filter?: { symbol?: string; interval?: string }): void {
    const message = JSON.stringify(data);

    for (const client of this.clients.values()) {
      if (filter?.symbol) {
        const key1 = `${filter.symbol}:${filter.interval || "tick"}`;
        const key2 = `${filter.symbol}:tick`;
        if (!client.subscriptions.has(key1) && !client.subscriptions.has(key2)) {
          continue;
        }
      }

      if (client.socket.readyState === WebSocket.OPEN) {
        try {
          client.socket.send(message);
        } catch (error) {
          logger.error(`Failed to send to client ${client.id}:`, error);
        }
      }
    }
  }

  public async start(): Promise<void> {
    if (this.running) {
      return;
    }

    this.setupWebSocket();
    this.running = true;
    logger.info(`WebSocket transport started on port ${this.port}`);
  }

  public async stop(): Promise<void> {
    if (!this.running) {
      return;
    }

    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval);
    }

    for (const client of this.clients.values()) {
      client.socket.close();
    }
    this.clients.clear();

    return new Promise((resolve) => {
      if (this.wss) {
        this.wss.close(() => {
          this.running = false;
          logger.info("WebSocket transport stopped");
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
