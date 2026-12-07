import {
  CanActivate,
  ExecutionContext,
  Injectable,
  UnauthorizedException,
} from "@nestjs/common";
import { createHash, randomBytes } from "crypto";
import { PrismaService } from "./prisma";
export const tokenHash = (token: string) =>
  createHash("sha256").update(token).digest("hex");
export const newToken = () => randomBytes(32).toString("base64url");
@Injectable()
export class AuthGuard implements CanActivate {
  constructor(private db: PrismaService) {}
  async canActivate(context: ExecutionContext) {
    const req = context.switchToHttp().getRequest();
    const token = /^Bearer ([A-Za-z0-9_-]+)$/.exec(
      req.headers.authorization || "",
    )?.[1];
    if (!token) throw new UnauthorizedException("Authentication required");
    const session = await this.db.session.findUnique({
      where: { token_hash: tokenHash(token) },
      include: { user: true },
    });
    if (!session || session.expires_at <= new Date())
      throw new UnauthorizedException("Invalid or expired session");
    req.user = session.user;
    req.sessionId = session.id;
    return true;
  }
}
