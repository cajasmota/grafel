import { noteKeys } from "./keys";

class LocalCache {
  invalidateQueries(options: { queryKey: unknown }) {
    return options;
  }
}

export function useLocal(cache: LocalCache) {
  cache.invalidateQueries({ queryKey: noteKeys.all });
}
