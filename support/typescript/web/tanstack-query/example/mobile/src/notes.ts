import { useQuery, useQueryClient } from "@tanstack/react-query";

export function useShared() {
  return useQuery({ queryKey: ["shared"], queryFn: () => Promise.resolve(1) });
}

export function refreshShared(queryClient) {
  queryClient.invalidateQueries({ queryKey: ["shared"] });
}
