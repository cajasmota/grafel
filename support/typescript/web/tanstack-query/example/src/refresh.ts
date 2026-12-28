import { useMutation, useQueryClient } from "@tanstack/react-query";
import { noteKeys, groupKeys, REPORTS_KEY } from "./keys";
import { saveNote } from "./notes";

export function useSaveNote() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: saveNote,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: noteKeys.all });
    },
  });
}

export function reload(queryClient) {
  queryClient.refetchQueries({ queryKey: [REPORTS_KEY] });
}

export function refreshOne(queryClient, id: string) {
  queryClient.invalidateQueries({ queryKey: noteKeys.one(id) });
}

export function refreshExact(queryClient) {
  queryClient.refetchQueries({ queryKey: ["notes"], exact: true });
}

export function refreshAll(queryClient) {
  queryClient.invalidateQueries();
}

export function refreshUnknown(queryClient, unknownKey) {
  queryClient.invalidateQueries({ queryKey: [unknownKey, "notes"] });
}

export function refreshGroups(queryClient) {
  queryClient.invalidateQueries({ queryKey: groupKeys.all });
}

export function refreshPartial(queryClient, rest: string[]) {
  queryClient.invalidateQueries({ queryKey: ["notes", ...rest] });
}

export function refreshUnknownSpread(queryClient, rest: string[]) {
  queryClient.invalidateQueries({ queryKey: [...rest, "notes"] });
}

export function refreshEither(queryClient, useGroup: boolean) {
  queryClient.invalidateQueries({ queryKey: useGroup ? groupKeys.all : noteKeys.all });
}
