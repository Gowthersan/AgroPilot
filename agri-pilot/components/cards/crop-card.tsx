import { Image } from "expo-image";
import { Link } from "expo-router";
import { ChevronRight } from "lucide-react-native";
import { Pressable, StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { GlassCard } from "@/components/cards/glass-card";
import { Badge, getBadgeTone } from "@/components/ui/badge";
import { colors, radii } from "@/lib/theme";
import type { Crop } from "@/types";

export function CropCard({ crop }: { crop: Crop }) {
  return (
    <Link href={`/plant/${crop.id}`} asChild>
      <Pressable accessibilityRole="button" accessibilityLabel={`Ouvrir ${crop.name}`}>
        <GlassCard style={styles.card}>
          <View style={styles.row}>
            <Image source={{ uri: crop.imageUrl }} style={styles.image} contentFit="cover" />
            <View style={styles.content}>
              <AppText weight="bold" style={styles.title}>
                {crop.name}
              </AppText>
              <AppText tone="muted" style={styles.meta}>
                {crop.plot} - {crop.location}
              </AppText>
              <View style={styles.footer}>
                <Badge label={`${crop.healthScore}/100`} tone={getBadgeTone(crop.healthScore)} />
                <AppText tone="muted" style={styles.date}>
                  {crop.lastAnalysis}
                </AppText>
              </View>
            </View>
            <ChevronRight color={colors.cream} size={20} />
          </View>
        </GlassCard>
      </Pressable>
    </Link>
  );
}

const styles = StyleSheet.create({
  card: {
    marginBottom: 14,
  },
  row: {
    alignItems: "center",
    flexDirection: "row",
    gap: 14,
  },
  image: {
    borderRadius: radii.md,
    height: 82,
    width: 82,
  },
  content: {
    flex: 1,
    gap: 6,
  },
  title: {
    fontSize: 18,
  },
  meta: {
    fontSize: 12,
  },
  footer: {
    alignItems: "center",
    flexDirection: "row",
    gap: 8,
  },
  date: {
    flex: 1,
    fontSize: 11,
  },
});
