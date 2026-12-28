import { Frame } from "./Frame";
import * as Icons from "./Icons";

export namespace LocalIcons {
  export function Bell() {
    return <span />;
  }
}

export function NamespaceHost() {
  return <Frame icon={Icons.Home} />;
}

export function LocalNamespaceHost() {
  return <Frame icon={LocalIcons.Bell} />;
}
