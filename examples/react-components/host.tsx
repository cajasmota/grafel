import { ArrowComp, MemoComp, RefComp, MAX_SIZE } from "./Components";
import { Frame } from "./Frame";

export function Host() {
  return <Frame a={ArrowComp} b={MemoComp} c={RefComp} n={MAX_SIZE} />;
}
