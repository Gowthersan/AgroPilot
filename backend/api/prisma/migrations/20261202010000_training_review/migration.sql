ALTER TABLE "Diagnosis"
    ADD COLUMN "model_raw_output" JSONB,
    ADD COLUMN "plot_name" TEXT,
    ADD COLUMN "consent_training" BOOLEAN NOT NULL DEFAULT FALSE,
    ADD COLUMN "consent_training_recorded_at" TIMESTAMP(3),
    ADD COLUMN "consent_training_version" TEXT,
    ADD COLUMN "label_final" TEXT,
    ADD COLUMN "reviewed_by" TEXT,
    ADD COLUMN "reviewed_at" TIMESTAMP(3),
    ADD CONSTRAINT "Diagnosis_training_review_consistent" CHECK (
      ("label_final" IS NULL AND "reviewed_by" IS NULL AND "reviewed_at" IS NULL)
      OR ("label_final" IS NOT NULL AND "reviewed_by" IS NOT NULL AND "reviewed_at" IS NOT NULL)
    ),
    ADD CONSTRAINT "Diagnosis_training_consent_recorded" CHECK (
      NOT "consent_training" OR
      ("consent_training_recorded_at" IS NOT NULL AND "consent_training_version" IS NOT NULL)
    );
