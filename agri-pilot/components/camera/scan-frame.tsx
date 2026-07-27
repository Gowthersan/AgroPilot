import { StyleSheet, useWindowDimensions, View } from "react-native";
import Animated, { useAnimatedStyle, useSharedValue, withRepeat, withTiming } from "react-native-reanimated";
import { useEffect } from "react";
import { colors, radii } from "@/lib/theme";

export function ScanFrame() {
  const { width } = useWindowDimensions();
  const progress = useSharedValue(0);
  const frameHeight = Math.max(205, Math.min(280, width * 0.68));

  useEffect(() => {
    progress.value = withRepeat(withTiming(1, { duration: 1600 }), -1, true);
  }, [progress]);

  const scanLineStyle = useAnimatedStyle(() => ({
    transform: [{ translateY: progress.value * (frameHeight - 50) }],
  }));

  return (
    <View pointerEvents="none" style={[styles.frame, { height: frameHeight }]}>
      <View style={[styles.corner, styles.topLeft]} />
      <View style={[styles.corner, styles.topRight]} />
      <View style={[styles.corner, styles.bottomLeft]} />
      <View style={[styles.corner, styles.bottomRight]} />
      <Animated.View style={[styles.scanLine, scanLineStyle]} />
    </View>
  );
}

const styles = StyleSheet.create({
  frame: {
    alignSelf: "center",
    borderRadius: radii.xl,
    maxWidth: 430,
    overflow: "hidden",
    width: "82%",
  },
  corner: {
    borderColor: "rgba(248,250,245,0.86)",
    height: 56,
    position: "absolute",
    width: 56,
  },
  topLeft: {
    borderLeftWidth: 3,
    borderTopWidth: 3,
    left: 0,
    top: 0,
  },
  topRight: {
    borderRightWidth: 3,
    borderTopWidth: 3,
    right: 0,
    top: 0,
  },
  bottomLeft: {
    borderBottomWidth: 3,
    borderLeftWidth: 3,
    bottom: 0,
    left: 0,
  },
  bottomRight: {
    borderBottomWidth: 3,
    borderRightWidth: 3,
    bottom: 0,
    right: 0,
  },
  scanLine: {
    backgroundColor: colors.neon,
    height: 3,
    opacity: 0.75,
    shadowColor: colors.neon,
    shadowOpacity: 0.8,
    shadowRadius: 12,
    top: 24,
  },
});
