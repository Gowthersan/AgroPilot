import { apiRequest } from "@/lib/api-client";
import type { AuthSession, AuthTokenResponse, AuthUser, LoginPayload, RegisterPayload } from "@/types/auth/auth";

export function register(payload: RegisterPayload, signal?: AbortSignal) {
  return apiRequest<AuthSession>("/auth/register", {
    method: "POST",
    body: payload,
    auth: false,
    signal,
  });
}

export function login(payload: LoginPayload, signal?: AbortSignal) {
  return apiRequest<AuthSession>("/auth/login", {
    method: "POST",
    body: payload,
    auth: false,
    signal,
  });
}

export function getCurrentUser(signal?: AbortSignal) {
  return apiRequest<AuthUser>("/auth/me", { signal });
}

export function refreshAuth(signal?: AbortSignal) {
  return apiRequest<AuthTokenResponse>("/auth/refresh", {
    method: "POST",
    signal,
  });
}
