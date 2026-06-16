import { Tabs } from "expo-router";
import { PremiumTabBar } from "@/components/layout/premium-tab-bar";

export default function TabLayout() {
  return (
    <Tabs
      tabBar={(props) => <PremiumTabBar {...props} />}
      screenOptions={{
        headerShown: false,
      }}
    >
      <Tabs.Screen name="index" options={{ title: "Accueil" }} />
      <Tabs.Screen name="diagnose" options={{ title: "Diagnostic" }} />
      <Tabs.Screen name="crops" options={{ title: "Cultures" }} />
      <Tabs.Screen name="assistant" options={{ title: "Assistant" }} />
      <Tabs.Screen name="profile" options={{ title: "Profil" }} />
    </Tabs>
  );
}
