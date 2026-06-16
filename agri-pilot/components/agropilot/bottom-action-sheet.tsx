import BottomSheet, { BottomSheetView } from "@gorhom/bottom-sheet";
import { useMemo, useRef } from "react";
import { StyleSheet } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { colors, radii } from "@/lib/theme";

type BottomActionSheetProps = {
  title: string;
  children: React.ReactNode;
};

export function BottomActionSheet({ title, children }: BottomActionSheetProps) {
  const sheetRef = useRef<BottomSheet>(null);
  const snapPoints = useMemo(() => ["12%", "42%"], []);

  return (
    <BottomSheet
      ref={sheetRef}
      snapPoints={snapPoints}
      backgroundStyle={styles.background}
      handleIndicatorStyle={styles.handle}
    >
      <BottomSheetView style={styles.content}>
        <AppText tone="dark" weight="bold" style={styles.title}>
          {title}
        </AppText>
        {children}
      </BottomSheetView>
    </BottomSheet>
  );
}

const styles = StyleSheet.create({
  background: {
    backgroundColor: colors.cream,
    borderRadius: radii.xl,
  },
  content: {
    gap: 12,
    padding: 20,
  },
  handle: {
    backgroundColor: "rgba(5,10,4,0.22)",
  },
  title: {
    fontSize: 18,
  },
});
