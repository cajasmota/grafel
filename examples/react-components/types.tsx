import { Frame } from "./Frame";

export interface InterfaceIcon {}
export type AliasIcon = string;

export function TypeHost() {
  return <Frame a={InterfaceIcon} b={AliasIcon} />;
}
