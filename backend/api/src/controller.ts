import {
  Body,
  Controller,
  HttpCode,
  Get,
  Param,
  Patch,
  Post,
  Query,
  Req,
  UploadedFile,
  UseGuards,
  UseInterceptors,
  BadRequestException,
  ServiceUnavailableException,
} from "@nestjs/common";
import { FileInterceptor } from "@nestjs/platform-express";
import { AuthGuard } from "./auth";
import { AnalysisRateLimitGuard } from "./analysis-rate-limit.guard";
import { AuthService } from "./modules/auth/auth.service";
import { UsersService } from "./modules/users/users.service";
import { CropsService } from "./modules/crops/crops.service";
import { DiagnosisService } from "./modules/diagnosis/diagnosis.service";
import { PrismaService } from "./prisma";
import { MlService } from "./ml";
import {
  AnalyzeDto,
  ChatDto,
  CropDto,
  CropUpdateDto,
  FeedbackDto,
  LoginDto,
  ProfileDto,
  RegisterDto,
  TrainingConsentDto,
  TrainingReviewDto,
} from "./dto";
@Controller()
export class ApiController {
  constructor(
    private auth: AuthService,
    private users: UsersService,
    private cropsService: CropsService,
    private diagnosisService: DiagnosisService,
    private ml: MlService,
    private db: PrismaService,
  ) {}
  @Post("auth/register") register(@Body() data: RegisterDto) {
    return this.auth.register(data);
  }
  @Post("auth/login")
  @HttpCode(200)
  login(@Body() data: LoginDto) {
    return this.auth.login(data);
  }
  @Get("auth/me") @UseGuards(AuthGuard) authMe(@Req() req: any) {
    return this.auth.me(req.user);
  }
  @Post("auth/refresh")
  @HttpCode(200)
  @UseGuards(AuthGuard)
  refresh(@Req() req: any) {
    return this.auth.refresh(req.user, req.sessionId);
  }
  @Post("auth/logout")
  @HttpCode(200)
  @UseGuards(AuthGuard)
  logout(@Req() req: any) {
    return this.auth.logout(req.sessionId);
  }
  @Get("users/me") @UseGuards(AuthGuard) me(@Req() req: any) {
    return this.auth.me(req.user);
  }
  @Patch("users/me") @UseGuards(AuthGuard) profile(
    @Req() req: any,
    @Body() data: ProfileDto,
  ) {
    return this.users.profile(req.user, data);
  }
  @Get("users/me/stats") @UseGuards(AuthGuard) stats(@Req() req: any) {
    return this.users.stats(req.user);
  }
  @Get("crops/signals") signals() {
    return this.cropsService.signals();
  }
  @Get("crops") @UseGuards(AuthGuard) crops(@Req() req: any) {
    return this.cropsService.crops(req.user);
  }
  @Post("crops/model-defaults")
  @HttpCode(200)
  @UseGuards(AuthGuard)
  defaults(@Req() req: any) {
    return this.cropsService.defaultCrops(req.user);
  }
  @Post("crops") @UseGuards(AuthGuard) createCrop(
    @Req() req: any,
    @Body() data: CropDto,
  ) {
    return this.cropsService.createCrop(req.user, data);
  }
  @Patch("crops/:id") @UseGuards(AuthGuard) updateCrop(
    @Req() req: any,
    @Param("id") id: string,
    @Body() data: CropUpdateDto,
  ) {
    return this.cropsService.updateCrop(req.user, id, data);
  }
  @Post("diagnosis/analyze")
  @HttpCode(200)
  @UseGuards(AuthGuard, AnalysisRateLimitGuard)
  @UseInterceptors(
    FileInterceptor("file", { limits: { fileSize: 10 * 1024 * 1024 } }),
  )
  analyze(
    @Req() req: any,
    @UploadedFile() file: Express.Multer.File,
    @Body() data: AnalyzeDto,
  ) {
    return this.diagnosisService.analyze(
      req.user,
      file,
      data,
      req.res.getHeader("X-Request-ID"),
    );
  }
  @Get("diagnosis/history") @UseGuards(AuthGuard) history(
    @Req() req: any,
    @Query("skip") skip = "0",
    @Query("limit") limit = "20",
  ) {
    const s = Number(skip),
      l = Number(limit);
    if (
      !Number.isInteger(s) ||
      s < 0 ||
      !Number.isInteger(l) ||
      l < 1 ||
      l > 100
    )
      throw new BadRequestException("Invalid pagination");
    return this.diagnosisService.history(req.user, s, l);
  }
  @Get("diagnosis/:id") @UseGuards(AuthGuard) diagnosis(
    @Req() req: any,
    @Param("id") id: string,
  ) {
    return this.diagnosisService.diagnosis(req.user, id);
  }
  @Post("diagnosis/:id/feedback") @UseGuards(AuthGuard) addFeedback(
    @Req() req: any,
    @Param("id") id: string,
    @Body() data: FeedbackDto,
  ) {
    return this.diagnosisService.addFeedback(req.user, id, data);
  }
  @Get("feedback") @UseGuards(AuthGuard) feedback(@Req() req: any) {
    return this.diagnosisService.feedback(req.user);
  }
  @Get("admin/export-training-data") @UseGuards(AuthGuard) training(
    @Req() req: any,
    @Query("after") after?: string,
  ) {
    return this.diagnosisService.export(req.user, after);
  }
  @Patch("diagnosis/:id/training-consent") @UseGuards(AuthGuard) trainingConsent(
    @Req() req: any,
    @Param("id") id: string,
    @Body() data: TrainingConsentDto,
  ) {
    return this.diagnosisService.trainingConsent(req.user, id, data);
  }
  @Patch("admin/diagnosis/:id/training-review") @UseGuards(AuthGuard) trainingReview(
    @Req() req: any,
    @Param("id") id: string,
    @Body() data: TrainingReviewDto,
  ) {
    return this.diagnosisService.trainingReview(req.user, id, data);
  }
  @Get("admin/diagnosis/:id/training-review") @UseGuards(AuthGuard) trainingReviewImage(
    @Req() req: any,
    @Param("id") id: string,
  ) {
    return this.diagnosisService.trainingReviewImage(req.user, id);
  }
  @Post("assistant/chat")
  @HttpCode(200)
  @UseGuards(AuthGuard)
  chat(@Req() req: any, @Body() data: ChatDto) {
    return this.ml.chat(
      { full_name: req.user.full_name, location: req.user.location },
      data,
      req.res.getHeader("X-Request-ID"),
    );
  }
  @Get("health") async health() {
    const ml = await this.checkDependencies();
    return { status: "ok", database: true, models: ml.models ?? {} };
  }

  @Get("health/live") live() {
    return { status: "ok" };
  }

  @Get("health/ready") async ready() {
    await this.checkDependencies("/health/ready");
    return { status: "ready" };
  }

  private async checkDependencies(path?: "/health/ready") {
    const [database, ml] = await Promise.all([
      this.db.$queryRaw`SELECT 1`.then(() => true, () => false),
      this.ml.health(path),
    ]);
    if (!database || ml === undefined) {
      throw new ServiceUnavailableException("Database or ML service unavailable");
    }
    return ml;
  }
}
