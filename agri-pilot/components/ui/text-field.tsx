import { StyleSheet, TextInput, View, type TextInputProps } from "react-native";
import { colors, fonts, radii } from "@/lib/theme";

type TextFieldProps = TextInputProps & {
  icon?: React.ReactNode;
};

export function TextField({ icon, style, placeholderTextColor = "rgba(5,10,4,0.42)", ...props }: TextFieldProps) {
  return (
    <View style={styles.wrapper}>
      {icon}
      <TextInput
        placeholderTextColor={placeholderTextColor}
        style={[styles.input, style]}
        autoCapitalize="none"
        {...props}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: {
    minHeight: 54,
    borderRadius: radii.pill,
    backgroundColor: "rgba(238,242,236,0.88)",
    flexDirection: "row",
    alignItems: "center",
    gap: 10,
    paddingHorizontal: 16,
  },
  input: {
    flex: 1,
    color: colors.black,
    fontFamily: fonts.medium,
    fontSize: 14,
  },
});
