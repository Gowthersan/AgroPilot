import {
  BadRequestException,
  HttpException,
  Injectable,
  ServiceUnavailableException,
} from "@nestjs/common";
@Injectable()
export class MlService {
  async health(path: "/health" | "/health/ready" = "/health"): Promise<{ models?: unknown } | undefined> {
    const start = Date.now();
    try {
      const response = await fetch(
        `${process.env.ML_SERVICE_URL || "http://127.0.0.1:8000"}${path}`,
        { signal: AbortSignal.timeout(5000) },
      );
      if (!response.ok) throw new Error("ML health check failed");
      const result = await response.json() as { models?: unknown };
      console.log(JSON.stringify({ event: "ml.health", success: true, duration_ms: Date.now() - start }));
      return result;
    } catch {
      console.error(JSON.stringify({ event: "ml.health", success: false, duration_ms: Date.now() - start }));
      return undefined;
    }
  }
  private async call(
    path: string,
    body: BodyInit,
    requestId?: string,
    json = false,
  ): Promise<any> {
    const start = Date.now();
    try {
      const headers: Record<string, string> = {
        "X-Internal-Token": process.env.ML_INTERNAL_TOKEN!,
      };
      if (requestId) headers["X-Request-ID"] = requestId;
      if (json) headers["Content-Type"] = "application/json";
      const response = await fetch(
        `${process.env.ML_SERVICE_URL || "http://127.0.0.1:8000"}${path}`,
        { method: "POST", headers, body, signal: AbortSignal.timeout(120000) },
      );
      if (path === "/internal/inference" && [422, 503].includes(response.status)) {
        const error: { code?: string } = await response.json().catch(() => ({}));
        if (response.status === 422 && error?.code === "unsupported_crop") {
          throw new HttpException({ message: "Crop not supported", code: error.code }, 422);
        }
        if (response.status === 422 && error?.code === "low_quality_image") {
          throw new HttpException({ message: "Please take a clearer photo", code: error.code }, 422);
        }
        if (response.status === 503 && error?.code === "model_unavailable") {
          throw new ServiceUnavailableException({ code: error.code });
        }
      }
      if (
        response.status === 400 ||
        response.status === 413 ||
        response.status === 415 ||
        response.status === 422
      )
        throw new BadRequestException("Invalid analysis input");
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const result = await response.json();
      console.log(
        JSON.stringify({
          event: "ml.request",
          path,
          success: true,
          duration_ms: Date.now() - start,
        }),
      );
      return result;
    } catch (error) {
      console.error(
        JSON.stringify({
          event: "ml.request",
          path,
          success: false,
          duration_ms: Date.now() - start,
        }),
      );
      if (error instanceof HttpException) throw error;
      throw new ServiceUnavailableException("Analysis service unavailable");
    }
  }
  inference(
    file: Express.Multer.File,
    fields: Record<string, string | undefined>,
    requestId?: string,
  ) {
    const body = new FormData();
    body.append(
      "file",
      new Blob([new Uint8Array(file.buffer)], { type: file.mimetype }),
      file.originalname || "image",
    );
    for (const [k, v] of Object.entries(fields)) if (v) body.append(k, v);
    return this.call("/internal/inference", body, requestId);
  }
  chat(
    user: { full_name: string; location: string | null },
    payload: unknown,
    requestId?: string,
  ) {
    return this.call(
      "/internal/chat",
      JSON.stringify({ user, payload }),
      requestId,
      true,
    );
  }
}
