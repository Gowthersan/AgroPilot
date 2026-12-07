import { Injectable, ServiceUnavailableException } from "@nestjs/common";
import {
  S3Client,
  PutObjectCommand,
  GetObjectCommand,
  DeleteObjectCommand,
} from "@aws-sdk/client-s3";
import { getSignedUrl } from "@aws-sdk/s3-request-presigner";
@Injectable()
export class StorageService {
  private client = new S3Client({
    region: process.env.AWS_REGION,
    endpoint: process.env.AWS_ENDPOINT_URL_S3,
    forcePathStyle: true,
  });
  private bucket = process.env.NEON_STORAGE_BUCKET || "agropilot";
  async put(key: string, body: Buffer, contentType: string) {
    await this.operation("put", () =>
      this.client.send(
        new PutObjectCommand({
          Bucket: this.bucket,
          Key: key,
          Body: body,
          ContentType: contentType,
        }),
      ),
    );
  }
  async remove(key: string) {
    await this.operation("delete", () =>
      this.client.send(
        new DeleteObjectCommand({ Bucket: this.bucket, Key: key }),
      ),
    );
  }
  async url(key: string) {
    return this.operation("sign", () =>
      getSignedUrl(
        this.client,
        new GetObjectCommand({ Bucket: this.bucket, Key: key }),
        { expiresIn: 300 },
      ),
    );
  }
  private async operation<T>(name: string, fn: () => Promise<T>): Promise<T> {
    const start = Date.now();
    try {
      const result = await fn();
      console.log(
        JSON.stringify({
          event: "storage." + name,
          success: true,
          duration_ms: Date.now() - start,
        }),
      );
      return result;
    } catch {
      console.error(
        JSON.stringify({
          event: "storage." + name,
          success: false,
          duration_ms: Date.now() - start,
        }),
      );
      throw new ServiceUnavailableException("Image storage unavailable");
    }
  }
}
