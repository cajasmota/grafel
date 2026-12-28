import { poke } from "./otherSlice";

export function useOther(dispatch) {
  dispatch(poke());
}
