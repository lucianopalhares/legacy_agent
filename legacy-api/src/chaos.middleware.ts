import { Injectable, NestMiddleware } from '@nestjs/common';
import type { NextFunction, Request, Response } from 'express';

const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

// Simulates the bad days of a legacy system. Controlled by environment variables:
//   LATENCY_MS  fixed delay added to every call (default 0)
//   FAIL_RATE   probability 0..1 of answering 503 in plain text (default 0)
// Plus one deterministic trigger: customer "C500" always gets an HTML 500 page.
@Injectable()
export class ChaosMiddleware implements NestMiddleware {
  async use(req: Request, res: Response, next: NextFunction) {
    const latency = Number(process.env.LATENCY_MS ?? 0);
    if (latency > 0) await sleep(latency);

    if (req.query.cd_cli === 'C500') {
      res.status(500).type('html').send('<html><body><h1>500 - Internal Server Error</h1></body></html>');
      return;
    }
    if (Math.random() < Number(process.env.FAIL_RATE ?? 0)) {
      res.status(503).type('text').send('Service Unavailable');
      return;
    }
    next();
  }
}
