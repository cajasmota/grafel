export interface Cache {
  get(path: string, handler: any): void;
}
