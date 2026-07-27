import {
  StyleSheet,
  TextInput,
  View,
  type StyleProp,
  type TextInputProps,
  type ViewStyle,
} from "react-native";
import { colors, fonts, radii } from "@/lib/theme";

type TextFieldProps = TextInputProps & {
  containerStyle?: StyleProp<ViewStyle>;
  icon?: React.ReactNode;
};

export function TextField({
  containerStyle,
  icon,
  style,
  placeholderTextColor = "rgba(5,10,4,0.42)",
  ...props
}: TextFieldProps) {
  return (
    <View style={[styles.wrapper, containerStyle]}>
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
    borderCurve: "continuous",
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
