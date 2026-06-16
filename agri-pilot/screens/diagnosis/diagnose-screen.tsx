import { CameraView, useCameraPermissions } from "expo-camera";
import * as ImagePicker from "expo-image-picker";
import { router } from "expo-router";
import { Image as ExpoImage } from "expo-image";
import { Camera, Images, RotateCcw, Send } from "lucide-react-native";
import { useRef, useState } from "react";
import { Pressable, StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { AnimatedPulseButton } from "@/components/agropilot/animated-pulse-button";
import { GlassCard } from "@/components/cards/glass-card";
import { ScanFrame } from "@/components/camera/scan-frame";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { PremiumButton } from "@/components/ui/premium-button";
import { images } from "@/lib/assets";
import { colors, radii } from "@/lib/theme";

export function DiagnoseScreen() {
  const cameraRef = useRef<CameraView>(null);
  const [permission, requestPermission] = useCameraPermissions();
  const [mode, setMode] = useState<"identifier" | "diagnostic">("diagnostic");
  const [imageUris, setImageUris] = useState<string[]>([]);
  const canUseCamera = permission?.granted;

  async function pickImage() {
    const result = await ImagePicker.launchImageLibraryAsync({
      allowsMultipleSelection: false,
      quality: 0.78,
      mediaTypes: ["images"],
    });

    if (!result.canceled) {
      setImageUris((current) => [...current, result.assets[0].uri].slice(0, 3));
    }
  }

  async function captureImage() {
    if (!canUseCamera) {
      await requestPermission();
      return;
    }

    const photo = await cameraRef.current?.takePictureAsync({ quality: 0.75 });
    if (photo?.uri) {
      setImageUris((current) => [...current, photo.uri].slice(0, 3));
    }
  }

  function startDiagnosis() {
    router.push({
      pathname: "/diagnosis/loading",
      params: { images: imageUris.join("|") },
    });
  }

  return (
    <AgroGradientBackground safe={false}>
      <View style={styles.cameraArea}>
        {canUseCamera ? (
          <CameraView ref={cameraRef} facing="back" style={StyleSheet.absoluteFill} />
        ) : (
          <ExpoImage source={{ uri: images.healthyLeaf }} style={StyleSheet.absoluteFill} contentFit="cover" blurRadius={2} />
        )}
        <View style={styles.overlay} />
        <View style={styles.topBar}>
          <Pressable accessibilityRole="button" onPress={requestPermission} style={styles.roundButton}>
            <RotateCcw color={colors.black} size={18} />
          </Pressable>
          <View style={styles.modePill}>
            <Pressable onPress={() => setMode("identifier")} style={[styles.modeButton, mode === "identifier" && styles.modeActive]}>
              <AppText tone={mode === "identifier" ? "dark" : "light"} weight="bold" style={styles.modeText}>
                Identifier
              </AppText>
            </Pressable>
            <Pressable onPress={() => setMode("diagnostic")} style={[styles.modeButton, mode === "diagnostic" && styles.modeActive]}>
              <AppText tone={mode === "diagnostic" ? "dark" : "light"} weight="bold" style={styles.modeText}>
                Diagnostiquer
              </AppText>
            </Pressable>
          </View>
        </View>
        <View style={styles.center}>
          <ScanFrame />
          <AppText weight="bold" style={styles.scanText}>
            Cadrez la feuille ou la zone malade
          </AppText>
        </View>
        <View style={styles.thumbnails}>
          {imageUris.map((uri) => (
            <ExpoImage key={uri} source={{ uri }} style={styles.thumbnail} contentFit="cover" />
          ))}
        </View>
        <View style={styles.controls}>
          <PremiumButton icon={<Images color={colors.cream} size={18} />} label="Importer" variant="ghost" onPress={pickImage} />
          <AnimatedPulseButton accessibilityLabel="Capturer une photo" onPress={captureImage}>
            <Camera color={colors.black} size={30} />
          </AnimatedPulseButton>
          <PremiumButton icon={<Send color={colors.black} size={18} />} label="Analyser" onPress={startDiagnosis} />
        </View>
        {!canUseCamera ? (
          <GlassCard style={styles.permissionCard}>
            <AppText weight="bold">Caméra non autorisée</AppText>
            <AppText tone="muted" style={styles.permissionText}>
              Autorisez la caméra ou importez une image pour tester le diagnostic IA.
            </AppText>
          </GlassCard>
        ) : null}
      </View>
    </AgroGradientBackground>
  );
}

const styles = StyleSheet.create({
  cameraArea: {
    flex: 1,
    justifyContent: "space-between",
    padding: 22,
    paddingBottom: 126,
    paddingTop: 62,
  },
  overlay: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: "rgba(5,10,4,0.28)",
  },
  topBar: {
    alignItems: "center",
    flexDirection: "row",
    justifyContent: "space-between",
  },
  roundButton: {
    alignItems: "center",
    backgroundColor: "rgba(248,250,245,0.9)",
    borderRadius: 22,
    height: 44,
    justifyContent: "center",
    width: 44,
  },
  modePill: {
    backgroundColor: "rgba(5,10,4,0.54)",
    borderColor: "rgba(248,250,245,0.18)",
    borderRadius: radii.pill,
    borderWidth: 1,
    flex: 1,
    flexDirection: "row",
    gap: 4,
    marginLeft: 18,
    padding: 4,
  },
  modeButton: {
    borderRadius: radii.pill,
    flex: 1,
    paddingVertical: 10,
  },
  modeActive: {
    backgroundColor: colors.primary,
  },
  modeText: {
    fontSize: 12,
    textAlign: "center",
  },
  center: {
    alignItems: "center",
    gap: 16,
  },
  scanText: {
    fontSize: 16,
  },
  thumbnails: {
    alignSelf: "center",
    flexDirection: "row",
    gap: 10,
    minHeight: 58,
  },
  thumbnail: {
    borderColor: colors.cream,
    borderRadius: 16,
    borderWidth: 2,
    height: 58,
    width: 58,
  },
  controls: {
    alignItems: "center",
    flexDirection: "row",
    gap: 12,
    justifyContent: "space-between",
  },
  permissionCard: {
    left: 22,
    position: "absolute",
    right: 22,
    top: 118,
  },
  permissionText: {
    marginTop: 6,
    lineHeight: 20,
  },
});
