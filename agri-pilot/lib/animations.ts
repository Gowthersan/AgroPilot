import { Easing } from "react-native-reanimated";

export const animationTiming = {
  fast: 180,
  normal: 420,
  slow: 900,
} as const;

export const smoothEasing = Easing.bezier(0.22, 1, 0.36, 1);
