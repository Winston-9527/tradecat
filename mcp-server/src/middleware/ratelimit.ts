import { Request, Response, NextFunction } from "express";
import { config } from "../config.js";
import { logger } from "../utils/logger.js";

interface RateLimitEntry {
  count: number;
  resetTime: number;
}

class RateLimiter {
  private requests: Map<string, RateLimitEntry> = new Map();
  private windowMs: number;
  private maxRequests: number;

  constructor(windowMs = 1000, maxRequests = 100) {
    this.windowMs = windowMs;
    this.maxRequests = maxRequests;

    setInterval(() => this.cleanup(), windowMs);
  }

  private cleanup(): void {
    const now = Date.now();
    for (const [key, entry] of this.requests) {
      if (entry.resetTime <= now) {
        this.requests.delete(key);
      }
    }
  }

  public isAllowed(key: string): boolean {
    const now = Date.now();
    const entry = this.requests.get(key);

    if (!entry || entry.resetTime <= now) {
      this.requests.set(key, {
        count: 1,
        resetTime: now + this.windowMs,
      });
      return true;
    }

    if (entry.count < this.maxRequests) {
      entry.count++;
      return true;
    }

    return false;
  }

  public getRemaining(key: string): number {
    const entry = this.requests.get(key);
    if (!entry) return this.maxRequests;
    return Math.max(0, this.maxRequests - entry.count);
  }
}

const rateLimiter = new RateLimiter(1000, config.auth.rateLimitPerSecond);

export function rateLimitMiddleware(req: Request, res: Response, next: NextFunction): void {
  const clientId = req.headers["x-api-key"] as string || req.ip || "unknown";

  if (!rateLimiter.isAllowed(clientId)) {
    logger.warn(`Rate limit exceeded for client: ${clientId}`);
    res.status(429).json({
      error: "Rate limit exceeded",
      retryAfter: Math.ceil(1000 / config.auth.rateLimitPerSecond),
    });
    return;
  }

  res.setHeader("X-RateLimit-Limit", config.auth.rateLimitPerSecond);
  res.setHeader("X-RateLimit-Remaining", rateLimiter.getRemaining(clientId));

  next();
}

export { rateLimiter };
