import { CanActivate, ExecutionContext, HttpException, Injectable } from "@nestjs/common";
import { Request, Response } from "express";

const windowMs = 60_000;
const maxAnalyses = 5;

@Injectable()
export class AnalysisRateLimitGuard implements CanActivate {
  private windowEndsAt = 0;
  private readonly counts = new Map<string, number>();

  canActivate(context: ExecutionContext): boolean {
    const http = context.switchToHttp();
    const { user } = http.getRequest<Request & { user: { id: string } }>();
    const now = Date.now();
    if (now >= this.windowEndsAt) {
      this.counts.clear();
      this.windowEndsAt = now + windowMs;
    }
    const attempts = this.counts.get(user.id) ?? 0;
    if (attempts >= maxAnalyses) {
      http.getResponse<Response>().setHeader(
        "Retry-After",
        Math.ceil((this.windowEndsAt - now) / 1000),
      );
      throw new HttpException(
        { message: "Too many analysis requests", code: "analysis_rate_limited" },
        429,
      );
    }
    this.counts.set(user.id, attempts + 1);
    return true;
  }
}
