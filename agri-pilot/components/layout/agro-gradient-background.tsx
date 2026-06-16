import { Image } from "expo-image";
import { LinearGradient } from "expo-linear-gradient";
import { StyleSheet, View, type ViewProps } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { images } from "@/lib/assets";
import { colors } from "@/lib/theme";

type AgroGradientBackgroundProps = ViewProps & {
  safe?: boolean;
};

export function AgroGradientBackground({ children, safe = true, style }: AgroGradientBackgroundProps) {
  const Container = safe ? SafeAreaView : View;

  return (
    <View style={styles.root}>
      <Image source={{ uri: images.natureBackground }} style={StyleSheet.absoluteFill} contentFit="cover" />
      <LinearGradient
        colors={["rgba(5,10,4,0.36)", "rgba(5,10,4,0.88)", colors.black]}
        locations={[0, 0.58, 1]}
        style={StyleSheet.absoluteFill}
      />
      <View style={[styles.blob, styles.blobOne]} />
      <View style={[styles.blob, styles.blobTwo]} />
      <Container edges={["top", "left", "right"]} style={[styles.content, style]}>
        {children}
      </Container>
    </View>
  );
}

const styles = StyleSheet.create({
  root: {
    flex: 1,
    backgroundColor: colors.black,
  },
  content: {
    flex: 1,
  },
  blob: {
    position: "absolute",
    width: 240,
    height: 240,
    borderRadius: 120,
    opacity: 0.22,
  },
  blobOne: {
    right: -80,
    top: 80,
    backgroundColor: colors.neon,
  },
  blobTwo: {
    left: -110,
    bottom: 120,
    backgroundColor: colors.primary,
  },
});
