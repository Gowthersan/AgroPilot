import { Injectable } from "@nestjs/common";
import { User } from "@prisma/client";
import { PrismaService } from "../../prisma";
import { ProfileDto } from "../../dto";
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
export class UsersService {
  constructor(private db: PrismaService) {}
  async profile(user: User, data: ProfileDto) {
    return readUser(
      await this.db.user.update({ where: { id: user.id }, data }),
    );
  }
  async stats(user: User) {
    const rows = await this.db.diagnosis.findMany({
      where: { user_id: user.id },
      orderBy: { created_at: "desc" },
    });
    const counts = new Map<string, number>();
    for (const r of rows) {
      const crop = r.normalized_crop || r.crop_input || "unknown";
      counts.set(crop, (counts.get(crop) || 0) + 1);
    }
    return {
      total_diagnoses: rows.length,
      confirmed_diagnoses: rows.filter((x) => x.user_validation === "confirmed")
        .length,
      sick_count: rows.filter((x) => x.status === "sick").length,
      warning_count: rows.filter((x) => x.status === "warning").length,
      healthy_count: rows.filter((x) => x.status === "healthy").length,
      latest_diagnoses: rows.slice(0, 5).map((x) => ({
        id: x.id,
        crop: x.normalized_crop,
        status: x.status,
        health_score: x.health_score,
        created_at: x.created_at,
      })),
      top_crops: [...counts]
        .sort((a, b) => b[1] - a[1])
        .slice(0, 5)
        .map(([crop, count]) => ({ crop, count })),
      average_health_score: rows.length
        ? Math.round(
            (rows.reduce((sum, x) => sum + x.health_score, 0) / rows.length) *
              100,
          ) / 100
        : 0,
    };
  }
}
