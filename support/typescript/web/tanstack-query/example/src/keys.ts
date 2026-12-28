export const noteKeys = {
  all: ["notes"] as const,
  one: (id: string) => ["notes", id] as const,
  entity: (id: string) => [...noteKeys.all, "entity", id] as const,
  types: (e: string, sub?: string) =>
    sub ? ([...noteKeys.all, "types", e, sub] as const) : ([...noteKeys.all, "types", e] as const),
};

export const groupKeys = {
  all: ["groups"] as const,
  list: (id: string) => [...groupKeys.all, "list", id] as const,
};

export const REPORTS_KEY = "reports";
