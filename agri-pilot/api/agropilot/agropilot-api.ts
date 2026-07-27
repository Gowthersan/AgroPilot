import * as Notifications from "expo-notifications";
import { crops, cropTimeline, diseases, healthyDiagnosis, sickDiagnosis } from "@/lib/mock-data";
import { storageKeys, writeJson } from "@/lib/storage";
import type { Crop, DiagnosisResult, Disease, TimelineEvent } from "@/types";

const wait = (milliseconds: number) => new Promise((resolve) => setTimeout(resolve, milliseconds));

export async function analyzeCropImage(imageUris: string[]): Promise<DiagnosisResult> {
  await wait(900);
  const result = imageUris.length > 1 ? healthyDiagnosis : sickDiagnosis;
  await writeJson(storageKeys.lastDiagnosis, result);
  return result;
}

export async function getCrops(): Promise<Crop[]> {
  await wait(250);
  return crops;
}

export async function getCropDetails(id: string): Promise<Crop | undefined> {
  await wait(250);
  return crops.find((crop) => crop.id === id);
}

export async function getCropTimeline(): Promise<TimelineEvent[]> {
  await wait(180);
  return cropTimeline;
}

export async function getDiseases(): Promise<Disease[]> {
  await wait(220);
  return diseases;
}

export async function getDiseaseDetails(id: string): Promise<Disease | undefined> {
  await wait(180);
  return diseases.find((disease) => disease.id === id);
}

export async function scheduleReminder(title: string): Promise<string | undefined> {
  const permission = await Notifications.requestPermissionsAsync();
  if (!permission.granted) {
    return undefined;
  }

  return Notifications.scheduleNotificationAsync({
    content: {
      title: "AgroPilot",
      body: title,
    },
    trigger: {
      type: Notifications.SchedulableTriggerInputTypes.TIME_INTERVAL,
      seconds: 60,
    },
  });
}
