import { extraAction } from "./extraSlice";

export function useExtra(dispatch) {
  dispatch(extraAction());
}
