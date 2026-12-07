import {
  BadRequestException,
  Injectable,
  NotFoundException,
  UnprocessableEntityException,
} from "@nestjs/common";
import { User } from "@prisma/client";
import { PrismaService } from "../../prisma";
import { CropDto, CropUpdateDto } from "../../dto";
import { signals, canonical } from "../../signals";
const list = <T>(items: T[]) => ({
  status: "success",
  items,
  total: items.length,
});
@Injectable()
export class CropsService {
  constructor(private db: PrismaService) {}
  signals() {
    return list(signals);
  }
  async crops(user: User) {
    return list(
      await this.db.crop.findMany({
        where: { user_id: user.id },
        orderBy: { created_at: "desc" },
      }),
    );
  }
  async defaultCrops(user: User) {
    return this.db.$transaction(async (tx) => {
      await tx.$executeRaw`SELECT pg_advisory_xact_lock(hashtext(${user.id}))`;
      const existing = await tx.crop.findMany({ where: { user_id: user.id } });
      const items = [];
      for (const signal of signals) {
        let crop = existing.find(
          (c) =>
            c.model_signal === signal.model_signal ||
            canonical(c.name) === signal.model_signal,
        );
        if (!crop)
          crop = await tx.crop.create({
            data: {
              user_id: user.id,
              name: signal.display_name,
              model_signal: signal.model_signal,
            },
          });
        items.push(crop);
      }
      return list(items);
    });
  }

  async createCrop(user: User, data: CropDto) {
    if (!data.name && !data.model_signal)
      throw new BadRequestException("name or model_signal is required");
    const signal = canonical(data.model_signal || data.name);
    if (data.model_signal && !signal)
      throw new UnprocessableEntityException("Unsupported model_signal");
    return this.db.crop.create({
      data: {
        ...data,
        user_id: user.id,
        name:
          data.name ||
          signals.find((s) => s.model_signal === signal)!.display_name,
        model_signal: signal,
      },
    });
  }
  async updateCrop(user: User, id: string, data: CropUpdateDto) {
    const crop = await this.db.crop.findFirst({
      where: { id, user_id: user.id },
    });
    if (!crop) throw new NotFoundException("Crop not found");
    let model_signal =
      data.model_signal === undefined
        ? undefined
        : canonical(data.model_signal);
    if (data.model_signal && !model_signal)
      throw new UnprocessableEntityException("Unsupported model_signal");
    if (data.name && !data.model_signal) model_signal = canonical(data.name);
    return this.db.crop.update({
      where: { id },
      data: { ...data, model_signal },
    });
  }
}
