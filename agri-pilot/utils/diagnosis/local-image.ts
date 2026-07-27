import type { ImagePickerAsset } from "expo-image-picker";
import type { LocalDiagnosisImage } from "@/types/diagnosis/diagnosis";

export function imagePickerAssetToLocalImage(asset: ImagePickerAsset): LocalDiagnosisImage {
  const fileName = asset.fileName ?? getFileName(asset.uri);

  return {
    uri: asset.uri,
    fileName,
    mimeType: asset.mimeType ?? inferMimeType(fileName),
  };
}

export function cameraUriToLocalImage(uri: string): LocalDiagnosisImage {
  const fileName = getFileName(uri);

  return {
    uri,
    fileName,
    mimeType: inferMimeType(fileName),
  };
}

function getFileName(uri: string) {
  return uri.split("/").pop() ?? `diagnosis-${Date.now()}.jpg`;
}

function inferMimeType(fileName: string) {
  const lowerName = fileName.toLowerCase();

  if (lowerName.endsWith(".png")) {
    return "image/png";
  }

  if (lowerName.endsWith(".webp")) {
    return "image/webp";
  }

  return "image/jpeg";
}
