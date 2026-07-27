import { router } from "expo-router";
import { useEffect, useState } from "react";
import { getCurrentUser } from "@/api/auth/auth-api";
import { clearAccessToken, getAccessToken } from "@/lib/auth-token-storage";
import { initializeSessionCrops } from "@/hooks/crops/use-crops";
import { useAppStore } from "@/store/use-app-store";

export function useSessionBootstrap() {
  const [isBootstrapping, setIsBootstrapping] = useState(true);
  const setSession = useAppStore((state) => state.setSession);
  const clearSession = useAppStore((state) => state.clearSession);

  useEffect(() => {
    const controller = new AbortController();

    async function bootstrap() {
      const token = await getAccessToken();
      if (!token) {
        router.replace("/(auth)/welcome");
        setIsBootstrapping(false);
        return;
      }

      try {
        const user = await getCurrentUser(controller.signal);
        setSession(user);
        await initializeSessionCrops(controller.signal);
        router.replace("/(tabs)/crops");
      } catch {
        await clearAccessToken();
        clearSession();
        router.replace("/(auth)/welcome");
      } finally {
        setIsBootstrapping(false);
      }
    }

    bootstrap();

    return () => controller.abort();
  }, [clearSession, setSession]);

  return { isBootstrapping };
}
