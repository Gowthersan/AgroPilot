import "reflect-metadata";
import { config } from "dotenv";
import { resolve } from "path";
config({ path: resolve(__dirname, "../../.env") });
import { NestFactory } from "@nestjs/core";
import { ValidationPipe } from "@nestjs/common";
import { ErrorFilter } from "./error-filter";
import { AppModule } from "./app.module";
import { randomUUID } from "crypto";

async function bootstrap() {
  const required = [
    "DATABASE_URL",
    "ML_INTERNAL_TOKEN",
    "AWS_ACCESS_KEY_ID",
    "AWS_SECRET_ACCESS_KEY",
    "AWS_ENDPOINT_URL_S3",
    "AWS_REGION",
  ];
  const missing = required.filter((key) => !process.env[key]);
  if (missing.length)
    throw new Error(`Missing required configuration: ${missing.join(", ")}`);
  const app = await NestFactory.create(AppModule);
  app.useGlobalFilters(new ErrorFilter());
  app.setGlobalPrefix("api/v1");
  app.useGlobalPipes(
    new ValidationPipe({
      whitelist: true,
      forbidNonWhitelisted: true,
      transform: true,
    }),
  );
  app.use((req: any, res: any, next: () => void) => {
    const id = /^[a-zA-Z0-9._-]{1,100}$/.test(req.get("X-Request-ID") || "")
      ? req.get("X-Request-ID")
      : randomUUID();
    const start = Date.now();
    req.requestId = id;
    res.setHeader("X-Request-ID", id);
    res.on("finish", () =>
      console.log(
        JSON.stringify({
          event: "http.request",
          request_id: id,
          method: req.method,
          path: req.path,
          status: res.statusCode,
          duration_ms: Date.now() - start,
        }),
      ),
    );
    next();
  });
  const origins = process.env.BACKEND_CORS_ORIGINS;
  app.enableCors({ origin: origins ? JSON.parse(origins) : false });
  await app.listen(
    Number(process.env.API_PORT || 3001),
    process.env.API_HOST || "0.0.0.0",
  );
}
void bootstrap();
