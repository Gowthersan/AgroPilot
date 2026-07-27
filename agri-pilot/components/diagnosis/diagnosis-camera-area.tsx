import { CameraView } from "expo-camera";
import { Image as ExpoImage } from "expo-image";
import { Camera, CheckCircle2 } from "lucide-react-native";
import { StyleSheet, useWindowDimensions, View } from "react-native";
import type { RefObject } from "react";
import { AppText } from "@/components/agropilot/app-text";
import { ScanFrame } from "@/components/camera/scan-frame";
import { images } from "@/lib/assets";
import { colors, radii } from "@/lib/theme";

type DiagnosisCameraAreaProps = {
  cameraRef: RefObject<CameraView | null>;
  canUseCamera?: boolean;
  imageUri?: string;
};

export function DiagnosisCameraArea({ cameraRef, canUseCamera, imageUri }: DiagnosisCameraAreaProps) {
  const { width } = useWindowDimensions();
  const cameraHeight = Math.max(310, Math.min(390, width * 0.9));

  return (
    <View style={[styles.cameraArea, { height: cameraHeight }]}>
      {imageUri ? (
        <ExpoImage source={{ uri: imageUri }} style={StyleSheet.absoluteFill} contentFit="cover" />
      ) : canUseCamera ? (
        <CameraView ref={cameraRef} facing="back" style={StyleSheet.absoluteFill} />
      ) : (
        <ExpoImage source={{ uri: images.healthyLeaf }} style={StyleSheet.absoluteFill} contentFit="cover" blurRadius={2} />
      )}
      <View style={styles.overlay} />
      <View style={styles.statusBadge}>
        {imageUri ? (
          <CheckCircle2 color={colors.black} size={14} />
        ) : (
          <Camera color={colors.black} size={14} />
        )}
        <AppText tone="dark" weight="bold" style={styles.statusText}>
          {imageUri ? "Photo prête" : "Aperçu caméra"}
        </AppText>
      </View>
      <View style={styles.scanLayer}>
        <ScanFrame />
        <AppText weight="bold" style={styles.scanText}>
          {imageUri ? "Vérifiez que les symptômes restent bien visibles" : "Cadrez la feuille ou la zone malade"}
        </AppText>
        <AppText tone="muted" style={styles.scanHint}>
          Lumière naturelle, image nette et sujet centré.
        </AppText>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  cameraArea: {
    justifyContent: "center",
    overflow: "hidden",
  },
  overlay: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: "rgba(5,10,4,0.28)",
  },
  scanLayer: {
    alignItems: "center",
    gap: 8,
    paddingHorizontal: 24,
  },
  scanText: {
    fontSize: 15,
    lineHeight: 20,
    textAlign: "center",
  },
  scanHint: {
    fontSize: 11,
    lineHeight: 16,
    textAlign: "center",
  },
  statusBadge: {
    alignItems: "center",
    backgroundColor: "rgba(238,242,236,0.9)",
    borderRadius: radii.pill,
    flexDirection: "row",
    gap: 6,
    left: 18,
    paddingHorizontal: 11,
    paddingVertical: 7,
    position: "absolute",
    top: 18,
  },
  statusText: {
    fontSize: 10,
  },
});
