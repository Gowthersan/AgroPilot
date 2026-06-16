import { Plus } from "lucide-react-native";
import { Pressable, StyleSheet } from "react-native";
import { colors, radii, shadows } from "@/lib/theme";

export function FloatingActionButton({ onPress }: { onPress: () => void }) {
  return (
    <Pressable accessibilityRole="button" accessibilityLabel="Ajouter" onPress={onPress} style={styles.button}>
      <Plus color={colors.black} size={24} />
    </Pressable>
  );
}

const styles = StyleSheet.create({
  button: {
    alignItems: "center",
    backgroundColor: colors.primary,
    borderRadius: radii.pill,
    bottom: 104,
    height: 58,
    justifyContent: "center",
    position: "absolute",
    right: 22,
    width: 58,
    ...shadows.glow,
  },
});
