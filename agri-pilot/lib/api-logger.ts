import { API_BASE_URL } from "@/lib/api-config";

const REDACTED = "[REDACTED]";
const SENSITIVE_PATTERNS = [
  /Bearer\s+[A-Za-z0-9._-]+/gi,
  /"access_token"\s*:\s*"[^"]+"/gi,
  /"password"\s*:\s*"[^"]+"/gi,
  /"authorization"\s*:\s*"[^"]+"/gi,
];

export function redactLogValue(value: string) {
  return SENSITIVE_PATTERNS.reduce((current, pattern) => current.replace(pattern, REDACTED), value);
}

export function logApiStart(method: string, path: string) {
  if (__DEV__) {
    console.log(`[API] ${method} ${API_BASE_URL}${path} started`);
  }
}

export function logApiSuccess(
  method: string,
  path: string,
  status: number,
  durationMs: number,
  requestId?: string,
  backendInstance?: string,
) {
  if (__DEV__) {
    console.log(
      `[API] ${method} ${path} ${status} ${durationMs}ms request_id=${requestId ?? "unknown"} backend=${backendInstance ?? "unknown"}`,
    );
  }
}

export function logApiFailure(
  status: number,
  path: string,
  message: string,
  requestId?: string,
  backendInstance?: string,
) {
  if (__DEV__) {
    console.log(
      `[API] error ${status} ${path} request_id=${requestId ?? "unknown"} backend=${backendInstance ?? "unknown"} - ${redactLogValue(message)}`,
    );
  }
}

export function logDiagnosisSummary(
  cropId: string,
  selectedModel: string,
  severity: string,
  advisorSource: string,
) {
  if (__DEV__) {
    console.log(
      `[DIAGNOSIS] crop_id=${cropId} selected_model=${selectedModel} advisor=${advisorSource} severity=${severity}`,
    );
  }
}
