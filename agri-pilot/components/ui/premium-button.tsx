import * as Haptics from "expo-haptics";
import { LinearGradient } from "expo-linear-gradient";
import { Pressable, StyleSheet, type PressableProps, type StyleProp, View, type ViewStyle } from "react-native";
import Animated, { useAnimatedStyle, useSharedValue, withSpring } from "react-native-reanimated";
import { AppText } from "@/components/agropilot/app-text";
import { colors, radii, shadows } from "@/lib/theme";

type PremiumButtonProps = Omit<PressableProps, "style"> & {
  label: string;
  variant?: "primary" | "ghost" | "danger";
  icon?: React.ReactNode;
  style?: StyleProp<ViewStyle>;
};

export function PremiumButton({ label, variant = "primary", icon, onPress, style, disabled, ...props }: PremiumButtonProps) {
  const scale = useSharedValue(1);
  const animatedStyle = useAnimatedStyle(() => ({ transform: [{ scale: scale.value }] }));

  return (
    <Animated.View style={[animatedStyle, disabled && styles.disabled, style]}>
      <Pressable
        accessibilityRole="button"
        disabled={disabled}
        onPress={async (event) => {
          await Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
          onPress?.(event);
        }}
        onPressIn={() => {
          scale.value = withSpring(0.97);
        }}
        onPressOut={() => {
          scale.value = withSpring(1);
        }}
        {...props}
      >
        {variant === "primary" ? (
          <LinearGradient colors={[colors.primary, colors.neon]} style={styles.button}>
            {icon}
            <AppText tone="dark" weight="bold" style={styles.label}>
              {label}
            </AppText>
          </LinearGradient>
        ) : (
          <View style={[styles.button, styles[variant]]}>
            {icon}
            <AppText tone={variant === "danger" ? "danger" : "light"} weight="bold" style={styles.label}>
              {label}
            </AppText>
          </View>
        )}
      </Pressable>
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  button: {
    minHeight: 52,
    borderRadius: radii.pill,
    alignItems: "center",
    justifyContent: "center",
    flexDirection: "row",
    gap: 8,
    paddingHorizontal: 18,
    ...shadows.glow,
  },
  ghost: {
    backgroundColor: "rgba(248,250,245,0.12)",
    borderWidth: 1,
    borderColor: "rgba(248,250,245,0.22)",
  },
  danger: {
    backgroundColor: "rgba(225,29,72,0.12)",
    borderWidth: 1,
    borderColor: "rgba(225,29,72,0.35)",
  },
  label: {
    fontSize: 15,
  },
  disabled: {
    opacity: 0.56,
  },
});
