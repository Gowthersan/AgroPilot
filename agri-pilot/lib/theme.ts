export const colors = {
  primary: "#98CC6B",
  deepGreen: "#24361B",
  neon: "#22C55E",
  warning: "#ED7A3B",
  danger: "#E11D48",
  light: "#EEF2EC",
  black: "#050A04",
  cream: "#F8FAF5",
  muted: "#A9B8A2",
  glass: "rgba(248, 250, 245, 0.12)",
  glassStrong: "rgba(248, 250, 245, 0.2)",
  darkGlass: "rgba(5, 10, 4, 0.66)",
} as const;

export const fonts = {
  regular: "PlusJakartaSans_400Regular",
  medium: "PlusJakartaSans_500Medium",
  semiBold: "PlusJakartaSans_600SemiBold",
  bold: "PlusJakartaSans_700Bold",
  extraBold: "PlusJakartaSans_800ExtraBold",
} as const;

export const radii = {
  sm: 14,
  md: 20,
  lg: 28,
  xl: 36,
  pill: 999,
} as const;

export const spacing = {
  xs: 6,
  sm: 10,
  md: 16,
  lg: 24,
  xl: 32,
} as const;

export const shadows = {
  card: {
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 18 },
    shadowOpacity: 0.28,
    shadowRadius: 30,
    elevation: 18,
  },
  glow: {
    shadowColor: colors.neon,
    shadowOffset: { width: 0, height: 12 },
    shadowOpacity: 0.3,
    shadowRadius: 28,
    elevation: 16,
  },
} as const;
