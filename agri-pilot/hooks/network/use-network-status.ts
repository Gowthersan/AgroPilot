import NetInfo from "@react-native-community/netinfo";
import { useEffect, useState } from "react";

export function useNetworkStatus() {
  const [isOffline, setIsOffline] = useState(false);

  useEffect(() => {
    return NetInfo.addEventListener((state) => {
      const reachable = state.isInternetReachable !== false;
      setIsOffline(!(state.isConnected && reachable));
    });
  }, []);

  return { isOffline };
}
