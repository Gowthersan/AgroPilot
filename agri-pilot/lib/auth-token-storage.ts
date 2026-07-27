import * as SecureStore from "expo-secure-store";

const ACCESS_TOKEN_KEY = "agropilot.access-token";

let memoryToken: string | undefined;
let availability: Promise<boolean> | undefined;

async function canUseSecureStore() {
  availability ??= SecureStore.isAvailableAsync().catch(() => false);
  return availability;
}

export async function getAccessToken() {
  if (await canUseSecureStore()) {
    return SecureStore.getItemAsync(ACCESS_TOKEN_KEY);
  }

  return memoryToken ?? null;
}

export async function saveAccessToken(token: string) {
  memoryToken = token;

  if (await canUseSecureStore()) {
    await SecureStore.setItemAsync(ACCESS_TOKEN_KEY, token);
  }
}

export async function clearAccessToken() {
  memoryToken = undefined;

  if (await canUseSecureStore()) {
    await SecureStore.deleteItemAsync(ACCESS_TOKEN_KEY);
  }
}
