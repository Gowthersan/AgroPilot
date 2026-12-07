import {
  BadRequestException,
  ForbiddenException,
  Injectable,
  NotFoundException,
} from "@nestjs/common";
import { User } from "@prisma/client";
import { randomUUID } from "crypto";
import { PrismaService } from "../../prisma";
import { FeedbackDto, AnalyzeDto, TrainingConsentDto, TrainingReviewDto } from "../../dto";
import { StorageService } from "../../storage";
import { MlService } from "../../ml";
const list = <T>(items: T[]) => ({
  status: "success",
  items,
  total: items.length,
});
const trainingLabels: Readonly<Record<string, readonly string[]>> = {
  manioc: ["bacterial_blight", "brown_streak", "green_mite", "mosaic", "healthy"],
  "maïs": ["gray_leaf_spot", "common_rust", "northern_leaf_blight", "healthy"],
};
const exportBatchSize = 100;
@Injectable()
export class DiagnosisService {
  constructor(
    private db: PrismaService,
    private storage: StorageService,
    private ml: MlService,
  ) {}
  async analyze(
    user: User,
    file: Express.Multer.File,
    fields: AnalyzeDto,
    requestId?: string,
  ) {
    if (!file || !file.buffer.length)
      throw new BadRequestException("Image required");
    if (
      !["image/jpeg", "image/png", "image/webp", "image/jpg"].includes(
        file.mimetype,
      )
    )
      throw new BadRequestException(
        "Only JPEG, PNG and WEBP images are supported",
      );
    const crop = fields.crop_id
      ? await this.db.crop.findFirst({
          where: { id: fields.crop_id, user_id: user.id },
        })
      : undefined;
    if (fields.crop_id && !crop) throw new NotFoundException("Crop not found");
    const id = "dgn_" + randomUUID();
    const cropInput = fields.crop || crop?.model_signal || crop?.name;
    const result = await this.ml.inference(
      file,
      { ...fields, crop: cropInput, diagnosis_id: id, user_id: user.id },
      requestId,
    );
    if (
      result.diagnosis_id !== id ||
      !result.prediction ||
      !result.model ||
      !result.analysis ||
      !Array.isArray(result.decisions)
    )
      throw new BadRequestException("Invalid analysis response");
    const key = `diagnoses/${user.id}/${id}/image`;
    await this.storage.put(key, file.buffer, file.mimetype);
    try {
      await this.db.$transaction(async (tx) => {
        await tx.diagnosis.create({
          data: {
            id,
            user_id: user.id,
            crop_id: crop?.id,
            crop_input: cropInput,
            normalized_crop: result.crop?.normalized,
            image_key: key,
            selected_model: result.model.selected_model,
            model_predictions: result.model.predictions,
            model_raw_output: result.model.raw_output ?? undefined,
            plot_name: fields.plot_name?.trim() || crop?.plot_name?.trim() || undefined,
            top_prediction: result.model.predictions?.[0],
            confidence: result.prediction.confidence,
            health_score: result.prediction.health_score,
            severity: result.prediction.severity,
            status: result.prediction.status,
            symptoms: result.analysis.observed_symptoms,
            brief_diagnosis: result.analysis.brief_diagnosis,
            decisions: result.decisions,
            warnings: result.warnings,
            llm_summary: {
              ...result.analysis,
              decisions: result.decisions,
              warnings: result.warnings,
              _advisor: result.advisor,
            },
          },
        });
        if (crop)
          await tx.crop.update({
            where: { id: crop.id },
            data: {
              status: result.prediction.status,
              latest_health_score: result.prediction.health_score,
            },
          });
      });
    } catch (e) {
      await this.storage.remove(key).catch(() => undefined);
      throw e;
    }
    console.log(
      JSON.stringify({
        event: "diagnosis.response",
        request_id: requestId,
        ...result,
      }),
    );
    return result;
  }
  private async diagnosisRead(item: any) {
    const { image_key, ...data } = item;
    return { ...data, image_urls: [await this.storage.url(image_key)] };
  }
  async history(user: User, skip: number, limit: number) {
    const where = { user_id: user.id };
    const [items, total] = await Promise.all([
      this.db.diagnosis.findMany({
        where,
        orderBy: { created_at: "desc" },
        skip,
        take: limit,
      }),
      this.db.diagnosis.count({ where }),
    ]);
    return {
      status: "success",
      items: await Promise.all(items.map((x) => this.diagnosisRead(x))),
      total,
    };
  }
  async diagnosis(user: User, id: string) {
    const item = await this.db.diagnosis.findFirst({
      where: { id, user_id: user.id },
    });
    if (!item) throw new NotFoundException("Diagnosis not found");
    return this.diagnosisRead(item);
  }
  async addFeedback(user: User, id: string, data: FeedbackDto) {
    const item = await this.db.diagnosis.findFirst({
      where: { id, user_id: user.id },
    });
    if (!item) throw new NotFoundException("Diagnosis not found");
    return this.db.$transaction(async (tx) => {
      const feedback = await tx.feedback.create({
        data: { ...data, diagnosis_id: id, user_id: user.id },
      });
      await tx.diagnosis.update({
        where: { id },
        data: {
          user_validation: data.validation,
          user_comment: data.comment || data.corrected_disease,
        },
      });
      return feedback;
    });
  }
  async feedback(user: User) {
    return list(
      await this.db.feedback.findMany({
        where: { user_id: user.id },
        orderBy: { created_at: "desc" },
      }),
    );
  }
  async trainingConsent(user: User, id: string, data: TrainingConsentDto) {
    const version = data.notice_version.trim();
    if (!version) throw new BadRequestException("Consent notice version required");
    const result = await this.db.diagnosis.updateMany({
      where: { id, user_id: user.id },
      data: {
        consent_training: data.consent_training,
        consent_training_recorded_at: new Date(),
        consent_training_version: version,
      },
    });
    if (!result.count) throw new NotFoundException("Diagnosis not found");
    return { consent_training: data.consent_training };
  }
  async trainingReview(user: User, id: string, data: TrainingReviewDto) {
    if (user.role !== "technician")
      throw new ForbiddenException("Agricultural technician required");
    const item = await this.db.diagnosis.findFirst({
      where: { id, consent_training: true, plot_name: { not: null } },
      select: { normalized_crop: true },
    });
    if (!item) throw new NotFoundException("Diagnosis not found");
    const allowed = trainingLabels[item.normalized_crop ?? ""] ?? [];
    if (!allowed.includes(data.label_final))
      throw new BadRequestException("Label does not match the diagnosis crop");
    return this.db.diagnosis.update({
      where: { id, consent_training: true },
      data: { label_final: data.label_final, reviewed_by: user.id, reviewed_at: new Date() },
      select: { id: true, label_final: true, reviewed_at: true },
    });
  }
  async trainingReviewImage(user: User, id: string) {
    if (user.role !== "technician")
      throw new ForbiddenException("Agricultural technician required");
    const item = await this.db.diagnosis.findFirst({
      where: { id, consent_training: true, plot_name: { not: null } },
      select: { image_key: true, normalized_crop: true, plot_name: true, created_at: true },
    });
    if (!item) throw new NotFoundException("Diagnosis not found");
    const { image_key, ...details } = item;
    return { ...details, image_url: await this.storage.url(image_key) };
  }
  async export(user: User, after?: string) {
    if (user.role !== "admin")
      throw new ForbiddenException("Administrator required");
    const items = await this.db.diagnosis.findMany({
      where: {
        id: after ? { gt: after } : undefined,
        consent_training: true,
        label_final: { not: null },
        plot_name: { not: null },
      },
      orderBy: { id: "asc" },
      take: exportBatchSize + 1,
    });
    const batch = items.slice(0, exportBatchSize);
    const candidates = await Promise.all(batch.map(async (x) => ({
      diagnosis_id: x.id,
      image_url: await this.storage.url(x.image_key),
      crop: x.normalized_crop,
      plot_name: x.plot_name,
      predicted_label: (x.top_prediction as any)?.raw_label || null,
      label_final: x.label_final,
      model_raw_output: x.model_raw_output,
      confidence: x.confidence,
      reviewed_at: x.reviewed_at,
      created_at: x.created_at,
    })));
    return {
      items: candidates,
      next_cursor: items.length > exportBatchSize ? batch.at(-1)?.id : null,
    };
  }
}
