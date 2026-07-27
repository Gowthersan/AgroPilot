import { useEffect } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { useAnimatedProps, useSharedValue, withTiming } from "react-native-reanimated";
import Svg, { Circle } from "react-native-svg";
import { AppText } from "@/components/agropilot/app-text";
import { colors } from "@/lib/theme";

const AnimatedCircle = Animated.createAnimatedComponent(Circle);

type HealthScoreGaugeProps = {
  score: number;
  size?: number;
  label?: string;
  danger?: boolean;
  unavailable?: boolean;
};

export function HealthScoreGauge({
  score,
  size = 132,
  label = "Santé",
  danger = false,
  unavailable = false,
}: HealthScoreGaugeProps) {
  const radius = size / 2 - 12;
  const circumference = 2 * Math.PI * radius;
  const progress = useSharedValue(0);

  useEffect(() => {
    progress.value = withTiming(unavailable ? 0 : score, { duration: 1100 });
  }, [progress, score, unavailable]);

  const animatedProps = useAnimatedProps(() => ({
    strokeDashoffset: circumference - (circumference * progress.value) / 100,
  }));

  return (
    <View style={{ width: size, height: size }}>
      <Svg width={size} height={size}>
        <Circle cx={size / 2} cy={size / 2} r={radius} stroke="rgba(248,250,245,0.16)" strokeWidth={12} fill="none" />
        <AnimatedCircle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={danger ? colors.danger : colors.neon}
          strokeWidth={12}
          strokeLinecap="round"
          fill="none"
          strokeDasharray={`${circumference} ${circumference}`}
          animatedProps={animatedProps}
          rotation="-90"
          origin={`${size / 2}, ${size / 2}`}
        />
      </Svg>
      <View style={styles.center}>
        <AppText weight="extraBold" style={styles.score}>
          {unavailable ? "—" : score}
        </AppText>
        <AppText tone="muted" weight="medium" style={styles.label}>
          {unavailable ? label : `/100 ${label}`}
        </AppText>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  center: {
    ...StyleSheet.absoluteFillObject,
    alignItems: "center",
    justifyContent: "center",
  },
  score: {
    fontSize: 34,
    lineHeight: 38,
  },
  label: {
    fontSize: 10,
  },
});
