import {
  IsString,
  IsEmail,
  MinLength,
  MaxLength,
  IsOptional,
  IsIn,
  IsInt,
  Min,
  Max,
  IsBoolean,
  IsArray,
  ArrayMaxSize,
  ArrayMinSize,
  ValidateNested,
  IsNumber,
} from "class-validator";
import { Type } from "class-transformer";
export class LoginDto {
  @IsEmail() @MaxLength(254) email!: string;
  @IsString() @MinLength(1) @MaxLength(128) password!: string;
}
export class RegisterDto extends LoginDto {
  @IsString() @MinLength(2) @MaxLength(120) full_name!: string;
  @IsOptional() @IsString() @MaxLength(40) phone?: string;
  @IsOptional() @IsString() @MaxLength(160) location?: string;
  @IsOptional()
  @IsString()
  @MinLength(2)
  @MaxLength(8)
  preferred_language?: string;
}
export class ProfileDto {
  @IsOptional() @IsString() @MinLength(2) @MaxLength(120) full_name?: string;
  @IsOptional() @IsString() @MaxLength(40) phone?: string;
  @IsOptional() @IsString() @MaxLength(160) location?: string;
  @IsOptional()
  @IsString()
  @MinLength(2)
  @MaxLength(8)
  preferred_language?: string;
}
export class CropDto {
  @IsOptional() @IsString() @MinLength(2) @MaxLength(100) name?: string;
  @IsOptional() @IsString() @MinLength(2) @MaxLength(100) model_signal?: string;
  @IsOptional() @IsString() @MaxLength(160) scientific_name?: string;
  @IsOptional() @IsString() @MaxLength(100) local_name?: string;
  @IsOptional() @IsString() @MaxLength(100) variety?: string;
  @IsOptional() @IsString() @MaxLength(160) location?: string;
  @IsOptional() @IsString() @MaxLength(100) plot_name?: string;
}
export class CropUpdateDto extends CropDto {
  @IsOptional()
  @IsIn(["healthy", "warning", "sick", "unknown"])
  status?: string;
  @IsOptional() @IsInt() @Min(0) @Max(100) latest_health_score?: number;
}
export class FeedbackDto {
  @IsIn(["confirmed", "rejected", "corrected"]) validation!: string;
  @IsOptional() @IsString() @MaxLength(100) corrected_crop?: string;
  @IsOptional() @IsString() @MaxLength(160) corrected_disease?: string;
  @IsOptional() @IsString() @MaxLength(1000) comment?: string;
  @IsOptional() @IsBoolean() useful_decisions?: boolean;
}
export class AnalyzeDto {
  @IsOptional() @IsString() @MaxLength(100) crop?: string;
  @IsOptional() @IsString() @MaxLength(100) crop_id?: string;
  @IsOptional() @IsString() @MaxLength(160) location?: string;
  @IsOptional() @IsString() @MaxLength(100) plot_name?: string;
  @IsOptional() @IsString() @MaxLength(4000) symptoms?: string;
  @IsOptional() @IsString() @MaxLength(4000) notes?: string;
}
export class TrainingConsentDto {
  @IsBoolean() consent_training!: boolean;
  @IsString() @MinLength(1) @MaxLength(100) notice_version!: string;
}
export class TrainingReviewDto {
  @IsString() @MinLength(1) @MaxLength(100) label_final!: string;
}
export class MessageDto {
  @IsIn(["user", "assistant"]) role!: string;
  @IsString() @MinLength(1) @MaxLength(4000) content!: string;
}
export class ContextDiagnosisDto {
  @IsOptional() @IsString() crop?: string;
  @IsOptional() @IsString() label?: string;
  @IsOptional() @IsNumber() @Min(0) @Max(1) confidence?: number;
  @IsOptional() @IsString() status?: string;
  @IsOptional() @IsString() @MaxLength(2000) summary?: string;
}
export class ChatContextDto {
  @IsOptional()
  @IsArray()
  @ArrayMaxSize(20)
  @IsString({ each: true })
  crop_names?: string[];
  @IsOptional()
  @ValidateNested()
  @Type(() => ContextDiagnosisDto)
  latest_diagnosis?: ContextDiagnosisDto;
}
export class ChatDto {
  @IsArray()
  @ArrayMinSize(1)
  @ArrayMaxSize(12)
  @ValidateNested({ each: true })
  @Type(() => MessageDto)
  messages!: MessageDto[];
  @IsOptional()
  @ValidateNested()
  @Type(() => ChatContextDto)
  context?: ChatContextDto;
}
