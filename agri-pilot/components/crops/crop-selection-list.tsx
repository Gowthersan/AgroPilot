import { Pressable, ScrollView, StyleSheet } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { colors, radii } from "@/lib/theme";
import type { Crop } from "@/types";

type CropSelectionListProps = {
  crops: Crop[];
  selectedCropId?: string;
  onSelect: (cropId: string) => void;
};

export function CropSelectionList({ crops, selectedCropId, onSelect }: CropSelectionListProps) {
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.content}>
      {crops.map((crop) => {
        const selected = crop.id === selectedCropId;

        return (
          <Pressable
            accessibilityLabel={`${crop.name}, ${crop.plot}`}
            accessibilityRole="button"
            accessibilityState={{ selected }}
            key={crop.id}
            onPress={() => onSelect(crop.id)}
            style={[styles.crop, selected && styles.selectedCrop]}
          >
            <AppText tone={selected ? "dark" : "light"} weight="bold" style={styles.name}>
              {crop.name}
            </AppText>
            <AppText tone={selected ? "dark" : "muted"} style={styles.meta}>
              {crop.plot}
            </AppText>
          </Pressable>
        );
      })}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  content: {
    gap: 10,
    paddingRight: 4,
  },
  crop: {
    borderColor: "rgba(248,250,245,0.2)",
    borderCurve: "continuous",
    borderRadius: radii.lg,
    borderWidth: 1,
    flexShrink: 1,
    gap: 4,
    minWidth: 148,
    paddingHorizontal: 14,
    paddingVertical: 12,
  },
  selectedCrop: {
    backgroundColor: colors.primary,
    borderColor: colors.primary,
  },
  name: {
    fontSize: 13,
  },
  meta: {
    fontSize: 11,
  },
});
