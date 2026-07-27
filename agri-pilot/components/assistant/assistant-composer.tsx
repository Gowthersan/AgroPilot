import { Send } from "lucide-react-native";
import { Pressable, StyleSheet, View } from "react-native";
import { TextField } from "@/components/ui/text-field";
import { colors, radii } from "@/lib/theme";

type AssistantComposerProps = {
  disabled?: boolean;
  onChangeText: (value: string) => void;
  onSend: () => void;
  value: string;
};

export function AssistantComposer({
  disabled,
  onChangeText,
  onSend,
  value,
}: AssistantComposerProps) {
  const canSend = Boolean(value.trim()) && !disabled;

  return (
    <View style={styles.composer}>
      <TextField
        accessibilityLabel="Votre question pour l'assistant agricole"
        autoCapitalize="sentences"
        containerStyle={styles.inputContainer}
        maxLength={1200}
        multiline
        onChangeText={onChangeText}
        placeholder="Posez votre question terrain..."
        returnKeyType="send"
        style={styles.input}
        value={value}
      />
      <Pressable
        accessibilityLabel="Envoyer le message"
        accessibilityRole="button"
        accessibilityState={{ disabled: !canSend }}
        disabled={!canSend}
        onPress={onSend}
        style={({ pressed }) => [
          styles.sendButton,
          !canSend && styles.sendDisabled,
          pressed && canSend && styles.pressed,
        ]}
      >
        <Send color={canSend ? colors.black : colors.muted} size={20} />
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  composer: {
    alignItems: "flex-end",
    backgroundColor: "rgba(5,10,4,0.9)",
    borderColor: "rgba(248,250,245,0.18)",
    borderCurve: "continuous",
    borderRadius: radii.lg,
    borderWidth: 1,
    boxShadow: "0 14px 32px rgba(0,0,0,0.32)",
    flexDirection: "row",
    gap: 9,
    padding: 8,
  },
  inputContainer: {
    flex: 1,
    minHeight: 52,
  },
  input: {
    maxHeight: 104,
    minHeight: 36,
    paddingVertical: 8,
  },
  sendButton: {
    alignItems: "center",
    backgroundColor: colors.primary,
    borderRadius: 22,
    height: 44,
    justifyContent: "center",
    width: 44,
  },
  sendDisabled: {
    backgroundColor: "rgba(248,250,245,0.1)",
  },
  pressed: {
    opacity: 0.8,
    transform: [{ scale: 0.96 }],
  },
});
