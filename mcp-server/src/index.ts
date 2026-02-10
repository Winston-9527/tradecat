#!/usr/bin/env node

import { getServer } from "./server.js";
import { HTTPTransport } from "./transport/http.js";
import { SSETransport } from "./transport/sse.js";
import { WebSocketTransport } from "./transport/ws.js";
import { config, validateConfig } from "./config.js";
import { logger } from "./utils/logger.js";

async function main(): Promise<void> {
  try {
    validateConfig();

    const server = getServer();

    const httpTransport = new HTTPTransport(config.server.httpPort);
    const sseTransport = new SSETransport(config.server.ssePort);
    const wsTransport = new WebSocketTransport(config.server.wsPort);

    server.addTransport(httpTransport);
    server.addTransport(sseTransport);
    server.addTransport(wsTransport);

    process.on("SIGINT", async () => {
      logger.info("Received SIGINT, shutting down gracefully...");
      await server.stop();
      process.exit(0);
    });

    process.on("SIGTERM", async () => {
      logger.info("Received SIGTERM, shutting down gracefully...");
      await server.stop();
      process.exit(0);
    });

    await server.start();

    logger.info("========================================");
    logger.info("TradeCat MCP Server Started Successfully");
    logger.info("========================================");
    logger.info(`HTTP API:    http://localhost:${config.server.httpPort}`);
    logger.info(`SSE Stream:  http://localhost:${config.server.ssePort}/sse/subscribe`);
    logger.info(`WebSocket:   ws://localhost:${config.server.wsPort}`);
    logger.info("========================================");
  } catch (error) {
    logger.error("Failed to start server:", error);
    process.exit(1);
  }
}

main();
