import { Request, Response, NextFunction } from "express";
import { config } from "../config.js";
import { logger } from "../utils/logger.js";

export function authMiddleware(req: Request, res: Response, next: NextFunction): void {
  const apiKey = req.headers["x-api-key"] as string;

  if (!apiKey) {
    logger.warn("Request without API key");
    res.status(401).json({ error: "API key required" });
    return;
  }

  if (!config.auth.apiKeys.includes(apiKey)) {
    logger.warn(`Invalid API key: ${apiKey.substring(0, 8)}...`);
    res.status(403).json({ error: "Invalid API key" });
    return;
  }

  next();
}

export function optionalAuthMiddleware(req: Request, _res: Response, next: NextFunction): void {
  const apiKey = req.headers["x-api-key"] as string;

  if (apiKey && config.auth.apiKeys.includes(apiKey)) {}

  next();
}
