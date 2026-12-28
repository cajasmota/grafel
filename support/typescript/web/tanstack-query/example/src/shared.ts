import { useQuery } from "@tanstack/react-query";

export function useSharedRoot() {
  return useQuery({ queryKey: ["shared"], queryFn: () => Promise.resolve(1) });
}

export function refreshSharedRoot(queryClient) {
  queryClient.refetchQueries({ queryKey: ["shared"] });
}
