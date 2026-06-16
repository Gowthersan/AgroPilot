import { Text, type TextProps } from "react-native";
import { colors, fonts } from "@/lib/theme";

type AppTextProps = TextProps & {
  tone?: "light" | "muted" | "dark" | "green" | "danger";
  weight?: keyof typeof fonts;
};

const toneColors = {
  light: colors.cream,
  muted: "rgba(248,250,245,0.68)",
  dark: colors.black,
  green: colors.primary,
  danger: colors.danger,
};

export function AppText({ style, tone = "light", weight = "regular", ...props }: AppTextProps) {
  return (
    <Text
      selectable={props.selectable}
      style={[{ color: toneColors[tone], fontFamily: fonts[weight] }, style]}
      {...props}
    />
  );
}
