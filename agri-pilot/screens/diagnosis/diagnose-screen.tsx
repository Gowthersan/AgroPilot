import { CameraView, useCameraPermissions } from "expo-camera";
import * as ImagePicker from "expo-image-picker";
import { router } from "expo-router";
import { RefreshCw } from "lucide-react-native";
import { useEffect, useRef, useState } from "react";
import { ScrollView, StyleSheet, useWindowDimensions, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { GlassCard } from "@/components/cards/glass-card";
import { DiagnosisCameraArea } from "@/components/diagnosis/diagnosis-camera-area";
import { DiagnosisCaptureActions } from "@/components/diagnosis/diagnosis-capture-actions";
import { DiagnosisContextSection } from "@/components/diagnosis/diagnosis-context-section";
import { DiagnosisCropSection } from "@/components/diagnosis/diagnosis-crop-section";
import { DiagnosisIntro } from "@/components/diagnosis/diagnosis-intro";
import { DiagnosisReadinessCard } from "@/components/diagnosis/diagnosis-readiness-card";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { PremiumButton } from "@/components/ui/premium-button";
import { useCropsQuery } from "@/hooks/crops/use-crops";
import { getApiErrorCopy } from "@/lib/api-error";
import { colors, radii } from "@/lib/theme";
import { useAppStore } from "@/store/use-app-store";
import type { LocalDiagnosisImage } from "@/types/diagnosis/diagnosis";
import { cameraUriToLocalImage, imagePickerAssetToLocalImage } from "@/utils/diagnosis/local-image";

export function DiagnoseScreen() {
  const { fontScale, width } = useWindowDimensions();
  const cameraRef = useRef<CameraView>(null);
  const [permission, requestPermission] = useCameraPermissions();
  const [image, setImage] = useState<LocalDiagnosisImage | undefined>();
  const [notes, setNotes] = useState("");
  const [selectedCropId, setSelectedCropId] = useState<string | undefined>();
  const [symptoms, setSymptoms] = useState("");
  const { data: crops = [], error, isFetching, refetch } = useCropsQuery();
  const setPendingDiagnosis = useAppStore((state) => state.setPendingDiagnosis);
  const selectedCrop = crops.find((crop) => crop.id === selectedCropId);
  const canAnalyze = Boolean(image && selectedCrop);
  const canUseCamera = permission?.granted;
  const errorCopy = error ? getApiErrorCopy(error, "crop") : undefined;
  const compactLayout = width < 390 || fontScale > 1.12;
  const panelWidth = Math.min(width - (compactLayout ? 24 : 36), 720);

  useEffect(() => {
    if (!selectedCropId && crops[0]) {
      setSelectedCropId(crops[0].id);
    }
  }, [crops, selectedCropId]);

  async function pickImage() {
    const result = await ImagePicker.launchImageLibraryAsync({
      allowsMultipleSelection: false,
      mediaTypes: ["images"],
      quality: 0.82,
    });

    if (!result.canceled) {
      setImage(imagePickerAssetToLocalImage(result.assets[0]));
    }
  }

  async function captureImage() {
    if (!canUseCamera) {
      await requestPermission();
      return;
    }

    const photo = await cameraRef.current?.takePictureAsync({ quality: 0.78 });
    if (photo?.uri) {
      setImage(cameraUriToLocalImage(photo.uri));
    }
  }

  function startDiagnosis() {
    if (!image || !selectedCrop) {
      return;
    }

    setPendingDiagnosis({
      cropId: selectedCrop.id,
      cropName: selectedCrop.name,
      image,
      location: selectedCrop.location,
      notes,
      plotName: selectedCrop.plot,
      selectedModel: selectedCrop.modelSignal,
      symptoms,
    });
    router.push("/diagnosis/loading");
  }

  return (
    <AgroGradientBackground safe={false}>
      <ScrollView
        contentContainerStyle={styles.content}
        contentInsetAdjustmentBehavior="automatic"
        keyboardShouldPersistTaps="handled"
        showsVerticalScrollIndicator={false}
      >
        <DiagnosisCameraArea cameraRef={cameraRef} canUseCamera={canUseCamera} imageUri={image?.uri} />

        <GlassCard style={[styles.panel, { width: panelWidth }]}>
          <DiagnosisIntro compact={compactLayout} />

          <DiagnosisCaptureActions
            canAnalyze={canAnalyze}
            hasImage={Boolean(image)}
            onAnalyze={startDiagnosis}
            onCapture={captureImage}
            onPickImage={pickImage}
          />

          {errorCopy ? (
            <View style={styles.errorCard}>
              <AppText selectable weight="bold">
                {errorCopy.message}
              </AppText>
              <PremiumButton icon={<RefreshCw color={colors.black} size={18} />} label={errorCopy.action} onPress={() => refetch()} />
            </View>
          ) : (
            <DiagnosisCropSection
              crops={crops}
              isFetching={isFetching}
              onSelect={setSelectedCropId}
              selectedCrop={selectedCrop}
              selectedCropId={selectedCropId}
            />
          )}

          <DiagnosisContextSection
            notes={notes}
            onNotesChange={setNotes}
            onSymptomsChange={setSymptoms}
            symptoms={symptoms}
          />

          <DiagnosisReadinessCard canAnalyze={canAnalyze} cropName={selectedCrop?.name} />
        </GlassCard>
      </ScrollView>
    </AgroGradientBackground>
  );
}

const styles = StyleSheet.create({
  content: {
    gap: 16,
    paddingBottom: 130,
  },
  panel: {
    alignSelf: "center",
    gap: 22,
  },
  errorCard: {
    backgroundColor: "rgba(225,29,72,0.16)",
    borderColor: "rgba(225,29,72,0.36)",
    borderRadius: radii.lg,
    borderWidth: 1,
    gap: 12,
    padding: 16,
  },
});
