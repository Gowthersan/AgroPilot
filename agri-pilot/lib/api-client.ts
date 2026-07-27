import { API_BASE_URL } from "@/lib/api-config";
import { ApiError, type ApiErrorDetails } from "@/lib/api-error";
import { clearAccessToken, getAccessToken, saveAccessToken } from "@/lib/auth-token-storage";
import { logApiFailure, logApiStart, logApiSuccess } from "@/lib/api-logger";
import type { AuthTokenResponse } from "@/types/auth/auth";

type ApiRequestOptions = {
  method?: "GET" | "POST" | "PATCH" | "DELETE";
  body?: unknown;
  headers?: HeadersInit;
  signal?: AbortSignal;
  auth?: boolean;
  skipRefresh?: boolean;
};

type UnauthorizedHandler = () => void | Promise<void>;

let refreshPromise: Promise<string> | undefined;
let unauthorizedHandler: UnauthorizedHandler | undefined;

export function registerUnauthorizedHandler(handler: UnauthorizedHandler) {
  unauthorizedHandler = handler;
}

export async function apiRequest<T>(path: string, options: ApiRequestOptions = {}): Promise<T> {
  return requestWithRefresh<T>(path, options, false);
}

async function requestWithRefresh<T>(path: string, options: ApiRequestOptions, retried: boolean): Promise<T> {
  const response = await sendRequest<T>(path, options);

  if (!response.error) {
    return response.data;
  }

  if (shouldRefresh(response.error, options, retried, path)) {
    const refreshed = await refreshAccessToken();
    if (refreshed) {
      return requestWithRefresh<T>(path, options, true);
    }
  }

  if (shouldLogout(response.error, options)) {
    await handleUnauthorized();
  }

  throw response.error;
}

async function sendRequest<T>(path: string, options: ApiRequestOptions) {
  const method = options.method ?? "GET";
  const startedAt = Date.now();
  logApiStart(method, path);

  try {
    const response = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers: await buildHeaders(options),
      body: buildBody(options.body),
      signal: options.signal,
    });
    const durationMs = Date.now() - startedAt;
    const data = await parseResponse(response);
    const requestId = response.headers.get("X-Request-ID") ?? undefined;
    const backendInstance =
      response.headers.get("X-AgroPilot-Instance") ?? undefined;

    if (!response.ok) {
      const error = buildApiError(data, response.status, path, durationMs, requestId);
      logApiFailure(
        response.status,
        path,
        error.message,
        requestId,
        backendInstance,
      );
      return { error };
    }

    logApiSuccess(
      method,
      path,
      response.status,
      durationMs,
      requestId,
      backendInstance,
    );
    return { data: data as T };
  } catch (error) {
    if (isAbortError(error)) {
      throw error;
    }

    const durationMs = Date.now() - startedAt;
    const apiError = new ApiError("Network request failed", 0, path, undefined, durationMs);
    logApiFailure(0, path, apiError.message);
    return { error: apiError };
  }
}

async function buildHeaders(options: ApiRequestOptions) {
  const headers = new Headers(options.headers);
  const token = options.auth === false ? undefined : await getAccessToken();

  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  if (isJsonBody(options.body) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  return headers;
}

function buildBody(body: unknown) {
  if (!body) {
    return undefined;
  }

  return isJsonBody(body) ? JSON.stringify(body) : (body as BodyInit);
}

function isJsonBody(body: unknown) {
  return Boolean(body) && !isFormDataBody(body);
}

function isFormDataBody(body: unknown) {
  return body !== null && body !== undefined && typeof body === "object" && "append" in body;
}

async function parseResponse(response: Response) {
  const text = await response.text();

  if (!text) {
    return undefined;
  }

  try {
    return JSON.parse(text);
  } catch {
    return { message: text };
  }
}

function buildApiError(
  data: unknown,
  status: number,
  path: string,
  durationMs: number,
  requestId?: string,
) {
  const payload = data && typeof data === "object" ? (data as Record<string, unknown>) : {};
  const message = typeof payload.message === "string" ? payload.message : "Invalid request";
  const details = payload.details as ApiErrorDetails | undefined;
  return new ApiError(message, status, path, details, durationMs, requestId);
}

function shouldRefresh(error: ApiError, options: ApiRequestOptions, retried: boolean, path: string) {
  return error.status === 401 && options.auth !== false && !options.skipRefresh && !retried && path !== "/auth/refresh";
}

function shouldLogout(error: ApiError, options: ApiRequestOptions) {
  return error.status === 401 && options.auth !== false;
}

async function refreshAccessToken() {
  refreshPromise ??= apiRequest<AuthTokenResponse>("/auth/refresh", {
    method: "POST",
    skipRefresh: true,
  })
    .then(async (response) => {
      await saveAccessToken(response.access_token);
      return response.access_token;
    })
    .catch(async () => {
      await handleUnauthorized();
      return "";
    })
    .finally(() => {
      refreshPromise = undefined;
    });

  return refreshPromise;
}

async function handleUnauthorized() {
  await clearAccessToken();
  await unauthorizedHandler?.();
}

function isAbortError(error: unknown) {
  return error instanceof Error && error.name === "AbortError";
}
