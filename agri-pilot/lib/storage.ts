import AsyncStorage from "@react-native-async-storage/async-storage";

const LAST_DIAGNOSIS_KEY = "agropilot:last-diagnosis";

export async function readJson<T>(key: string, fallback: T): Promise<T> {
  const rawValue = await AsyncStorage.getItem(key);
  return rawValue ? (JSON.parse(rawValue) as T) : fallback;
}

export function writeJson<T>(key: string, value: T): Promise<void> {
  return AsyncStorage.setItem(key, JSON.stringify(value));
}

export const storageKeys = {
  lastDiagnosis: LAST_DIAGNOSIS_KEY,
} as const;
