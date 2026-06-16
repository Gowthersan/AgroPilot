import { BlurView } from "expo-blur";
import { StyleSheet, View, type ViewProps } from "react-native";
import { colors, radii, shadows } from "@/lib/theme";

type GlassCardProps = ViewProps & {
  intensity?: number;
};

export function GlassCard({ children, intensity = 24, style }: GlassCardProps) {
  return (
    <View style={[styles.shell, style]}>
      <BlurView intensity={intensity} tint="dark" style={StyleSheet.absoluteFill} />
      <View style={styles.inner}>{children}</View>
    </View>
  );
}

const styles = StyleSheet.create({
  shell: {
    overflow: "hidden",
    borderRadius: radii.lg,
    borderWidth: 1,
    borderColor: "rgba(248,250,245,0.18)",
    backgroundColor: colors.darkGlass,
    ...shadows.card,
  },
  inner: {
    gap: 12,
    padding: 18,
  },
});
