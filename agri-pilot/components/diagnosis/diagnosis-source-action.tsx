import * as Haptics from "expo-haptics";
import { Pressable, StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { radii } from "@/lib/theme";

type DiagnosisSourceActionProps = {
  accent?: boolean;
  description: string;
  icon: React.ReactNode;
  onPress: () => void;
  title: string;
};

export function DiagnosisSourceAction({
  accent = false,
  description,
  icon,
  onPress,
  title,
}: DiagnosisSourceActionProps) {
  return (
    <Pressable
      accessibilityRole="button"
      onPress={() => triggerAction(onPress)}
      style={({ pressed }) => [
        styles.action,
        accent && styles.accentAction,
        pressed && styles.pressed,
      ]}
    >
      <View style={[styles.icon, accent && styles.accentIcon]}>{icon}</View>
      <View style={styles.copy}>
        <AppText tone={accent ? "dark" : "light"} weight="bold" style={styles.title}>
          {title}
        </AppText>
        <AppText tone={accent ? "dark" : "muted"} style={styles.description}>
          {description}
        </AppText>
      </View>
    </Pressable>
  );
}

function triggerAction(action: () => void) {
  if (process.env.EXPO_OS === "ios") {
    void Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
  }
  action();
}

const styles = StyleSheet.create({
  action: {
    alignItems: "center",
    backgroundColor: "rgba(248,250,245,0.08)",
    borderColor: "rgba(248,250,245,0.18)",
    borderCurve: "continuous",
    borderRadius: radii.md,
    borderWidth: 1,
    flex: 1,
    flexDirection: "row",
    gap: 12,
    minHeight: 96,
    minWidth: 0,
    padding: 14,
  },
  accentAction: {
    backgroundColor: "rgba(152,204,107,0.92)",
    borderColor: "rgba(210,247,176,0.92)",
  },
  icon: {
    alignItems: "center",
    backgroundColor: "rgba(248,250,245,0.1)",
    borderRadius: 18,
    height: 44,
    justifyContent: "center",
    width: 44,
  },
  accentIcon: {
    backgroundColor: "rgba(5,10,4,0.1)",
  },
  copy: {
    flex: 1,
    gap: 3,
    minWidth: 0,
  },
  title: {
    fontSize: 14,
    lineHeight: 18,
  },
  description: {
    fontSize: 11,
    lineHeight: 15,
  },
  pressed: {
    opacity: 0.82,
    transform: [{ scale: 0.985 }],
  },
});
