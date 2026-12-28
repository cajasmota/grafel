import { useQuery, useInfiniteQuery } from "@tanstack/react-query";
import { noteKeys, groupKeys, REPORTS_KEY } from "./keys";

export function loadNotes(id: string) {
  return Promise.resolve(id);
}

export function loadReports() {
  return Promise.resolve([]);
}

export function saveNote() {
  return Promise.resolve();
}

export function useNotes(id: string) {
  return useQuery({ queryKey: ["notes", id], queryFn: () => loadNotes(id) });
}

export function useNoteByKey(id: string) {
  return useQuery({ queryKey: noteKeys.one(id), queryFn: () => loadNotes(id) });
}

export function useNoteExactOnly() {
  return useQuery({ queryKey: ["notes"] as const, queryFn: loadReports });
}

export function useReports() {
  return useInfiniteQuery({ queryKey: [REPORTS_KEY, "open"], queryFn: loadReports });
}

export function useNoteEntity(id: string) {
  return useQuery({ queryKey: noteKeys.entity(id), queryFn: () => loadNotes(id) });
}

export function useLabelTypes(id: string) {
  return useQuery({ queryKey: noteKeys.types(id), queryFn: () => loadNotes(id) });
}

export function useGroupList(id: string) {
  return useQuery({ queryKey: groupKeys.list(id), queryFn: () => loadNotes(id) });
}

export function usePartialNotes(rest: string[]) {
  return useQuery({ queryKey: ["notes", ...rest, "tail"] as const, queryFn: loadReports });
}

export function useUnknownFirst(prefix: string) {
  return useQuery({ queryKey: [prefix, "notes"] as const, queryFn: loadReports });
}

export function useEitherKey(useGroup: boolean, id: string) {
  return useQuery({ queryKey: useGroup ? groupKeys.list(id) : noteKeys.entity(id), queryFn: loadReports });
}

export function useLibrarySpread() {
  return useQuery({ queryKey: [REPORTS_KEY, ...getExternalKey(), "open"] as const, queryFn: loadReports });
}
