import { Frame } from "./Frame";
import { Mobile } from "./Mobile";

export const Shadowed = ({ mobile: Mobile }: { mobile: unknown }) => <Frame as={Mobile} />;

export function LocalShadow() {
  const Mobile = () => <div />;
  return <Frame as={Mobile} />;
}
