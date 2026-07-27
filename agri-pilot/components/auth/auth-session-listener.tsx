import { router } from "expo-router";
import { useEffect } from "react";
import { registerUnauthorizedHandler } from "@/lib/api-client";
import { queryClient } from "@/lib/query-client";
import { useAppStore } from "@/store/use-app-store";

export function AuthSessionListener() {
  useEffect(() => {
    registerUnauthorizedHandler(() => {
      useAppStore.getState().clearSession();
      queryClient.clear();
      router.replace("/(auth)/login");
    });
  }, []);

  return null;
}
