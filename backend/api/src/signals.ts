import aliases from "./data/crop_aliases.json";
import models from "./data/supported_models.json";
type Model = { supported_crops: string[] };
const entries = Object.entries(aliases) as [string, string[]][];
export function canonical(input?: string | null) {
  if (!input) return undefined;
  const value = input.trim().toLowerCase();
  return entries.find(([name, values]) =>
    [name, ...values].some((v) => v.toLowerCase() === value),
  )?.[0];
}
export const signals = entries
  .map(([model_signal, aliases]) => {
    const supported_models = Object.entries(models)
      .filter(
        ([name, model]) =>
          name !== "mock_plant_disease" &&
          (model as Model).supported_crops.some(
            (c) => canonical(c) === model_signal,
          ),
      )
      .map(([name]) => name);
    return {
      model_signal,
      display_name: model_signal[0].toUpperCase() + model_signal.slice(1),
      aliases,
      primary_model: supported_models[0],
      supported_models,
      diagnosis_form_value: model_signal,
    };
  })
  .filter((x) => x.supported_models.length);
