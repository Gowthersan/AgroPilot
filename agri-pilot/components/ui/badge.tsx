import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { colors, radii } from "@/lib/theme";

type BadgeProps = {
  label: string;
  tone?: "green" | "orange" | "red" | "neutral";
};

const toneStyles = {
  green: { backgroundColor: "rgba(34,197,94,0.18)", borderColor: "rgba(34,197,94,0.42)" },
  orange: { backgroundColor: "rgba(237,122,59,0.18)", borderColor: "rgba(237,122,59,0.42)" },
  red: { backgroundColor: "rgba(225,29,72,0.18)", borderColor: "rgba(225,29,72,0.42)" },
  neutral: { backgroundColor: "rgba(248,250,245,0.14)", borderColor: "rgba(248,250,245,0.2)" },
};

export function Badge({ label, tone = "neutral" }: BadgeProps) {
  return (
    <View style={[styles.badge, toneStyles[tone]]}>
      <AppText tone={tone === "red" ? "danger" : "light"} weight="bold" style={styles.text}>
        {label}
      </AppText>
    </View>
  );
}

export function getBadgeTone(score: number): BadgeProps["tone"] {
  if (score >= 85) return "green";
  if (score >= 70) return "orange";
  return "red";
}

const styles = StyleSheet.create({
  badge: {
    alignSelf: "flex-start",
    borderRadius: radii.pill,
    borderWidth: 1,
    paddingHorizontal: 10,
    paddingVertical: 6,
  },
  text: {
    color: colors.cream,
    fontSize: 11,
  },
});
