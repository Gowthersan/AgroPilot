import { BlurView } from "expo-blur";
import * as Haptics from "expo-haptics";
import { Bot, Camera, Home, Leaf, UserRound } from "lucide-react-native";
import { Pressable, StyleSheet, View } from "react-native";
import type { BottomTabBarProps } from "@react-navigation/bottom-tabs";
import { AppText } from "@/components/agropilot/app-text";
import { colors, radii, shadows } from "@/lib/theme";

const icons = {
  index: Home,
  diagnose: Camera,
  crops: Leaf,
  assistant: Bot,
  profile: UserRound,
};

const labels = {
  index: "Accueil",
  diagnose: "Diagnostic",
  crops: "Cultures",
  assistant: "IA",
  profile: "Profil",
};

export function PremiumTabBar({ state, navigation }: BottomTabBarProps) {
  return (
    <View style={styles.wrapper}>
      <BlurView intensity={28} tint="dark" style={styles.bar}>
        {state.routes.map((route, index) => {
          const focused = state.index === index;
          const Icon = icons[route.name as keyof typeof icons] ?? Home;
          const label = labels[route.name as keyof typeof labels] ?? route.name;

          return (
            <Pressable
              accessibilityRole="button"
              accessibilityState={focused ? { selected: true } : {}}
              accessibilityLabel={label}
              key={route.key}
              onPress={async () => {
                await Haptics.selectionAsync();
                navigation.navigate(route.name);
              }}
              style={[styles.item, focused && styles.itemActive]}
            >
              <Icon color={focused ? colors.black : colors.cream} size={20} />
              <AppText tone={focused ? "dark" : "muted"} weight="bold" style={styles.label}>
                {label}
              </AppText>
            </Pressable>
          );
        })}
      </BlurView>
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: {
    bottom: 18,
    left: 16,
    position: "absolute",
    right: 16,
    ...shadows.card,
  },
  bar: {
    borderRadius: radii.xl,
    borderWidth: 1,
    borderColor: "rgba(248,250,245,0.18)",
    flexDirection: "row",
    gap: 4,
    justifyContent: "space-between",
    overflow: "hidden",
    padding: 8,
  },
  item: {
    alignItems: "center",
    borderRadius: radii.pill,
    flex: 1,
    gap: 3,
    paddingVertical: 9,
  },
  itemActive: {
    backgroundColor: colors.primary,
  },
  label: {
    fontSize: 10,
  },
});
