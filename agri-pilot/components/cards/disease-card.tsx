import { Image } from "expo-image";
import { Link } from "expo-router";
import { Pressable, StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { Badge } from "@/components/ui/badge";
import { radii } from "@/lib/theme";
import type { Disease } from "@/types";

export function DiseaseCard({ disease }: { disease: Disease }) {
  return (
    <Link href={`/diseases/${disease.id}`} asChild>
      <Pressable accessibilityRole="button" accessibilityLabel={`Ouvrir ${disease.name}`} style={styles.card}>
        <Image source={{ uri: disease.imageUrl }} style={styles.image} contentFit="cover" />
        <View style={styles.body}>
          <AppText tone="dark" weight="bold" style={styles.title}>
            {disease.name}
          </AppText>
          <AppText tone="dark" style={styles.meta}>
            {disease.crops.join(", ")}
          </AppText>
          <Badge label={disease.risk === "critical" ? "Urgent" : "Surveillance"} tone={disease.risk === "critical" ? "red" : "orange"} />
        </View>
      </Pressable>
    </Link>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: "rgba(248,250,245,0.94)",
    borderRadius: radii.lg,
    flex: 1,
    marginBottom: 14,
    overflow: "hidden",
  },
  image: {
    height: 118,
    width: "100%",
  },
  body: {
    gap: 8,
    padding: 12,
  },
  title: {
    fontSize: 15,
  },
  meta: {
    fontSize: 11,
    opacity: 0.62,
  },
});
