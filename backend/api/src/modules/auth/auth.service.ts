import {
  BadRequestException,
  ConflictException,
  Injectable,
  UnauthorizedException,
} from "@nestjs/common";
import { Prisma, User } from "@prisma/client";
import * as bcrypt from "bcryptjs";
import { PrismaService } from "../../prisma";
import { newToken, tokenHash } from "../../auth";
import { LoginDto, RegisterDto } from "../../dto";
const readUser = ({
  id,
  full_name,
  email,
  phone,
  role,
  location,
  preferred_language,
  created_at,
}: User) => ({
  id,
  full_name,
  email,
  phone,
  role,
  location,
  preferred_language,
  created_at,
});
@Injectable()
export class AuthService {
  constructor(private db: PrismaService) {}
  private async issue(user: User) {
    const access_token = newToken();
    await this.db.session.create({
      data: {
        user_id: user.id,
        token_hash: tokenHash(access_token),
        expires_at: new Date(Date.now() + 24 * 60 * 60 * 1000),
      },
    });
    return { access_token, token_type: "bearer" };
  }
  async register(data: RegisterDto) {
    if (Buffer.byteLength(data.password, "utf8") > 72)
      throw new BadRequestException("Password exceeds 72 bytes");
    if (data.password.length < 8)
      throw new BadRequestException("Password must have at least 8 characters");
    const email = data.email.toLowerCase();
    if (await this.db.user.findUnique({ where: { email } }))
      throw new ConflictException("Email already registered");
    try {
      const user = await this.db.user.create({
        data: {
          ...data,
          email,
          role: "farmer",
          password: undefined,
          password_hash: await bcrypt.hash(data.password, 12),
        } as Prisma.UserCreateInput,
      });
      return { ...(await this.issue(user)), user: readUser(user) };
    } catch (e) {
      if (
        e instanceof Prisma.PrismaClientKnownRequestError &&
        e.code === "P2002"
      )
        throw new ConflictException("Email already registered");
      throw e;
    }
  }
  async login(data: LoginDto) {
    if (Buffer.byteLength(data.password, "utf8") > 72)
      throw new UnauthorizedException("Invalid email or password");
    const user = await this.db.user.findUnique({
      where: { email: data.email.toLowerCase() },
    });
    if (!user || !(await bcrypt.compare(data.password, user.password_hash)))
      throw new UnauthorizedException("Invalid email or password");
    return { ...(await this.issue(user)), user: readUser(user) };
  }
  me(user: User) {
    return readUser(user);
  }
  async refresh(user: User, sessionId: string) {
    const access_token = newToken();
    await this.db.$transaction(async (tx) => {
      const removed = await tx.session.deleteMany({
        where: { id: sessionId, user_id: user.id },
      });
      if (removed.count !== 1)
        throw new UnauthorizedException("Invalid or expired session");
      await tx.session.create({
        data: {
          user_id: user.id,
          token_hash: tokenHash(access_token),
          expires_at: new Date(Date.now() + 86400000),
        },
      });
    });
    return { access_token, token_type: "bearer" };
  }
  async logout(sessionId: string) {
    await this.db.session.deleteMany({ where: { id: sessionId } });
    return { status: "success", message: "Logged out" };
  }
}
