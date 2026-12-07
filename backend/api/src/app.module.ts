import { Module } from "@nestjs/common";
import { ApiController } from "./controller";
import { AuthService } from "./modules/auth/auth.service";
import { UsersService } from "./modules/users/users.service";
import { CropsService } from "./modules/crops/crops.service";
import { DiagnosisService } from "./modules/diagnosis/diagnosis.service";
import { PrismaService } from "./prisma";
import { AuthGuard } from "./auth";
import { AnalysisRateLimitGuard } from "./analysis-rate-limit.guard";
import { StorageService } from "./storage";
import { MlService } from "./ml";
@Module({
  controllers: [ApiController],
  providers: [
    AuthService,
    UsersService,
    CropsService,
    DiagnosisService,
    PrismaService,
    AuthGuard,
    AnalysisRateLimitGuard,
    StorageService,
    MlService,
  ],
})
export class AppModule {}
