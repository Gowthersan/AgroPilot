import { WifiOff } from "lucide-react-native";
import { StyleSheet, View } from "react-native";
import Animated, { FadeInDown, FadeOutUp } from "react-native-reanimated";
import { AppText } from "@/components/agropilot/app-text";
import { useNetworkStatus } from "@/hooks/network/use-network-status";
import { colors, radii } from "@/lib/theme";

export function OfflineBanner() {
  const { isOffline } = useNetworkStatus();

  if (!isOffline) {
    return null;
  }

  return (
    <Animated.View entering={FadeInDown.duration(220)} exiting={FadeOutUp.duration(180)} style={styles.wrapper}>
      <View style={styles.banner}>
        <WifiOff color={colors.black} size={17} />
        <AppText tone="dark" weight="bold" style={styles.text}>
          Mode hors ligne. Les actions seront a reessayer une fois la connexion revenue.
        </AppText>
      </View>
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  wrapper: {
    left: 14,
    position: "absolute",
    right: 14,
    top: 54,
    zIndex: 50,
  },
  banner: {
    alignItems: "center",
    backgroundColor: colors.primary,
    borderRadius: radii.pill,
    flexDirection: "row",
    gap: 8,
    paddingHorizontal: 14,
    paddingVertical: 10,
  },
  text: {
    flex: 1,
    fontSize: 12,
    lineHeight: 17,
  },
});
