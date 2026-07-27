export type HealthStatus = "healthy" | "watch" | "risk" | "critical";

export type Crop = {
  id: string;
  name: string;
  variety: string;
  plot: string;
  location: string;
  soil: string;
  growthStage: string;
  healthScore: number;
  status: HealthStatus;
  lastAnalysis: string;
  imageUrl: string;
  recommendations: string[];
  modelSignal?: string;
  scientificName?: string;
  localName?: string;
};

export type Disease = {
  id: string;
  name: string;
  scientificName: string;
  risk: HealthStatus;
  crops: string[];
  imageUrl: string;
  description: string;
  symptoms: string[];
  causes: string[];
  prevention: string[];
};

export type DiagnosisResult = {
  id: string;
  variant: "sick" | "healthy";
  cropName: string;
  issue: string;
  score: number;
  confidence: number;
  badge: string;
  imageUrl: string;
  symptoms: string[];
  recommendations: string[];
};

export type TimelineEvent = {
  id: string;
  date: string;
  title: string;
  description: string;
  tone: HealthStatus | "info";
};

export type WeatherInsight = {
  city: string;
  temperature: number;
  humidity: string;
  risk: string;
  advice: string;
};

export type { AssistantMessage } from "@/types/assistant/assistant";
