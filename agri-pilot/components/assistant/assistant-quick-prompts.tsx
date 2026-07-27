import { ChevronRight, CloudRain, Leaf, ScanSearch, Sprout } from "lucide-react-native";
import { Pressable, ScrollView, StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { colors, radii } from "@/lib/theme";

const prompts = [
  { text: "Pourquoi mes feuilles jaunissent ?", icon: Leaf },
  { text: "Que faire avant une forte pluie ?", icon: CloudRain },
  { text: "Comment suivre ma parcelle ?", icon: Sprout },
  { text: "Explique mon dernier diagnostic.", icon: ScanSearch },
];

type AssistantQuickPromptsProps = {
  disabled?: boolean;
  onSelect: (prompt: string) => void;
};

export function AssistantQuickPrompts({
  disabled,
  onSelect,
}: AssistantQuickPromptsProps) {
  return (
    <View style={styles.container}>
      <AppText tone="muted" weight="bold" style={styles.label}>
        Questions rapides
      </AppText>
      <ScrollView
        horizontal
        contentContainerStyle={styles.list}
        keyboardShouldPersistTaps="handled"
        showsHorizontalScrollIndicator={false}
      >
        {prompts.map(({ text, icon: Icon }) => (
          <Pressable
            accessibilityRole="button"
            disabled={disabled}
            key={text}
            onPress={() => onSelect(text)}
            style={({ pressed }) => [
              styles.prompt,
              disabled && styles.disabled,
              pressed && styles.pressed,
            ]}
          >
            <View style={styles.icon}>
              <Icon color={colors.primary} size={17} />
            </View>
            <AppText weight="bold" style={styles.text}>
              {text}
            </AppText>
            <ChevronRight color={colors.muted} size={16} />
          </Pressable>
        ))}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    gap: 9,
  },
  label: {
    fontSize: 11,
    letterSpacing: 0.3,
    paddingHorizontal: 2,
    textTransform: "uppercase",
  },
  list: {
    gap: 10,
    paddingRight: 16,
  },
  prompt: {
    alignItems: "center",
    backgroundColor: "rgba(5,10,4,0.72)",
    borderColor: "rgba(248,250,245,0.15)",
    borderCurve: "continuous",
    borderRadius: radii.md,
    borderWidth: 1,
    flexDirection: "row",
    gap: 9,
    minHeight: 62,
    padding: 11,
    width: 230,
  },
  icon: {
    alignItems: "center",
    backgroundColor: "rgba(152,204,107,0.12)",
    borderRadius: 14,
    height: 34,
    justifyContent: "center",
    width: 34,
  },
  text: {
    flex: 1,
    fontSize: 11,
    lineHeight: 16,
  },
  disabled: {
    opacity: 0.5,
  },
  pressed: {
    opacity: 0.78,
  },
});
