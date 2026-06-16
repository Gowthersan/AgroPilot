import { CheckCircle2, CircleAlert, Sprout } from "lucide-react-native";
import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { colors } from "@/lib/theme";
import type { TimelineEvent } from "@/types";

export function TimelineItem({ item, last }: { item: TimelineEvent; last?: boolean }) {
  const Icon = item.tone === "risk" ? CircleAlert : item.tone === "healthy" ? Sprout : CheckCircle2;
  const iconColor = item.tone === "risk" ? colors.warning : colors.primary;

  return (
    <View style={styles.row}>
      <View style={styles.dateColumn}>
        <AppText tone="muted" weight="bold" style={styles.date}>
          {item.date}
        </AppText>
      </View>
      <View style={styles.lineColumn}>
        <View style={[styles.node, { borderColor: iconColor }]}>
          <Icon color={iconColor} size={16} />
        </View>
        {!last ? <View style={styles.line} /> : null}
      </View>
      <View style={styles.card}>
        <AppText tone="dark" weight="bold">
          {item.title}
        </AppText>
        <AppText tone="dark" style={styles.description}>
          {item.description}
        </AppText>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: "row",
    gap: 10,
    minHeight: 86,
  },
  dateColumn: {
    width: 46,
  },
  date: {
    fontSize: 11,
  },
  lineColumn: {
    alignItems: "center",
  },
  node: {
    alignItems: "center",
    backgroundColor: "rgba(248,250,245,0.94)",
    borderRadius: 18,
    borderWidth: 1,
    height: 34,
    justifyContent: "center",
    width: 34,
  },
  line: {
    backgroundColor: "rgba(152,204,107,0.28)",
    flex: 1,
    width: 2,
  },
  card: {
    backgroundColor: "rgba(248,250,245,0.92)",
    borderRadius: 18,
    flex: 1,
    gap: 4,
    marginBottom: 12,
    padding: 12,
  },
  description: {
    fontSize: 12,
    lineHeight: 17,
    opacity: 0.62,
  },
});
