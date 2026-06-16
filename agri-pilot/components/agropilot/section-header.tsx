import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";

type SectionHeaderProps = {
  title: string;
  action?: string;
};

export function SectionHeader({ title, action }: SectionHeaderProps) {
  return (
    <View style={styles.row}>
      <AppText weight="bold" style={styles.title}>
        {title}
      </AppText>
      {action ? (
        <AppText tone="green" weight="bold" style={styles.action}>
          {action}
        </AppText>
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    alignItems: "center",
    flexDirection: "row",
    justifyContent: "space-between",
  },
  title: {
    fontSize: 20,
  },
  action: {
    fontSize: 13,
  },
});
