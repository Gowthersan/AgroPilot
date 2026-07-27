export type ListResponse<T> = {
  status?: string;
  items: T[];
  total?: number;
};

export type CropSignal = {
  model_signal: string;
  display_name: string;
  aliases: string[];
  primary_model: string;
  supported_models: string[];
  diagnosis_form_value: string;
};

export type CropSignalResponse = ListResponse<CropSignal>;

export type CropRead = {
  id?: string;
  crop_id?: string;
  name?: string;
  model_signal?: string;
  scientific_name?: string;
  local_name?: string;
  variety?: string;
  location?: string;
  plot_name?: string;
  health_score?: number;
  status?: string;
  last_analysis?: string;
  image_url?: string;
  recommendations?: string[];
};

export type CropPayload = {
  name?: string;
  model_signal?: string;
  scientific_name?: string;
  local_name?: string;
  variety?: string;
  location?: string;
  plot_name?: string;
};
