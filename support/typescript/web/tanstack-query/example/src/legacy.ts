import { useQuery } from "react-query";

export function useLegacyNotes(id: string) {
  return useQuery({ queryKey: ["notes", id], queryFn: () => id });
}
