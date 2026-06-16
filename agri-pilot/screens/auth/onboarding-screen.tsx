import { router } from "expo-router";
import { BrainCircuit, Camera, MapPinned } from "lucide-react-native";
import { useState } from "react";
import { Pressable, StyleSheet, View } from "react-native";
import Animated, { FadeInRight } from "react-native-reanimated";
import { AppText } from "@/components/agropilot/app-text";
import { GlassCard } from "@/components/cards/glass-card";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { PremiumButton } from "@/components/ui/premium-button";
import { colors, radii } from "@/lib/theme";

const slides = [
  {
    title: "Diagnostic IA",
    text: "Photographiez une feuille, AgroPilot analyse les signes visibles.",
    icon: Camera,
  },
  {
    title: "Aide a la decision",
    text: "Recevez des recommandations adaptees a votre culture, votre sol et votre contexte.",
    icon: BrainCircuit,
  },
  {
    title: "Suivi terrain",
    text: "Gardez l'historique de vos parcelles, alertes et traitements.",
    icon: MapPinned,
  },
];

export function OnboardingScreen() {
  const [index, setIndex] = useState(0);
  const slide = slides[index];
  const Icon = slide.icon;
  const isLastSlide = index === slides.length - 1;

  function handleContinue() {
    if (isLastSlide) {
      router.replace("/(auth)/register");
      return;
    }
    setIndex((currentIndex) => currentIndex + 1);
  }

  return (
    <AgroGradientBackground>
      <View style={styles.container}>
        <View style={styles.dots}>
          {slides.map((item, itemIndex) => (
            <View key={item.title} style={[styles.dot, itemIndex === index && styles.dotActive]} />
          ))}
        </View>
        <Animated.View entering={FadeInRight.duration(420)} key={slide.title} style={styles.slide}>
          <GlassCard style={styles.visual}>
            <View style={styles.iconShell}>
              <Icon color={colors.black} size={48} />
            </View>
            <View style={styles.grid}>
              <View style={styles.tile} />
              <View style={[styles.tile, styles.tileGreen]} />
              <View style={[styles.tile, styles.tileOrange]} />
              <View style={styles.tile} />
            </View>
          </GlassCard>
          <AppText weight="extraBold" style={styles.title}>
            {slide.title}
          </AppText>
          <AppText tone="muted" weight="medium" style={styles.text}>
            {slide.text}
          </AppText>
        </Animated.View>
        <View style={styles.footer}>
          <PremiumButton label={isLastSlide ? "Créer mon espace" : "Continuer"} onPress={handleContinue} />
          <Pressable onPress={() => router.replace("/(auth)/login")}>
            <AppText tone="muted" weight="bold" style={styles.skip}>
              Passer
            </AppText>
          </Pressable>
        </View>
      </View>
    </AgroGradientBackground>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: "space-between",
    padding: 22,
    paddingBottom: 34,
  },
  dots: {
    alignSelf: "center",
    flexDirection: "row",
    gap: 8,
    marginTop: 20,
  },
  dot: {
    backgroundColor: "rgba(248,250,245,0.24)",
    borderRadius: 6,
    height: 10,
    width: 10,
  },
  dotActive: {
    backgroundColor: colors.primary,
    width: 26,
  },
  slide: {
    gap: 18,
  },
  visual: {
    minHeight: 300,
  },
  iconShell: {
    alignItems: "center",
    alignSelf: "center",
    backgroundColor: colors.primary,
    borderRadius: 44,
    height: 88,
    justifyContent: "center",
    marginTop: 22,
    width: 88,
  },
  grid: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 12,
    marginTop: 28,
  },
  tile: {
    backgroundColor: "rgba(248,250,245,0.16)",
    borderRadius: radii.lg,
    height: 78,
    width: "47%",
  },
  tileGreen: {
    backgroundColor: "rgba(152,204,107,0.36)",
  },
  tileOrange: {
    backgroundColor: "rgba(237,122,59,0.34)",
  },
  title: {
    fontSize: 40,
    lineHeight: 46,
  },
  text: {
    fontSize: 18,
    lineHeight: 28,
  },
  footer: {
    gap: 16,
  },
  skip: {
    textAlign: "center",
  },
});
