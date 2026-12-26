export class Where<T> { eq(k: keyof T, v: unknown): this { return this; } }
export interface FacetSpec<T> { pipeline: (inner: Builder<T>) => Builder<T>; }
export class Builder<T> {
  where(fn: (w: Where<T>) => void): Builder<T> { return this; }
  limit(n: number): Builder<T> { return this; }
  facet(spec: FacetSpec<T>): Builder<T> { return this; }
  facets(all: Record<string, (s: Builder<T>) => Builder<T>>): Builder<T> { return this; }
}
export const query = <T>(): Builder<T> => new Builder<T>();
export async function run<T>(b: Builder<T>): Promise<T[]> { return []; }
