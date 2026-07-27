import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { radii } from "@/lib/theme";

type DiagnosisSectionHeaderProps = {
  description: string;
  eyebrow: string;
  title: string;
};

export function DiagnosisSectionHeader({
  description,
  eyebrow,
  title,
}: DiagnosisSectionHeaderProps) {
  return (
    <View style={styles.container}>
      <View style={styles.eyebrow}>
        <AppText tone="green" weight="bold" style={styles.eyebrowText}>
          {eyebrow}
        </AppText>
      </View>
      <AppText weight="extraBold" style={styles.title}>
        {title}
      </AppText>
      <AppText tone="muted" style={styles.description}>
        {description}
      </AppText>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    alignItems: "flex-start",
    gap: 6,
  },
  eyebrow: {
    backgroundColor: "rgba(152,204,107,0.1)",
    borderColor: "rgba(152,204,107,0.28)",
    borderRadius: radii.pill,
    borderWidth: 1,
    paddingHorizontal: 10,
    paddingVertical: 5,
  },
  eyebrowText: {
    fontSize: 10,
    letterSpacing: 0.8,
    textTransform: "uppercase",
  },
  title: {
    fontSize: 18,
    lineHeight: 23,
  },
  description: {
    fontSize: 13,
    lineHeight: 19,
    maxWidth: 520,
  },
});
