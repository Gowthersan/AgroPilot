import {
  ArgumentsHost,
  Catch,
  ExceptionFilter,
  HttpException,
  Logger,
} from "@nestjs/common";
@Catch()
export class ErrorFilter implements ExceptionFilter {
  private readonly logger = new Logger(ErrorFilter.name);
  catch(error: unknown, host: ArgumentsHost) {
    const http = host.switchToHttp(),
      res = http.getResponse(),
      req = http.getRequest();
    const status = error instanceof HttpException ? error.getStatus() : 500;
    const response =
      error instanceof HttpException ? error.getResponse() : undefined;
    const details = typeof response === "object"
      ? response as { message?: string | string[]; code?: string }
      : undefined;
    const message =
      typeof response === "string"
        ? response
        : details?.message;
    if (status >= 500) {
      const kind = error instanceof Error ? error.name : "UnknownError";
      const code =
        typeof error === "object" &&
        error !== null &&
        "code" in error &&
        /^P\d{4}$/.test(String(error.code))
          ? String(error.code)
          : undefined;
      this.logger.error(
        JSON.stringify({
          request_id: req.requestId,
          status,
          error_type: kind,
          code,
        }),
      );
    }
    res.status(status).json({
      status: "error",
      ...(details?.code && { code: details.code }),
      message:
        status >= 500
          ? "Service temporarily unavailable"
          : message || "Request failed",
    });
  }
}
