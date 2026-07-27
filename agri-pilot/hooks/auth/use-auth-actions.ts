import { login, register } from "@/api/auth/auth-api";
import { clearAccessToken, saveAccessToken } from "@/lib/auth-token-storage";
import { initializeSessionCrops } from "@/hooks/crops/use-crops";
import { queryClient } from "@/lib/query-client";
import { useAppStore } from "@/store/use-app-store";
import type { LoginPayload, RegisterPayload, AuthSession } from "@/types/auth/auth";

export function useAuthActions() {
  const setSession = useAppStore((state) => state.setSession);
  const clearSession = useAppStore((state) => state.clearSession);

  async function completeSession(session: AuthSession, signal?: AbortSignal) {
    await saveAccessToken(session.access_token);
    setSession(session.user);
    await initializeSessionCrops(signal);
  }

  async function loginWithCredentials(payload: LoginPayload, signal?: AbortSignal) {
    const session = await login(payload, signal);
    await completeSession(session, signal);
  }

  async function registerAccount(payload: RegisterPayload, signal?: AbortSignal) {
    const session = await register(payload, signal);
    await completeSession(session, signal);
  }

  async function logout() {
    await clearAccessToken();
    clearSession();
    queryClient.clear();
  }

  return { loginWithCredentials, registerAccount, logout };
}
